"""Restore historical review metadata from retained snapshots; require the original sealed SHA."""
import argparse,copy,json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def raw(d):return json.dumps(d,ensure_ascii=False,indent=2).replace('\n','\r\n').encode('utf-8')
def sha(b):return hashlib.sha256(b).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
index=read(A/'后续报审_六批10ID_0151/报审批次索引.json');rows={};verified={}
for group in index['groups']:
 p=Path(group['manifest']);assert sha(p.read_bytes())==group['manifest_sha256'];verified[str(p)]=group['manifest_sha256']
 rows.update({r['id']:r for r in read(p)['records']})
folder=A/'最终报审_38ID_0205';p=folder/'manifest.json';final=read(p);seal=read(folder/'报审封存.json')
assert final['ids']==seal['ids'] and len(final['ids'])==38
original16199=copy.deepcopy(next(r for r in final['records'] if r['id']=='16199'))
assert not original16199['ready_for_gallery'] and original16199['leader_verdict']=='pending'
proposal=copy.deepcopy(final);proposal['records']=[original16199 if sid=='16199' else copy.deepcopy(rows[sid]) for sid in final['ids']]
allowed={'at','ids','configuration_count','appearance_count','records','review_batch_frozen','ready_for_gallery','leader_verdict','self_review','actual_cover_contacts','source_root_manifest_at','leader_accepted_count_at_freeze','blocked_count','new_A_B_C','website_modified','sealed_at','actual_decoded_cover_visual_review'}
proposal={k:v for k,v in proposal.items() if k in allowed};proposal.update(ready_for_gallery=False,leader_verdict='pending')
digest=sha(raw(proposal));expected=seal['manifest_sha256'];matched=digest==expected
out={'at':datetime.now().astimezone().isoformat(),'original_final38_sealed_sha':expected,'reconstructed_final38_sha':digest,'exact_sealed_SHA_match':matched,'verified_six_original_batches':verified,'approved16199_export':'leader已批1_0352/manifest.json','root_media_unchanged':True}
if args.apply:
 assert matched,'Never overwrite a historical frozen file without matching the original sealed SHA'
 if sha(p.read_bytes())!=expected:
  backup=folder/'manifest_旧批准元数据中间态_0352前.json';assert not backup.exists();backup.write_bytes(p.read_bytes());p.write_bytes(raw(proposal))
 for row in proposal['records']:(folder/'逐款JSON'/(row['id']+'.json')).write_bytes(raw(row))
 verified[str(p)]=expected
 c=A/'新增16199_高光6秒_R8';cp=c/'manifest.json';old=read(cp)
 restored=copy.deepcopy(old);restored['records']=[original16199];restored.update(ready_for_gallery=False,leader_verdict='pending');restored.pop('acceptance_receipt',None)
 backup=c/'manifest_0352批准中间态_不接库.json';assert not backup.exists();backup.write_bytes(cp.read_bytes());cp.write_bytes(raw(restored));(c/'逐款JSON/16199.json').write_bytes(raw(original16199))
 out.update(restored_historical16199_snapshot_sha=sha(cp.read_bytes()),historical16199_basis='Retained16199 row from final38, whose complete original sealed SHA matched exactly; revert only the four approval metadata changes. No independently stored original standalone-manifest SHA was available.',applied=True)
 (A/'源审计/0352_冻结报审恢复.json').write_bytes(raw(out))
print(json.dumps(out,ensure_ascii=False))
