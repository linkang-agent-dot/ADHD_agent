from query_candidates import OUT
import json,collections
def load(name):return json.loads((OUT/(name+'.json')).read_text(encoding='utf-8'))['data']
cfg=json.loads((OUT/'config_snapshot.json').read_text(encoding='utf-8'))['tables']
packs={r[0]:r for r in cfg['Pack__Pack'][6:] if r and r[0].isdigit()}
items={r[0]:r for r in cfg['Item__Item'][6:] if r and r[0].isdigit()}
rewards=collections.defaultdict(list)
for r in cfg['Reward__Reward'][6:]:
 if len(r)>8:rewards[r[1]].append(r)
dim={r['iap_id']:r for r in load('iap_dictionary')}
active={r['phase']:r for r in load('age30_active')};payers={r['phase']:r for r in load('age30_payers')}
sales=collections.defaultdict(dict)
for r in load('age30_sales'):sales[r['iap_id']][r['phase']]=r
out=[]
for i,ph in sales.items():
 p=packs.get(i);d=dim.get(i,{})
 if not p:continue
 early=ph.get('D8-30',{});late=ph.get('D91-180',{})
 em=early.get('gmv',0)/active['D8-30']['active_userdays']*1000;lm=late.get('gmv',0)/active['D91-180']['active_userdays']*1000
 ep=early.get('buying_userdays',0)/payers['D8-30']['payer_userdays']*100;lp=late.get('buying_userdays',0)/payers['D91-180']['payer_userdays']*100
 rr=rewards[p[13]]
 row={'id':i,'name':p[35] or p[2],'internal':p[2],'type':p[9],'on':p[12],'price_id':p[7], 'gmv':round(sum(r['gmv'] for r in ph.values()),2),
 'early_gmv':early.get('gmv',0),'late_gmv':late.get('gmv',0),'early_buyers':early.get('buyers',0),'late_buyers':late.get('buyers',0),
 'early_per1000active':em,'late_per1000active':lm,'retention':lm/em if em else None,'early_payerday_pen':ep,'late_payerday_pen':lp,
 'dim':[d.get(k) for k in ['iap_type','iap_type2','iap_type3','iap_type4']],
 'rewards':[{'type':r[2],'item':r[3],
 'name':items[r[3]][1] if r[2]=='1' and r[3] in items else '非Item或未核',
 'reward_note_untrusted':r[4],'qty':r[5],'max':r[6],'drop':r[7],'para':r[8],
 'use':items.get(r[3],['']*7)[6]} for r in rr]}
 out.append(row)
out.sort(key=lambda r:-r['early_gmv'])
expected={'52003':'万能传奇信物','19003':'传奇技能书','2022':'100 VIP点数','1002':'钻石'}
for row in out:
 for r in row['rewards']:
  if r['type']=='1' and r['item'] in expected:assert r['name']==expected[r['item']],r
(OUT/'candidate_matrix.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for r in out[:75]:print(json.dumps(r,ensure_ascii=False))
