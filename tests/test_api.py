import json, threading, time, urllib.request
from cainreceipts.api import serve

def test_api_health_and_receipts(tmp_path):
    ledger = tmp_path/'r.jsonl'
    t=threading.Thread(target=serve, args=(str(ledger),'127.0.0.1',8799), daemon=True)
    t.start(); time.sleep(0.2)
    # health
    r=json.loads(urllib.request.urlopen('http://127.0.0.1:8799/health').read())
    assert r['ok'] is True
    # add
    req=urllib.request.Request('http://127.0.0.1:8799/receipts', data=json.dumps({'action':'tool.call','actor':'a','decision':'allow','tool':'read'}).encode(), headers={'Content-Type':'application/json'})
    r=json.loads(urllib.request.urlopen(req).read())
    assert r['ok'] is True
    # list
    r=json.loads(urllib.request.urlopen('http://127.0.0.1:8799/receipts').read())
    assert r['count']==1
    # verify
    r=json.loads(urllib.request.urlopen('http://127.0.0.1:8799/verify').read())
    assert r['ok'] is True
