"""Record a late exact-ID approval already closed in the selected approved versions; never performs production or creates approval."""
import argparse,json,hashlib
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--tag',required=True);ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--authority',type=Path,required=True);a=ap.parse_args();assert a.tag.isdigit() and len(a.tag)==4 and len(a.ids)==len(set(a.ids))==10
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a');rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=rd(B/'范围与进度.json');own={r['id']:r for r in scope['records'] if not r.get('delegated_to')};gp=B.parent/'SS_01a1f316/leader已批_汇总/manifest.json';glob={r['id']:r for r in rd(gp)['records']};selected_path=Path(scope['selected_approved_manifest']);selected={r['id']:r for r in rd(selected_path)['records']};rows=[]
authority_text=a.authority.read_text(encoding='utf-8-sig');assert all(sid in authority_text for sid in a.ids)
for sid in a.ids:
 assert own[sid].get('completed') and own[sid]['ready_for_gallery'] and glob[sid]['ready_for_gallery'] and selected[sid]['ready_for_gallery']
 assert all(selected[sid][k]['sha256']==glob[sid][k]['sha256'] for k in ['cover','detail','mp4','original_frames'])
 assert selected[sid].get('warnings',[])==glob[sid].get('warnings',[])
 rows.append(dict(id=sid,already_completed=True,media_sha256={k:selected[sid][k]['sha256'] for k in ['cover','detail','mp4','original_frames']},warnings_preserved=glob[sid].get('warnings',[])))
out=B/'已批即完成_补达0921'/('补达'+a.tag+'精确10核对.json');assert not out.exists()
r=dict(at=datetime.now().astimezone().isoformat(),dispatch_time=a.tag,ids=a.ids,records=rows,original_approval_authority=str(a.authority),original_approval_authority_sha256=sha(a.authority),selected_approved_manifest=str(selected_path),selected_approved_manifest_sha256=sha(selected_path),global_approved_manifest=str(gp),global_approved_manifest_sha256=sha(gp),new_approved_ID_events=0,new_A_B_C=[0,0,0],AWM_jobs=0,encoding_runs=0,approved_completed_count=scope['completed_configuration_count'],unapproved_ID_count=scope['unapproved_configuration_count'])
out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');scope['last_incoming_exact_approval_ack']=str(out);scope.setdefault('closed_approval_acknowledgements',[]).append(dict(tag=a.tag,receipt=str(out),sha256=sha(out)));(B/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
p=B/'接管_续做.md';s=p.read_text(encoding='utf-8');s+='\n补达'+a.tag+'精确10均原已完成、选用媒体四SHA与原批准一致，原警示保留；仅补记回执，不新增或重报。证据：`已批即完成_补达0921/'+out.name+'`。\n';p.write_text(s,encoding='utf-8')
print(json.dumps(dict(receipt=str(out),sha256=sha(out),already_done_ids=a.ids,completed=scope['completed_configuration_count'],new_A_B_C=[0,0,0]),ensure_ascii=False))
