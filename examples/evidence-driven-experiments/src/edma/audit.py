def verify_audit(payload, available: set[str], deterministic_passed: bool):
    if (
        not isinstance(payload, dict)
        or payload.get("verdict") not in {"PASS", "REJECT", "INSUFFICIENT_EVIDENCE"}
        or not payload.get("findings")
    ):
        return {
            "verdict": "INSUFFICIENT_EVIDENCE",
            "findings": [],
            "next_action": "Auditor did not submit a valid assessment",
        }
    if not isinstance(payload["findings"], list):
        return {"verdict": "INSUFFICIENT_EVIDENCE", "findings": [], "next_action": "findings must be an array"}
    for finding in payload["findings"]:
        if (
            not isinstance(finding, dict)
            or not isinstance(finding.get("evidence"), list)
            or not all(isinstance(ref, str) for ref in finding.get("evidence", []))
        ):
            return {
                "verdict": "INSUFFICIENT_EVIDENCE",
                "findings": [],
                "next_action": "invalid finding or evidence types",
            }
        citations = finding.get("evidence", [])
        if not finding.get("claim") or not citations or not set(citations).issubset(available):
            return {
                "verdict": "INSUFFICIENT_EVIDENCE",
                "findings": [],
                "next_action": "Missing or unknown evidence reference",
            }
    if payload["verdict"] == "PASS" and not deterministic_passed:
        return {
            **payload,
            "verdict": "REJECT",
            "next_action": "Deterministic verification failed; an LLM cannot override it",
        }
    return payload
