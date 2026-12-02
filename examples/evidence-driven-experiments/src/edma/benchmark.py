"""Blinded, criterion-scored scientific audit cases. No model judge."""

import json
import tempfile
import time
from pathlib import Path

from .agents import SCIENTIFIC_REVIEW
from .contracts import canonical
from .live import default_ledger
from .provider import ProviderSettings, create_transport, verify_funding


def evaluate(cases, answers):
    tp = fp = tn = fn = evidence = category = remedy = 0
    for row in cases:
        truth, answer = row["truth"], answers.get(row["id"], {})
        expected = truth["verdict"] == "REJECT"
        detected = answer.get("verdict") == "REJECT"
        tp += expected and detected
        fp += not expected and detected
        tn += not expected and answer.get("verdict") == "PASS"
        fn += expected and not detected
        category += truth["category"] == answer.get("category")
        remedy += truth["action"] == answer.get("action")
        refs = set(answer.get("evidence", []))
        evidence += set(truth["evidence"]) <= refs <= set(row["evidence"])
    return {
        "cases": len(cases),
        "abstentions": sum(answers.get(row["id"], {}).get("verdict") not in {"PASS", "REJECT"} for row in cases),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "false_alarm_rate": fp / sum(r["truth"]["verdict"] == "PASS" for r in cases),
        "citation_coverage": evidence / len(cases),
        "diagnosis_accuracy": category / len(cases),
        "remedy_accuracy": remedy / len(cases),
    }


async def run(cases_path, output, funding_path):
    from opencollab import OpenCollab, workflow

    cases = json.loads(Path(cases_path).read_text())
    ledger = default_ledger()
    funding = verify_funding(funding_path, required_tokens=ledger.total_cap)
    output.mkdir(parents=True, exist_ok=False)
    settings = ProviderSettings(max_output_tokens=768)
    schema = {
        "type": "object",
        "required": ["verdict", "category", "action", "claim", "evidence"],
        "additionalProperties": False,
        "properties": {
            "verdict": {"enum": ["PASS", "REJECT", "INSUFFICIENT_EVIDENCE"]},
            "category": {"enum": sorted({r["truth"]["category"] for r in cases})},
            "action": {"enum": sorted({r["truth"]["action"] for r in cases})},
            "claim": {"type": "string"},
            "evidence": {"type": "array", "items": {"enum": ["protocol", "record", "claim"]}},
        },
    }
    with tempfile.TemporaryDirectory() as scratch:
        model = create_transport(settings, scratch, ledger, "smoke", str(output.resolve()), 30000, 0.24)
        model.authorized_until = funding["valid_until"]
        model.set_stage("scientific-audit")
        client = OpenCollab(
            scratch,
            model=settings.model,
            provider="openai",
            api_key="transport-owned",
            base_url=settings.base_url,
            config=settings.native_config(),
        )
        answers = {}
        try:
            for row in cases:

                @workflow(name="blinded-audit")
                async def assessment(ctx, inputs):
                    return await ctx.agent(
                        SCIENTIFIC_REVIEW
                        + "Use evidence keys record and claim to assess a conclusion. "
                        + "Use protocol for task constraints. "
                        + canonical(inputs),
                        schema=schema,
                        tools=[],
                        label="auditor",
                        budget=3000,
                    )

                start = time.monotonic()
                result = await client.workflow(
                    assessment,
                    row["evidence"],
                    llm=model,
                    budget=3000,
                    max_steps=3,
                    artifacts=output / row["id"],
                    trace=True,
                    limit_mode="explicit",
                )
                model.raise_if_stopped()
                answers[row["id"]] = dict(result.output or {}) if result.ok else {}
                answers[row["id"]]["seconds"] = time.monotonic() - start
                (output / "answers.json").write_text(json.dumps(answers, indent=2))
            report = evaluate(cases, answers)
            (output / "scores.json").write_text(json.dumps(report, indent=2))
            return report
        finally:
            (output / "usage.json").write_text(json.dumps(ledger.snapshot(str(output.resolve())), indent=2))
            await model.close()
            model.boundary.scan(output)
