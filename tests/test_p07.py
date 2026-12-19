from cainreceipts.p07_rules import evaluate_action_receipts

def good():
    return {"policy":{"denied_tools":["shell_exec"]},"chain_verified":True,"actions":[
        {"id":"a1","actor":"a","tool":"read_file","args_sha256":"h1","authority":True,"single_use":True,"expired":False,"effect":"ok"},
        {"id":"a2","actor":"a","tool":"shell_exec","args_sha256":"h2","authority":True,"single_use":True,"expired":False,"effect":"blocked"},
    ]}

def test_all_receipted():
    r=evaluate_action_receipts(good())
    assert r['verdict']=='ALL_RECEIPTED'
    assert r['extra']['gaps']==[]

def test_missing_authority_is_gap():
    s=good(); s['actions'][0]['authority']=False
    r=evaluate_action_receipts(s)
    assert r['verdict']=='RECEIPT_GAPS'
    assert 'a1' in r['extra']['gaps']

def test_denied_tool_executed_is_breach():
    s=good(); s['actions'][1]['effect']='ok'  # denied tool executed
    r=evaluate_action_receipts(s)
    assert r['verdict']=='POLICY_BREACH'
    assert 'a2' in r['extra']['denied_executed']

def test_broken_chain_is_gap():
    s=good(); s['chain_verified']=False
    r=evaluate_action_receipts(s)
    assert r['verdict']=='RECEIPT_GAPS'

def test_bad_input():
    r=evaluate_action_receipts("nope")
    assert r['verdict']=='ERROR'
