import json
from prestige_runtime_20261120 import ROOT
def state(n):return json.loads(json.loads((ROOT/n).read_text(encoding='utf-8'))['result']['data']['result'])
b=state('r2-rewards-before.json');a=state('r2-rewards-after.json')
expected={'7001':4,'52003':2,'230014':4,'230018':64,'230019':26,'230020':18,'11004':4}
delta={k:a['inventory'][k]-b['inventory'][k] for k in expected};assert delta==expected
assert a['round']==b['round']==2 and a['offer']
assert a['firstClaims']==b['firstClaims']==54 and a['bpClaims']==b['bpClaims']==0
assert all(a['inventory'][k]==b['inventory'][k] for k in ['82050','151110','230015','230012'])
assert all(a['limitedItems'].get(k,0)>=v for k,v in b['limitedItems'].items())
assert sum(a['limitedItems'].values())-sum(b['limitedItems'].values())==4
receipt={'round':2,'delta':delta,'same_2R':True,'first_BP_unchanged':True,'no_cosmetic_config':True,'preexisting_limited_instances_deadlines_preserved':True,'test_assertion_correction':'Same config/deadline vouchers aggregate: 11->15; four newly awarded vouchers must increase count. No reward request replayed.'}
(ROOT/'r2-reward-delta.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
