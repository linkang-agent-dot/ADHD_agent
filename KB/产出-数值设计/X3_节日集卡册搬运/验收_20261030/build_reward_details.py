"""Expand exact handbook rewards and derive presentation percentages; no config edits."""
from pathlib import Path
import json,csv,io,subprocess,hashlib,collections
R=Path(__file__).resolve().parent
d=json.loads((R/'配置审计_冻结版本.json').read_text(encoding='utf8'))
m=json.loads((R/'玩家路径_条件模拟.json').read_text(encoding='utf8'))
raw=subprocess.check_output(['git','-C','C:/x3-project','show',d['source_ref']+':gdconfig/tsv/Item__Item.tsv'])
assert hashlib.sha256(raw).hexdigest()==d['tables']['Item__Item']['sha256']
rs=list(csv.reader(io.StringIO(raw.decode('utf8')),delimiter='\t'));hi=next(i for i,r in enumerate(rs) if r and r[0]=='ID')
items={r[0]:dict(zip(rs[hi],r)) for r in rs[hi+1:] if r and r[0].isdigit()}
names={i:r['Name'] for i,r in items.items()}
def rewards(rows):
    out=[]
    for r in rows:
        assert r['ItemType']=='1' and r['DropType']=='1'
        assert not r['MaxNum'] or r['MinNum']==r['MaxNum']
        out.append({'item_id':r['ItemID'],'name':names[r['ItemID']],'quantity':int(r['MinNum'])})
    return out
cards=[{'id':c['Id'],'chapter':c['Category'],'name':c['LcName'],'star':int(c['Star']),
        'normal':rewards(c['_free']),'black':rewards(c['_black'])} for c in d['cards']]
pools={}
for c in d['chests']:
    if c['ID'] not in ('230018','230019','230020'):continue
    total=sum(int(r['DropPara']) for r in c['_reward']);assert total==10000
    entries=[]
    for r in c['_reward']:
        assert r['ItemType']=='1' and r['DropType']=='2' and not r['MaxNum']
        entries.append({'item_id':r['ItemID'],'name':names[r['ItemID']],'quantity':int(r['MinNum']),
                        'weight':int(r['DropPara']),'probability':int(r['DropPara'])/total})
    pools[c['ID']]={'name':c['Name'],'entries':entries,'weight_sum':total,'one_prize_per_box':True}
tiers=[]
for name,x in m['result'].items():
    if x['assumptions'].get('policy')=='save' or x['assumptions'].get('daily'):continue
    counts=[x['median_by_day'][i] for i in (6,13,20)]
    tiers.append({'source_scenario':name,'collected_by_day':counts,'collection_percentage':[n/54*100 for n in counts],
      'full_collection_rate':x['completion_rate'],'diamond_median':x['diamonds_median'],
      'cash_source':x['usd_median'],'cash_current':x['usd_median'],
      'assumptions':x['assumptions']})
out={'source_ref':d['source_ref'],'item_table_sha256':hashlib.sha256(raw).hexdigest(),'item_names':names,
     'cards':cards,'pools':pools,'groups':[{'name':g['LcName'],'id':g['Id'],'reward':rewards(g['_reward'])} for g in d['groups']],
     'book_rewards':rewards(d['book_rewards']),'tiers':tiers,
     'goal':{'pass_usd':19.99,'daily_usd':[.99,2.99,4.99],'sprint_usd':None,'skin_bundle_usd':49.99,'sprint_contents':None,'current_config_pass_usd':19.99,'config_changed':False},
     'module_count':{'existing':6,'planned_skin_bundle':1,'total_with_plan':7,'basis':'six existing footer functions + one planned skin bundle; external activities excluded'}}
# Keep only names actually shown by the report rather than the full unrelated Item catalog.
needed={r['item_id'] for c in cards for k in ('normal','black') for r in c[k]}
needed.update(r['item_id'] for p in pools.values() for r in p['entries'])
needed.update(r['item_id'] for g in out['groups'] for r in g['reward']);needed.update(r['item_id'] for r in out['book_rewards'])
out['item_names']={k:names[k] for k in sorted(needed,key=int)}
(R/'修订v2_奖励细则与收集百分比.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'cards':len(cards),'pools':[(k,len(v['entries']),v['weight_sum']) for k,v in pools.items()],
 'tiers':[(x['source_scenario'],x['collection_percentage'],x['cash_current']) for x in tiers]},ensure_ascii=False))
