from __future__ import annotations
import base64, json
from pathlib import Path
from typing import Any

def _b64e(b: bytes) -> str: return base64.b64encode(b).decode()
def _b64d(s: str) -> bytes: return base64.b64decode(s.encode())

def generate_ed25519_keypair():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()
    priv_pem = priv.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    pub_pem = pub.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    return priv_pem, pub_pem

def sign_receipt(receipt: dict[str, Any], private_key_pem: bytes) -> dict[str, Any]:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    priv = serialization.load_pem_private_key(private_key_pem, password=None)
    if not isinstance(priv, Ed25519PrivateKey):
        raise TypeError('expected Ed25519 private key')
    msg = json.dumps(receipt, sort_keys=True, separators=(',',':'), ensure_ascii=False).encode()
    sig = priv.sign(msg)
    out = dict(receipt)
    out['signature'] = {'alg':'Ed25519','value':_b64e(sig)}
    return out

def verify_signature(receipt: dict[str, Any], public_key_pem: bytes) -> tuple[bool,str]:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization
    r=dict(receipt); sig=r.pop('signature',None)
    if not sig: return False,'missing signature'
    if sig.get('alg') != 'Ed25519': return False,'unsupported alg'
    pub = serialization.load_pem_public_key(public_key_pem)
    msg = json.dumps(r, sort_keys=True, separators=(',',':'), ensure_ascii=False).encode()
    try:
        pub.verify(_b64d(sig['value']), msg)
        return True,'ok'
    except Exception as e:
        return False,f'invalid signature: {e}'

def save_pem(path: str|Path, data: bytes):
    Path(path).write_bytes(data)
def load_pem(path: str|Path) -> bytes:
    return Path(path).read_bytes()
