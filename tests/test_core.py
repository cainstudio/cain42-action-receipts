from cainreceipts.core import build_receipt, verify_receipt_hash, verify_chain, make_manifest, verify_manifest
from pathlib import Path


def test_receipt_hash_verifies():
    r = build_receipt(action="tool.call", actor="agent:1", decision="allow", tool="read_file", inputs={"path":"/x"})
    ok, msg = verify_receipt_hash(r)
    assert ok, msg


def test_tampered_receipt_fails():
    r = build_receipt(action="tool.call", actor="agent:1", decision="allow")
    r["decision"] = "deny"
    ok, msg = verify_receipt_hash(r)
    assert not ok
    assert "hash mismatch" in msg


def test_chain_verifies_and_detects_break():
    r1 = build_receipt(action="a1", actor="a", decision="allow", prev_hash=None)
    r2 = build_receipt(action="a2", actor="a", decision="deny", prev_hash=r1["receipt_hash"])
    assert verify_chain([r1, r2]) == []

    bad = dict(r2)
    bad["prev_hash"] = "wrong"
    # recompute hash so hash is valid but chain is broken
    from cainreceipts.core import sha256_hex
    bad.pop("receipt_hash")
    bad["receipt_hash"] = sha256_hex(bad)
    issues = verify_chain([r1, bad])
    assert any(i["type"] == "chain" for i in issues)


def test_manifest_detects_tamper(tmp_path: Path):
    f = tmp_path / "receipts.jsonl"
    f.write_text('{"ok":true}\n', encoding="utf-8")
    m = make_manifest([f])
    assert verify_manifest(m, tmp_path) == []
    f.write_text('{"ok":false}\n', encoding="utf-8")
    issues = verify_manifest(m, tmp_path)
    assert any(i["type"] == "file_hash" for i in issues)
