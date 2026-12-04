"""Resume only unstarted frozen cells; never replay an attempted scientific run."""

import argparse
import asyncio
import datetime as dt
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

import auditor_ablation as frozen_runner
from edma.ablation_ledger import AblationLedger
from edma.budget import BudgetStop
from edma.contracts import file_hash
from edma.live import safe_cli_error, source_identity


def remaining_cells(protocol, root):
    cells = protocol["runs"]
    completed = [(root / "runs" / c["run_id"] / "study-outcome.json").exists() for c in cells]
    count = next((i for i, done in enumerate(completed) if not done), len(cells))
    if any(completed[count:]):
        raise ValueError("completed cells must be a prefix of the frozen order")
    remaining = cells[count:]
    if any((root / "runs" / c["run_id"]).exists() for c in remaining):
        raise ValueError("an attempted cell has no terminal record; investigate without replaying it")
    return remaining


def connection_check():
    # No credentials, request body, routing overrides or proxy mutations.
    request = urllib.request.Request("https://open.bigmodel.cn/api/paas/v4/", method="HEAD")
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    if status not in {200, 401, 403, 405}:
        raise BudgetStop("official_endpoint_health_not_confirmed")
    return status


def acknowledge(ledger, policy, health):
    with ledger.locked() as state:
        for call in state["calls"]:
            if call["status"] not in {"pending", "unreconciled"}:
                continue
            if call["status"] != "unreconciled" or call.get("error_type") not in {
                "APIConnectionError", "APITimeoutError"} or call.get("usage") is not None:
                raise BudgetStop("unknown_usage_outside_approved_connection_policy")
            assert call["charged_tokens"] == call["reserved_tokens"]
            call.update(status="user_authorized_unknown", actual_usage_unknown=True,
                accounting_basis="Full reservation retained under study continuation approval; not measured usage")
            state.setdefault("unknown_usage_approvals", []).append({
                "call_id": call["id"], "retained_tokens": call["reserved_tokens"],
                "policy": policy, "connection_check_status": health})


async def continue_study(root, historical, funding, approval):
    import opencollab

    policy = json.loads(approval.read_text())
    if not policy.get("user_approved") or policy.get("study") != "auditor-ablation":
        raise ValueError("explicit study-specific continuation approval is required")
    protocol = json.loads((root / "protocol-frozen.json").read_text())
    if protocol["source_sha256"] != source_identity():
        raise ValueError("frozen scientific source changed")
    if protocol["harness_sha256"] != file_hash(Path(frozen_runner.__file__)):
        raise ValueError("frozen scientific runner changed")
    if not str(Path(opencollab.__file__).resolve()).startswith(
        "/root/.cache/c1-production-20261203/before-clean/"):
        raise ValueError("original verified framework is required")
    cells = remaining_cells(protocol, root)
    ledger = AblationLedger(root / "ledger.json", historical)
    acknowledge(ledger, policy, connection_check())
    secret = os.environ.pop("OPENCOLLAB_API_KEY", "")
    if not secret:
        raise ValueError("protected local credential is absent")
    for cell in cells:
        charged = ledger.snapshot()["charged_or_reserved_tokens"]
        left = len(remaining_cells(protocol, root))
        if charged + left * 100000 + 100000 > ledger.total_cap:
            raise BudgetStop("insufficient_complete_remaining_schedule_and_review_headroom")
        frozen = protocol["tasks"][cell["task"]]
        if any(file_hash(Path(p)) != h for p, h in frozen["files"].items()):
            raise ValueError("frozen input identity changed")
        task = frozen_runner.load_task(frozen, cell["group"])
        output = root / "runs" / cell["run_id"]
        started = dt.datetime.now(dt.timezone.utc).isoformat()
        try:
            report = await frozen_runner.execute(task, output, root, ledger, funding, secret,
                phase="pilot", pool=protocol["audit_pool"], metadata={
                    **cell, "frozen_version": protocol["revision"],
                    "expected_split_sha256": frozen["split_sha256"], "benchmark_input_csv": task.csv})
            outcome = {"success": report["application_success"], "stop_reason": report["stop_reason"]}
        except Exception as error:
            output.mkdir(parents=True, exist_ok=True)
            outcome = {"success": False, "error": safe_cli_error(error)}
        frozen_runner.write(output / "study-outcome.json", {**cell, "started": started, **outcome})
        print(json.dumps({**cell, **outcome}), flush=True)
        if any(c["status"] in {"pending", "unreconciled"} for c in ledger.snapshot()["calls"]):
            acknowledge(ledger, policy, connection_check())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "historical-ledger", "funding", "approval"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    asyncio.run(continue_study(args.root, args.historical_ledger, args.funding, args.approval))
