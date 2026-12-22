"""Exact rational cash-anchor equivalence and integer-granularity comparison."""
from pathlib import Path
from fractions import Fraction
import json,runpy,contextlib,io
P=Path(__file__).parent
with contextlib.redirect_stdout(io.StringIO()):ns=runpy.run_path(str(P/'read_sources.py'))
f=json.loads((P/'source_facts.json').read_text(encoding='utf-8'))
def qty(pack,item):
    rs=[r for r in pack['rewards'] if r.get('ItemID')==item]
    assert all(r.get('DropType')=='1' and r.get('DropPara')=='10000' and not r.get('MaxNum') for r in rs)
    return sum(int(r['MinNum']) for r in rs)
by={p['pack']['ID']:p for p in f['anchors']}
pair_ids=[('212140','3791101'),('212142','3791102'),('212144','3791103'),('212146','3791104'),('212148','3791105')]
pairs=[]
for k,s in pair_ids:
    a,b=by[k],by[s]
    ca=int(a['price_row']['Dollar']);cb=int(b['price_row']['Dollar']);assert ca==cb
    qk,qs=qty(a,'1242'),qty(b,'3791001')
    extras=lambda x:{r['ItemID']:int(r['MinNum']) for r in x['rewards'] if r['ItemID'] not in {'1242','3791001'}}
    assert extras(a)==extras(b)
    pairs.append({'key_pack':k,'slot_pack':s,'price_usd':ca/100,'keys':qk,'slot_coins':qs,
      'key_unit_usd':float(Fraction(ca,100*qk)),'slot_unit_usd':float(Fraction(cb,100*qs)),
      'coins_per_key':float(Fraction(qs,qk)),'same_other_rewards':extras(a)})
assert len({p['coins_per_key'] for p in pairs})==1
key_price=Fraction(499,2000);coin_price=Fraction(499,2500)
rate=key_price/coin_price
ideal_stage=5*rate;ideal_invite=rate
round_half_up=lambda x:(2*x.numerator+x.denominator)//(2*x.denominator)
simple_stage=round_half_up(ideal_stage);simple_invite=round_half_up(ideal_invite)
days=7;invites=days*5;stages=4;old_keys=stages*5+invites
target_coins=old_keys*rate
# Both configured reward groups remain one positive integer constant each.
best=min(((abs(stages*s+invites*i-target_coins),s,i) for s in range(1,30) for i in range(1,6)))
def proposal(s,i):
    coins=stages*s+invites*i;old=old_keys*key_price;new=coins*coin_price
    return {'per_stage':s,'per_invite':i,'stage_total_coins':stages*s,'invite_total_coins':invites*i,
      'coins_total':coins,'old_usd':float(old),'new_usd':float(new),'delta_usd':float(new-old),
      'delta_percent':float((new/old-1)*100)}
fact={'source_ref':f['ref'],'key_unit_usd':float(key_price),'slot_unit_usd':float(coin_price),
 'key_anchor_pack':'130109 / 212140','slot_anchor_pack':'3791121 / 3791101',
 'coins_per_key':float(rate),'paid_chain_pairs':pairs,'days':days,'stages':stages,'invitations':invites,
 'old_keys_total':old_keys,'ideal_per_stage':float(ideal_stage),'ideal_per_invite':float(ideal_invite),
 'ideal_coins_total':float(target_coins),'simple_rounding':proposal(simple_stage,simple_invite),
 'recommended_period_balanced':proposal(best[1],best[2]),
 'rounding_note':'8/1为全期总额调平，不是6.25的直接取整；用户批准前不落配置。'}
comparisons={}
for n in ['ActvOnline__ActvOnline','ActvVisitPack__ActvVisitPack','ActvVisitPack__ActvVisitPackReward','Item__Item']:
 comparisons[n]=f[n]==f[n+'_df']
fact['audit_vs_df_selected_rows_equal']=comparisons
table=ns['table']
for name in ['Pack__Pack','Pack__PackPrice','Reward__Reward','Pack__ChainPack']:
    # Full table identity is simple evidence here, not a permission to rewrite it.
    fact.setdefault('audit_vs_df_tables_equal',{})[name]=table(name)==table(name,ns['DF'])
dfpacks={r['ID']:r for r in table('Pack__Pack',ns['DF'])}
critical_pack_fields=['ID','Price','Content','IsOn']
fact['selected_anchor_packs_equal']=all(
    [a['pack'].get(k) for k in critical_pack_fields]==[dfpacks[a['pack']['ID']].get(k) for k in critical_pack_fields]
    for a in f['anchors'])
dfrewards=table('Reward__Reward',ns['DF'])
reward_groups={'2097','2098'}|{a['pack'].get('Content') for a in f['anchors']}
reward_fields=['ID','RewardID','ItemType','ItemID','MinNum','MaxNum','DropType','DropPara']
relevant=lambda rs:sorted(tuple(r.get(k,'') for k in reward_fields) for r in rs if r.get('RewardID') in reward_groups)
fact['selected_anchor_and_visit_rewards_equal']=relevant(ns['rewards'])==relevant(dfrewards)
vipack=next(r for r in ns['packs'] if r['ID']=='211173')
fact['visit_purchase_pack']=vipack
fact['visit_purchase_contents']=[r for r in ns['rewards'] if r.get('RewardID')==vipack.get('Content')]
fact['invitation_item_reward_rows']=[r for r in ns['rewards'] if r.get('ItemID')=='1244']
(P/'calculation.json').write_text(json.dumps(fact,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:fact[k] for k in ['key_unit_usd','slot_unit_usd','coins_per_key','simple_rounding','recommended_period_balanced','selected_anchor_packs_equal','selected_anchor_and_visit_rewards_equal','visit_purchase_pack','visit_purchase_contents','invitation_item_reward_rows']},ensure_ascii=False,indent=2))
