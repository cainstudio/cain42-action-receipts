from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import (
    append_jsonl,
    build_receipt,
    load_jsonl,
    make_manifest,
    verify_chain,
    verify_manifest,
    write_jsonl,
)


def cmd_add(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    prev_hash = None
    if ledger.exists():
        items = load_jsonl(ledger)
        if items:
            prev_hash = items[-1].get("receipt_hash")
    receipt = build_receipt(
        action=args.action,
        actor=args.actor,
        decision=args.decision,
        tool=args.tool,
        inputs=json.loads(args.inputs) if args.inputs else {},
        outputs=json.loads(args.outputs) if args.outputs else {},
        metadata=json.loads(args.metadata) if args.metadata else {},
        prev_hash=prev_hash,
    )
    append_jsonl(ledger, receipt)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    path = Path(args.path)
    if path.is_dir():
        receipts_path = path / "receipts.jsonl"
        manifest_path = path / "manifest.json"
        issues = []
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            issues.extend(verify_manifest(manifest, path))
        if receipts_path.exists():
            receipts = load_jsonl(receipts_path)
            issues.extend(verify_chain(receipts))
        else:
            issues.append({"type": "missing", "message": "receipts.jsonl not found"})
        result = {"ok": len(issues) == 0, "issues": issues}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 2
    else:
        receipts = load_jsonl(path)
        issues = verify_chain(receipts)
        result = {"ok": len(issues) == 0, "count": len(receipts), "issues": issues}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 2


def cmd_manifest(args: argparse.Namespace) -> int:
    files = [Path(p) for p in args.files]
    manifest = make_manifest(files)
    out = Path(args.out)
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "out": str(out), "files": len(files)}, ensure_ascii=False))
    return 0


def cmd_verify_manifest(args: argparse.Namespace) -> int:
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    issues = verify_manifest(manifest, args.dir)
    result = {"ok": len(issues) == 0, "issues": issues}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 2


def cmd_evaluate(args: argparse.Namespace) -> int:
    from .p07_rules import evaluate_action_receipts
    sample = json.loads(Path(args.sample).read_text(encoding="utf-8"))
    result = evaluate_action_receipts(sample)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["verdict"] == "ALL_RECEIPTED" else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="cain-receipts", description="CAIN-42 Action Receipts: create and verify hash-chained agent action receipts.")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add", help="Append a receipt to a JSONL ledger")
    a.add_argument("--ledger", required=True, help="Path to receipts.jsonl")
    a.add_argument("--action", required=True)
    a.add_argument("--actor", required=True)
    a.add_argument("--decision", required=True, choices=["allow", "deny", "require_approval", "executed", "failed", "info"])
    a.add_argument("--tool")
    a.add_argument("--inputs", help="JSON object")
    a.add_argument("--outputs", help="JSON object")
    a.add_argument("--metadata", help="JSON object")
    a.set_defaults(func=cmd_add)

    v = sub.add_parser("verify", help="Verify a receipts.jsonl file or a bundle directory")
    v.add_argument("path", help="Path to receipts.jsonl or bundle directory")
    v.set_defaults(func=cmd_verify)

    m = sub.add_parser("manifest", help="Create a SHA256 manifest for files")
    m.add_argument("--out", required=True)
    m.add_argument("files", nargs="+")
    m.set_defaults(func=cmd_manifest)

    vm = sub.add_parser("verify-manifest", help="Verify a manifest against files in a directory")
    vm.add_argument("--manifest", required=True)
    vm.add_argument("--dir", required=True)
    vm.set_defaults(func=cmd_verify_manifest)

    ev = sub.add_parser("evaluate-p07", help="Evaluate C42-2027-07 Agent Action Receipts sample")
    ev.add_argument("sample", help="Path to sample JSON")
    ev.set_defaults(func=cmd_evaluate)

    return p


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
