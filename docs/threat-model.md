# Threat Model (v0.1)

## Protects against
- Accidental or casual post-hoc edits to receipt fields (hash mismatch).
- Broken/missing ledger entries (chain mismatch).
- File tampering detected by manifest verification.

## Does not protect against
- An attacker who can rewrite receipts *and* recompute hashes/chain (no signature/custody in v0.1).
- False claims recorded truthfully in structure but untrue in reality.
- Compromised systems that omit receipts entirely.
- Key compromise (when signatures are added) or timestamp authority compromise.

## Recommended hardening
- Store ledgers in append-only storage.
- Add cryptographic signatures (planned optional extension).
- Anchor manifests/hashes to a public timestamp/transparency log.
- Replicate ledgers to independent storage.
