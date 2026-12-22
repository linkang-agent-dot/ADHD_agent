"""Register exact leader-approved frozen SS media without modifying source reports or recounting production."""
import argparse,copy,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--expected-sha',required=True);ap.add_argument('--ids',required=True);ap.add_argument('--dispatch-time',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
source=A/a.source;D=A/a.output;assert source.is_relative_to(A) and D.parent==A and source.is_file() and sha(source)==a.expected_sha and not D.exists()
ids=a.ids.split(',');m=read(source);assert len(ids)==len(set(ids))==10 and set(ids)==set(m['ids']) and m['configuration_count']==10 and not m['ready_for_gallery'];byid={r['id']:r for r in m['records']};assert set(byid)==set(ids)
at=datetime.now().astimezone().isoformat();root=read(A/'manifest.json');rootsha=sha(A/'manifest.json');existing={r['id']:r for r in root['records']};own=set(read(A/'本窗当前_范围与进度.json')['ids']);assert set(ids)<=own
sf=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(sf);events=copy.deepcopy(state['qualified_events']);first=A/'leader已批_首10_0754/manifest.json';firstsha=sha(first);firstm=read(first);assert firstm['ready_for_gallery']
keys=['cover','detail','mp4','original_frames'];records=[]
for sid in ids:
 rec=copy.deepcopy(byid[sid]);assert rec['qualified'] and rec['max_foreground_edge_pixels']==rec['max_exact_magenta_pixels']==0 and rec['max_motion_pixels']>0
 for key in keys:
  info=rec[key];p=Path(info['path']);assert p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256']
 combined=hashlib.sha256(''.join(rec[k]['sha256'] for k in keys).encode()).hexdigest();assert combined==rec['combined_media_sha256'] and rec['cover']['bytes']<=3*2**20 and rec['cover']['duration_ms']<=6000
 assert existing[sid]['combined_media_sha256']==combined,('Current version differs: preserve newer media and record historical-only approval',sid)
 rec.update(leader_verdict='通过',ready_for_gallery=True,leader_approval_time=a.dispatch_time,leader_approval_received_at=at,approval_source_manifest=str(source),approval_source_manifest_sha256=a.expected_sha,leader_acceptance_receipt=str(D/'验收回执.json'))
 records.append(rec);print('APPROVED_MEDIA_BOUND '+sid,flush=True)
formal=copy.deepcopy(m);formal.update(at=at,ids=ids,records=records,leader_dispatch_time=a.dispatch_time,leader_accepted_count=10,leader_pending_count=0,leader_verdict='通过',ready_for_gallery=True,source_frozen_manifest=str(source),source_frozen_manifest_sha256=a.expected_sha,original_batch_production_A_B_C=m.get('new_A_B_C'),new_A_B_C=[0,0,0],approval_only_no_new_render=True)
receipt={'at_recorded':at,'leader_dispatch_time':a.dispatch_time,'ids':ids,'source_manifest':str(source),'source_manifest_sha256':a.expected_sha,'approved_combined_media_sha256':{r['id']:r['combined_media_sha256'] for r in records},'no_approval_inheritance_to_new_media':True,'new_A_B_C':[0,0,0],'original_source_or_media_modified':False,'website_modified':False}
D.mkdir();write(D/'manifest.json',formal);write(D/'验收回执.json',receipt)
for rec in records:write(D/'逐款JSON'/(rec['id']+'.json'),rec)
for key,hkey in [('contact_sheet','contact_sheet_sha256'),('native_contact_sheet','native_contact_sheet_sha256')]:
 p=Path(m[key]);assert sha(p)==m[hkey];shutil.copyfile(p,D/p.name)
(D/'README.md').write_text('# SS批量001：leader精确10已批\n\n精确ID：'+','.join(ids)+'。leader '+a.dispatch_time+'放行，补达时按原冻结报审及四类媒体SHA核对；仅本版本ready=true。原报审和媒体不改，原周期/取景/逐款警告完整保留；批准不重复计A/B/C。\n',encoding='utf-8')
aggregate=A/'leader已批_汇总';assert not aggregate.exists();aggregate.mkdir();allrecords=copy.deepcopy(firstm['records'])+records;assert len({r['id'] for r in allrecords})==20 and all(r['ready_for_gallery'] and r['leader_verdict']=='通过' for r in allrecords)
allm={'at':at,'game':'SS','ids':[r['id'] for r in allrecords],'records':allrecords,'configuration_count':20,'appearance_count':20,'leader_accepted_count':20,'ready_for_gallery':True,'new_A_B_C':[0,0,0],'approval_sources':[{'manifest':str(first),'sha256':firstsha},{'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json')}],'website_modified':False};write(aggregate/'manifest.json',allm)
(aggregate/'README.md').write_text('# SS当前已批20\n\n07:54首10和09:01批量001精确10合并，以[manifest](manifest.json)绑定原媒体版本。首批29201204保主体偏小标签；所有原警告保留。新渲染版本不继承批准，未改网页，新增A/B/C=0/0/0。\n',encoding='utf-8')
assert sha(A/'manifest.json')==rootsha
for rec in records:
 existing[rec['id']].update({k:rec[k] for k in ['leader_verdict','ready_for_gallery','leader_approval_time','leader_approval_received_at','approval_source_manifest','approval_source_manifest_sha256','leader_acceptance_receipt']})
own_done={sid for sid,r in existing.items() if sid in own and r.get('qualified')};own_approved={sid for sid in own_done if existing[sid].get('leader_verdict')=='通过' and existing[sid].get('ready_for_gallery')};assert len(own_done)==46 and len(own_approved)==10
root.update(at=at,records=list(existing.values()),configuration_count=len(existing),appearance_count=len(existing),qualified_count=sum(bool(r.get('qualified')) for r in existing.values()),leader_accepted_count=sum(r.get('leader_verdict')=='通过' and bool(r.get('ready_for_gallery')) for r in existing.values()),leader_pending_count=sum(bool(r.get('qualified')) and r.get('leader_verdict')!='通过' for r in existing.values()),own_assigned_self_verified_count=46,own_assigned_leader_approved_count=10,own_assigned_leader_pending_count=36,approved_manifest=str(aggregate/'manifest.json'),approved_manifest_sha256=sha(aggregate/'manifest.json'),ready_for_gallery=False,status='SS20_approved_other_exact_versions_pending',latest_update_kind='leader approval only, no new rendering or production count');write(A/'manifest.json',root)
state.update(SS_leader_approved_manifest=str(aggregate/'manifest.json'),SS_leader_approved_ids=allm['ids'],SS_leader_approved_count=20,SS_own_leader_approved_ids=sorted(own_approved),SS_own_leader_pending_count=36,SS_approval_recorded_at=at);assert state['qualified_events']==events;write(sf,state);assert read(sf)['qualified_events']==events
assert sha(source)==a.expected_sha and sha(first)==firstsha
print(json.dumps({'approved_batch':str(D/'manifest.json'),'approved_batch_SHA256':sha(D/'manifest.json'),'approved_total':20,'own_self_verified':46,'own_approved':10,'own_pending_leader':36,'remaining':127,'new_A_B_C':[0,0,0],'source_and_media_unchanged':True,'events_unchanged':len(events)},ensure_ascii=False))
