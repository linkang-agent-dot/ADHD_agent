"""Read verified daily-gift precedent and audit proposal-only candidate IDs."""
from pathlib import Path
import csv,io,json,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/每日礼包_案例换皮_2001'
REPO=r'C:\x3-project';SRC='82fa53e7a13fa47a05e708de0998131263ef8d6d'
def tab(rev,name):
 raw=subprocess.check_output(['git','-C',REPO,'show',rev+':gdconfig/tsv/'+name+'.tsv'])
 a=csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t')
 for _ in range(6):h=next(a)
 ix=[(i,k) for i,k in enumerate(h) if k and not k.startswith('列')]
 return [{k:r[i] for i,k in ix if i<len(r) and r[i]} for r in a if r and r[0].isdigit()],hashlib.sha256(raw).hexdigest()
def main():
 OUT.mkdir(parents=True,exist_ok=True);source={};sha={}
 for name,field,values in [('ActvOnline__ActvOnline','ID',['103913','101048']),('ActvKVKTask__ActvKvkTask','Group',['3911']),('Reward__Reward','RewardID',['15720006','85314','82062241']),('ActvOnline__ActvEmbeddedTask','ChildActvID',['103913']),('ActvOnline__ActvGroupSchedule','MainActvID',['108502']),('Pack__Pack','ID',['208504','4903078']),('Pack__PackPrice','Id',['105','107'])]:
  rows,sha[name]=tab(SRC,name);source[name]=[x for x in rows if x.get(field) in values]
 refs={r:subprocess.check_output(['git','-C',REPO,'rev-parse','origin/'+r]).decode().strip() for r in ['dev','dev_festival','dev_festival_11','qa']}
 specs=[('ActvOnline__ActvOnline','ID',103920),('ActvKVKTask__ActvKvkTask','ID',130),('ActvKVKTask__ActvKvkTask','Group',3920),('Reward__Reward','ID',41009500),('Reward__Reward','RewardID',82062480),('ActvOnline__ActvEmbeddedTask','ID',31),('ActvOnline__ActvGroupSchedule','ID',10810)]
 cache={};audit=[];candidates=[]
 for table,col,start in specs:
  sets={}
  for branch,rev in refs.items():
   key=(branch,table)
   if key not in cache:cache[key]=tab(rev,table)
   sets[branch]={x[col] for x in cache[key][0] if col in x}
  value=start
  while any(str(value) in st for st in sets.values()):value+=1
  candidates.append({'table':table,'column':col,'candidate':str(value),'reserved':False})
  for branch,rev in refs.items():audit.append({'branch':branch,'commit':rev,'table':table,'column':col,'candidate':str(value),'exists':str(value) in sets[branch],'table_sha256':cache[(branch,table)][1]})
 current=refs['dev_festival_11'];arts={}
 for table,col,values in [('ActvOnline__ActvOnline','ID',['10072106','10072109','103016']),('Item__Item','ID',['8501001','9201070'])]:
  rr,_=tab(current,table);arts[table]=[x for x in rr if x.get(col) in values]
 prior=json.loads((ROOT/'收口_20261109/每日礼包_活跃增强_2001/温和20/每日礼包模型.json').read_text(encoding='utf-8'))
 steady=json.loads((ROOT/'基础收益表_20261109/data/steady.json').read_text(encoding='utf-8'));vals=[]
 for k in ['21760001|免费竿|cur|cur','21760001|跳过动画竿|conf|cur']:
  x=steady[k];vals.append((x['point']+x['hit']+x['comp'])*.048)
 d={'status':'CLONE_PROPOSAL_NOT_CONFIGURED','source_mr':'https://git.tap4fun.com/x3/x3-project/-/merge_requests/5082','source_commit':SRC,'source':source,'source_sha256':sha,'branches':refs,'candidate_ids':candidates,'id_audit':audit,'art_references':arts,'reference_type29':prior['source']['3012'],'cash_gate_usd':4.99,'source_shovel':5,'proposed_bait':5,'optional_unapproved_bait':6,'entry_gross_unit_usd':{'shovel':9.99/50,'bait':9.99/50},'coin_usd':.048,'basis_table4_bait_ev_usd':vals,'bait_ev_award_usd':[x*5 for x in vals],'maximum_7day_direct_bait':35,'configuration_written':False,'pack_changes':[]}
 (OUT/'换皮源与ID查重.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'candidate_ids':candidates,'audits':len(audit),'free_in_all':not any(x['exists'] for x in audit),'source_task':source['ActvKVKTask__ActvKvkTask'],'source_reward':source['Reward__Reward'],'source_embedded':source['ActvOnline__ActvEmbeddedTask']},ensure_ascii=False))
if __name__=='__main__':main()
