# Receipt Spec (v1)

## Object

`type`: `cain42.action.receipt.v1`

Required fields:
- `type` (string)
- `timestamp` (ISO-8601 UTC string)
- `actor` (string)
- `action` (string)
- `decision` (string; e.g. allow/deny/require_approval/executed/failed/info)
- `inputs` (object)
- `outputs` (object)
- `metadata` (object)
- `prev_hash` (string or null)
- `receipt_hash` (hex SHA-256 string)

Optional:
- `tool` (string)

## Hashing

1. Build receipt body with all fields except `receipt_hash`.
2. Canonicalize JSON: UTF-8, sorted keys, separators `(",", ":")`, no insignificant whitespace.
3. `receipt_hash = sha256(canonical_json(body))`.

## Chain

For receipt `n > 0`, `prev_hash` must equal receipt `n-1`'s `receipt_hash`. First receipt `prev_hash` is `null`.
