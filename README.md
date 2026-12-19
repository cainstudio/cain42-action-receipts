# CAIN-42 Action Receipts (Open Core)

**Hash-chained, verifiable receipts for AI agent actions — with an offline verifier.**

This project gives AI/agent systems a simple evidence primitive: every important action (tool call, decision, approval, execution) can emit a structured receipt that can be verified later.

It is **Open Core #2** in the CAIN-42 open-core series by FIRME AI CORPORATION.

## Why this exists

When an agent does something real, teams need to answer:
- What did the agent do?
- Who/what requested it?
- Was it allowed, denied, or approved?
- Can we trust the log wasn't tampered with?

Action Receipts provides a local, dependency-light format + verifier for that.

## 60-second quickstart

```bash
git clone https://github.com/cainstudio/cain42-action-receipts.git
cd cain42-action-receipts
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
```

Create receipts:

```bash
cain-receipts add --ledger receipts.jsonl --action tool.call --actor agent:demo --decision allow --tool read_file --inputs '{"path":"/workspace/README.md"}'
cain-receipts add --ledger receipts.jsonl --action tool.call --actor agent:demo --decision deny --tool shell --inputs '{"command":"rm -rf /"}'
```

Verify the ledger offline:

```bash
cain-receipts verify receipts.jsonl
```

Output:

```json
{"ok": true, "count": 2, "issues": []}
```

If anyone tampers with a receipt, verification fails.

## Receipt format (v1)

Each receipt is a JSON object (stored as JSONL):

```json
{
  "type": "cain42.action.receipt.v1",
  "timestamp": "2026-12-19T00:00:00+00:00",
  "actor": "agent:demo",
  "action": "tool.call",
  "tool": "read_file",
  "decision": "allow",
  "inputs": {"path": "/workspace/README.md"},
  "outputs": {},
  "metadata": {},
  "prev_hash": "... or null ...",
  "receipt_hash": "sha256(canonical receipt body)"
}
```

- `receipt_hash` = SHA-256 of the canonicalized receipt body (without `receipt_hash`).
- `prev_hash` links receipts into a hash chain (tamper-evident ledger).
- Canonicalization: JSON with sorted keys and compact separators.

## CLI

```bash
# Append a receipt (auto-links prev_hash from ledger tail)
cain-receipts add --ledger receipts.jsonl --action tool.call --actor agent:1 --decision allow --tool read_file --inputs '{"path":"/x"}'

# Verify hash + chain integrity
cain-receipts verify receipts.jsonl

# Create a manifest for files
cain-receipts manifest --out manifest.json receipts.jsonl

# Verify manifest
cain-receipts verify-manifest --manifest manifest.json --dir .
```

## Bundle verification

A bundle directory can contain:
- `receipts.jsonl`
- `manifest.json`

`cain-receipts verify ./bundle-dir` verifies manifest + receipt hashes + chain.

## Python API

```python
from cainreceipts.core import build_receipt, verify_receipt_hash, verify_chain

r1 = build_receipt(action="tool.call", actor="agent:1", decision="allow", tool="read_file", inputs={"path":"/x"})
r2 = build_receipt(action="tool.call", actor="agent:1", decision="deny", tool="shell", prev_hash=r1["receipt_hash"])

assert verify_receipt_hash(r1)[0]
assert verify_chain([r1, r2]) == []
```

## What this verifies (and what it doesn’t)

**Verifies:** receipt hash integrity, hash-chain linkage, manifest file hashes.  
**Does not (yet) verify:** Ed25519 signatures, key custody, hosted timestamps/anchoring, truthfulness of the recorded action. (Signing/anchoring are planned as optional open-core extensions; managed custody/hosting is commercial.)

See [`docs/threat-model.md`](docs/threat-model.md).

## C42-2027-07 product mapping (Community)

This repo also includes a deterministic evaluator for **C42-2027-07 Agent Action Receipts API** (2027 demo rules):

```bash
cain-receipts evaluate-p07 examples/p07_sample.json
```

It checks per-action authority, single-use, expiry, effect recording, args hash, policy allow/deny, and batch chain verification.

## Pairs well with

- [cain42-mcpgate-core](https://github.com/cainstudio/cain42-mcpgate-core) — policy gate for tool calls (Open Core #1)

## Open core boundary

**Open (this repo):** receipt format, local builder, hash-chain verifier, manifest verifier, CLI/SDK.  
**Commercial/hosted (separate):** key management, signing custody, hosted evidence vault/search, Rekor/timestamp anchoring service, org dashboards/compliance exports.

## Status & safety

- Status: **v0.1.0 open-core preview**
- Local evidence integrity tool, not tamper-proof custody.
- No AGI claims. No third-party certification claimed.

## License

Apache-2.0 © 2026 FIRME AI CORPORATION. See [LICENSE](LICENSE).
