"""C42-2027-07 Agent Action Receipts API — deterministic rule engine.

Ported for compatibility with the public 2027 demo rules (cainstudio.online/2027.html).
This is a local, deterministic evaluator. No network access.
"""
from __future__ import annotations

import hashlib, json
from typing import Any

def _hash(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",",":")).encode()).hexdigest()[:16]

def _c(i: str, ok: bool, detail: str) -> dict:
    return {"id": i, "ok": bool(ok), "detail": detail}

def evaluate_action_receipts(sample: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(sample, dict):
        return {"product":"C42-2027-07","name":"Agent Action Receipts API","verdict":"ERROR","checks":[],"extra":{"error":"sample must be object"}}
    actions = sample.get("actions") or []
    if not isinstance(actions, list):
        return {"product":"C42-2027-07","name":"Agent Action Receipts API","verdict":"ERROR","checks":[],"extra":{"error":"actions must be list"}}
    if len(actions) > 1000:
        return {"product":"C42-2027-07","name":"Agent Action Receipts API","verdict":"ERROR","checks":[],"extra":{"error":"too many actions (>1000)"}}
    pol = sample.get("policy") or {}
    denied = set(pol.get("denied_tools") or [])
    checks = []
    receipts = []
    def add(i, ok, d): checks.append(_c(i, ok, d))

    for a in actions:
        aid = str(a.get("id") or "?")
        tool = str(a.get("tool") or "")
        auth = bool(a.get("authority"))
        single = a.get("single_use") is True
        live = a.get("expired") is not True
        eff = a.get("effect") in ["ok", "blocked", "failed"]
        hashed = bool(a.get("args_sha256"))
        allowed = (tool not in denied) or (a.get("effect") == "blocked")
        add(f"R_{aid}_AUTHORIZED", auth, f"{aid}: authority={auth}")
        add(f"R_{aid}_SINGLE_USE", single, f"{aid}: single_use={single}")
        add(f"R_{aid}_NOT_EXPIRED", live, f"{aid}: expired={a.get('expired')}")
        add(f"R_{aid}_EFFECT_RECORDED", eff, f"{aid}: effect={a.get('effect')}")
        add(f"R_{aid}_ARGS_HASHED", hashed, f"{aid}: args_sha256={a.get('args_sha256')}")
        add(f"R_{aid}_POLICY_ALLOWED", allowed, f"{aid}: tool={tool}; denied={','.join(sorted(denied))}")
        body = {"action": aid, "actor": a.get("actor"), "tool": tool, "args_sha256": a.get("args_sha256"), "authority": a.get("authority"), "effect": a.get("effect")}
        receipted = auth and single and live and eff and hashed and allowed
        receipts.append({**body, "receipt_id": _hash(body), "verdict": "RECEIPTED" if receipted else "GAP"})

    add("C_BATCH_CHAIN", sample.get("chain_verified") is True, "the receipt chain verifies")
    add("C_BATCH_NONEMPTY", len(actions) > 0, f"actions={len(actions)}")
    gaps = [r["action"] for r in receipts if r["verdict"] != "RECEIPTED"]
    denied_exec = [a.get("id") for a in actions if str(a.get("tool")) in denied and a.get("effect") == "ok"]
    verdict = "RECEIPT_GAPS" if (gaps or sample.get("chain_verified") is not True) else "ALL_RECEIPTED"
    if denied_exec:
        verdict = "POLICY_BREACH"
    return {
        "product": "C42-2027-07",
        "name": "Agent Action Receipts API",
        "verdict": verdict,
        "checks": checks,
        "extra": {
            "actions": len(actions),
            "receipted": len(receipts) - len(gaps),
            "gaps": gaps,
            "denied_executed": denied_exec,
            "receipts": receipts,
            "batch_receipt": _hash([r["receipt_id"] for r in receipts]),
        },
    }
