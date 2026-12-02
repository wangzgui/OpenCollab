"""Small real-provider probes through the native OpenCollab model client."""

import json
import tempfile
from pathlib import Path

from .live import default_ledger, safe_cli_error
from .provider import ProviderFailure, ProviderSettings, create_transport, verify_funding


async def probe(output: Path, funding_file: Path, *, text_only=False, ledger=None, settings=None):
    from opencollab import OpenCollab, workflow

    ledger = ledger or default_ledger()
    settings = settings or ProviderSettings(max_output_tokens=512)
    funding = verify_funding(funding_file, required_tokens=ledger.total_cap, model=settings.model)
    if output.exists():
        raise ValueError("probe output already exists")
    output.mkdir(parents=True)
    run_id = str(output.resolve())
    record = {
        "model": settings.model,
        "settings": settings.public(),
        "checks": [],
        "scope": "text only" if text_only else "text, function, continuation and SDK schema",
        "thinking_enabled": "not exercised: initial pilot deliberately disables thinking",
        "strict_json_schema_response_format": "not exercised: application uses SDK structured tool submission",
    }
    with tempfile.TemporaryDirectory(prefix="edma-probe-") as scratch:
        transport = create_transport(settings, scratch, ledger, "smoke", run_id, 30000, 0.24)
        transport.authorized_until = funding["valid_until"]
        try:
            transport.set_stage("probe-text")
            plain = await transport.complete([{"role": "user", "content": "Reply with exactly EDMA_OK."}])
            record["checks"].append(
                {
                    "name": "plain_text",
                    "passed": (plain.content or "").strip() == "EDMA_OK",
                    "response": plain.content,
                    "provider_model": plain.provider_model,
                }
            )
            if text_only:
                record["completed"] = record["checks"][0]["passed"]
                return record
            tool = {
                "type": "function",
                "function": {
                    "name": "add",
                    "description": "Add two integers",
                    "parameters": {
                        "type": "object",
                        "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
                        "required": ["a", "b"],
                        "additionalProperties": False,
                    },
                },
            }
            messages = [{"role": "user", "content": "Call add with a=2 and b=3. Use the function tool."}]
            transport.set_stage("probe-function")
            response = await transport.complete(messages, [tool], tool_choice="required")
            valid = len(response.tool_calls) == 1
            if valid:
                call = response.tool_calls[0]
                arguments = json.loads(call["function"]["arguments"])
                valid = call["function"]["name"] == "add" and arguments == {"a": 2, "b": 3}
            record["checks"].append({"name": "function_calling", "passed": valid, "calls": response.tool_calls})
            if not valid:
                raise ProviderFailure("function_call_probe_failed; no automatic fallback")
            messages += [
                {"role": "assistant", "content": response.content or "", "tool_calls": response.tool_calls},
                {"role": "tool", "tool_call_id": call["id"], "content": str(arguments["a"] + arguments["b"])},
                {"role": "user", "content": "Reply with exactly the tool's numeric result."},
            ]
            transport.set_stage("probe-tool-continuation")
            continuation = await transport.complete(messages, [tool], tool_choice="none")
            record["checks"].append(
                {
                    "name": "tool_round_trip",
                    "passed": (continuation.content or "").strip() == "5",
                    "response": continuation.content,
                }
            )

            @workflow(name="edma-provider-structured-probe")
            async def structured(ctx, inputs):
                answer = await ctx.agent(
                    "Return status=ok and number=5 using the structured_output tool.",
                    schema={
                        "type": "object",
                        "properties": {
                            "status": {"type": "string", "enum": ["ok"]},
                            "number": {"type": "integer", "enum": [5]},
                        },
                        "required": ["status", "number"],
                        "additionalProperties": False,
                    },
                    tools=[],
                    budget=4096,
                    label="structured-probe",
                    timeout=90,
                )
                return answer

            transport.set_stage("probe-sdk-schema")
            client = OpenCollab(
                scratch,
                model=settings.model,
                provider="openai",
                api_key="transport-owned",
                base_url=settings.base_url,
                config=settings.native_config(),
            )
            result = await client.workflow(
                structured,
                {},
                llm=transport,
                budget=4096,
                max_steps=3,
                artifacts=output / "opencollab",
                trace=True,
                timeout=100,
                limit_mode="explicit",
            )
            record["checks"].append(
                {
                    "name": "sdk_structured_output",
                    "passed": bool(result.ok and result.output == {"status": "ok", "number": 5}),
                    "output": result.output,
                }
            )
            record["completed"] = all(c["passed"] for c in record["checks"])
        except Exception as exc:
            record["completed"] = False
            record["error"] = safe_cli_error(exc)
        finally:
            record["usage"] = ledger.snapshot(run_id)
            (output / "compatibility.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
            await transport.close()
            transport.boundary.scan(output)
    return record
