import pytest
pytest.importorskip('cryptography')
from cainreceipts.core import build_receipt
from cainreceipts.crypto import generate_ed25519_keypair, sign_receipt, verify_signature

def test_sign_and_verify():
    priv,pub = generate_ed25519_keypair()
    r=build_receipt(action='tool.call', actor='agent:1', decision='allow')
    signed=sign_receipt(r, priv)
    ok,msg=verify_signature(signed,pub)
    assert ok, msg

def test_tampered_signature_fails():
    priv,pub = generate_ed25519_keypair()
    r=build_receipt(action='tool.call', actor='agent:1', decision='allow')
    signed=sign_receipt(r, priv)
    signed['decision']='deny'
    ok,msg=verify_signature(signed,pub)
    assert not ok
