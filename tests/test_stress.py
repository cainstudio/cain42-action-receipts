from cainreceipts.core import build_receipt, verify_chain

def test_1000_receipts_chain():
    receipts=[]; prev=None
    for i in range(1000):
        r=build_receipt(action='tool.call', actor='agent:1', decision='allow', tool='t', prev_hash=prev)
        receipts.append(r); prev=r['receipt_hash']
    assert verify_chain(receipts)==[]
