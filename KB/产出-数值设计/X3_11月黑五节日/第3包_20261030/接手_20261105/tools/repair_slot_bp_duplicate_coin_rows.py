"""Correct only new draft reward rows; preserve source artifacts and old exports."""
import json,hashlib
from pathlib import Path
from replay_slot_config_mr import Records
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039'
for plan in ['A','B']:
 d=O/f'方案{plan}';meta=json.loads((d/'配置草案.json').read_text(encoding='utf-8'));w=Path(meta['wt']);p=w/'gdconfig/tsv/Reward__Reward.tsv';before=p.read_bytes();t=Records(before);h=t.rows[5];gi=h.index('RewardID');ii=h.index('ItemID');oi=h.index('DisplayOrder');uid=h.index('ID');groups=set(meta['reward_groups_new']);seen=set();removed=[]
 for j,row in enumerate(t.rows):
  if j<6 or not row or row[gi] not in groups:continue
  if row[ii]=='3791001':
   if row[gi] in seen:removed.append({'original_row_id':row[uid],'group':row[gi],'duplicate_qty':row[h.index('MinNum')]});t.change(j,[]);continue
   seen.add(row[gi])
 seq=meta['reward_seq_start'];orders={}
 for j,row in enumerate(t.rows):
  if j<6 or not row or row[gi] not in groups:continue
  r=row.copy();r[uid]=str(seq);seq+=1;orders[r[gi]]=orders.get(r[gi],0)+1;r[oi]=str(orders[r[gi]]);t.change(j,r)
 assert len(removed)==14,(plan,len(removed));assert all(v>=1 for v in orders.values());p.write_bytes(t.bytes());meta['paths']['gdconfig/tsv/Reward__Reward.tsv']=hashlib.sha256(t.bytes()).hexdigest();meta['reward_seq_end']=seq-1;meta['coin_group_aggregation_repair']={'removed_duplicate_rows':removed,'old_export':'export_attempt1.log is historical and superseded by attempt2','before_sha256':hashlib.sha256(before).hexdigest(),'after_sha256':hashlib.sha256(t.bytes()).hexdigest()};(d/'配置草案.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');print(plan,'removed',len(removed),'new_seq_end',seq-1)
