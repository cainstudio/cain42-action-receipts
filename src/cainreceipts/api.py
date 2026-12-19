from __future__ import annotations
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
from .core import load_jsonl, append_jsonl, verify_chain, build_receipt

def serve(ledger: str, host='127.0.0.1', port=8788):
    ledger = os.path.abspath(ledger)
    class H(BaseHTTPRequestHandler):
        def _json(self, code, obj):
            b=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(code); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
        def _body(self):
            n=int(self.headers.get('Content-Length','0')); return json.loads(self.rfile.read(n) or b'{}')
        def do_GET(self):
            p=urlparse(self.path).path
            if p=='/health': return self._json(200,{'ok':True,'ledger':ledger})
            if p=='/receipts':
                items=load_jsonl(ledger) if os.path.exists(ledger) else []
                return self._json(200,{'ok':True,'count':len(items),'items':items})
            if p=='/verify':
                items=load_jsonl(ledger) if os.path.exists(ledger) else []
                issues=verify_chain(items); return self._json(200,{'ok':len(issues)==0,'count':len(items),'issues':issues})
            return self._json(404,{'error':'not found'})
        def do_POST(self):
            p=urlparse(self.path).path
            body=self._body()
            if p=='/receipts':
                prev=None
                if os.path.exists(ledger):
                    items=load_jsonl(ledger); prev=items[-1].get('receipt_hash') if items else None
                r=build_receipt(action=body.get('action','tool.call'), actor=body.get('actor','unknown'), decision=body.get('decision','info'), tool=body.get('tool'), inputs=body.get('inputs'), outputs=body.get('outputs'), metadata=body.get('metadata'), prev_hash=prev)
                append_jsonl(ledger,r); return self._json(201,{'ok':True,'receipt':r})
            if p=='/verify':
                items=body.get('items') or []
                issues=verify_chain(items); return self._json(200,{'ok':len(issues)==0,'count':len(items),'issues':issues})
            return self._json(404,{'error':'not found'})
        def log_message(self, fmt, *args): pass
    HTTPServer((host,port),H).serve_forever()
