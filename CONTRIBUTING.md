# Contributing

## Dev setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e . pytest
PYTHONPATH=src pytest -q
```

## Guidelines
- Keep verification stdlib-first and offline.
- Never weaken hash/chain verification.
- Add tests for any format or verifier change.
- Do not include private keys or secrets.
