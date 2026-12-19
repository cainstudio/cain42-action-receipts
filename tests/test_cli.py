import json, subprocess, sys, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]

def run(*args):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    return subprocess.run([sys.executable, "-m", "cainreceipts", *args], text=True, capture_output=True, env=env)


def test_add_and_verify(tmp_path: pathlib.Path):
    ledger = tmp_path / "receipts.jsonl"
    p1 = run("add", "--ledger", str(ledger), "--action", "tool.call", "--actor", "agent:1", "--decision", "allow", "--tool", "read_file", "--inputs", '{"path":"/x"}')
    assert p1.returncode == 0
    p2 = run("add", "--ledger", str(ledger), "--action", "tool.call", "--actor", "agent:1", "--decision", "deny", "--tool", "shell")
    assert p2.returncode == 0
    v = run("verify", str(ledger))
    assert v.returncode == 0
    data = json.loads(v.stdout)
    assert data["ok"] is True
    assert data["count"] == 2
