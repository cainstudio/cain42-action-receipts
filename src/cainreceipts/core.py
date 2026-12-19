from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def canonical_json(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_hex(data: bytes | str | dict | list) -> str:
    if isinstance(data, bytes):
        b = data
    elif isinstance(data, str):
        b = data.encode("utf-8")
    else:
        b = canonical_json(data)
    return hashlib.sha256(b).hexdigest()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_receipt(
    *,
    action: str,
    actor: str,
    decision: str,
    tool: str | None = None,
    inputs: dict[str, Any] | None = None,
    outputs: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
    prev_hash: str | None = None,
    receipt_type: str = "cain42.action.receipt.v1",
) -> dict[str, Any]:
    body = {
        "type": receipt_type,
        "timestamp": now_iso(),
        "actor": actor,
        "action": action,
        "tool": tool,
        "decision": decision,
        "inputs": inputs or {},
        "outputs": outputs or {},
        "metadata": metadata or {},
        "prev_hash": prev_hash,
    }
    body["receipt_hash"] = sha256_hex(body)
    return body


def verify_receipt_hash(receipt: dict[str, Any]) -> tuple[bool, str]:
    r = dict(receipt)
    claimed = r.pop("receipt_hash", None)
    if not claimed:
        return False, "missing receipt_hash"
    actual = sha256_hex(r)
    if actual != claimed:
        return False, f"hash mismatch: claimed {claimed} actual {actual}"
    return True, "ok"


def verify_chain(receipts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    prev = None
    for i, r in enumerate(receipts):
        ok, msg = verify_receipt_hash(r)
        if not ok:
            issues.append({"index": i, "type": "hash", "message": msg})
        expected_prev = prev
        if r.get("prev_hash") != expected_prev:
            issues.append({"index": i, "type": "chain", "message": f"prev_hash mismatch: expected {expected_prev} got {r.get('prev_hash')}"})
        prev = r.get("receipt_hash")
    return issues


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    items = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        items.append(json.loads(line))
    return items


def write_jsonl(path: str | Path, items: list[dict[str, Any]]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


def append_jsonl(path: str | Path, item: dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")


def make_manifest(paths: list[str | Path]) -> dict[str, Any]:
    entries = []
    for p in paths:
        pp = Path(p)
        entries.append({
            "path": pp.name,
            "sha256": sha256_hex(pp.read_bytes()),
            "bytes": pp.stat().st_size,
        })
    manifest = {"type": "cain42.receipt.manifest.v1", "files": entries}
    manifest["manifest_sha256"] = sha256_hex(manifest)
    return manifest


def verify_manifest(manifest: dict[str, Any], base_dir: str | Path) -> list[dict[str, Any]]:
    issues = []
    m = dict(manifest)
    claimed = m.pop("manifest_sha256", None)
    if claimed and sha256_hex(m) != claimed:
        issues.append({"type": "manifest_hash", "message": "manifest_sha256 mismatch"})
    base = Path(base_dir)
    for entry in manifest.get("files", []):
        p = base / entry["path"]
        if not p.exists():
            issues.append({"type": "missing", "path": entry["path"]})
            continue
        actual = sha256_hex(p.read_bytes())
        if actual != entry.get("sha256"):
            issues.append({"type": "file_hash", "path": entry["path"], "expected": entry.get("sha256"), "actual": actual})
    return issues
