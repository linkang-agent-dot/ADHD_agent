"""Freeze one self-reviewed SS bulk batch, with contacts in the actual delivery folder."""
import argparse,hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageSequence
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--group',required=True);ap.add_argument('--name',required=True);a=ap.parse_args();assert '/' not in a.name and '\\' not in a.name
task=read(A/'批量原生作业.json')['jobs'][a.group];note=read(A/'批量逐组自验.json')[a.group];nativejob=task['native_job'];encodejob=task['encode_job'];source=E/'原生输入'/task['native_input'];encsource=E/'导出输入'/task['encode_input'];N=E/'原生作业'/nativejob/'out';O=E/'导出作业'/encodejob/'out';D=A/a.name;assert not D.exists();m=read(O/'manifest.json');assert m['candidate_count']>0 and note['verdict']=='self_visual_pass'
selected=[r for r in m['records'] if r['id'] in note['accepted_ids']];held=[r['id'] for r in m['records'] if r['id'] not in note['accepted_ids']]
assert selected and note['accepted_ids']==[r['id'] for r in selected] and set(held)==set(note.get('held_ids',{}))
m['blocked']=list(m['blocked'])+[{'id':sid,'error':note['held_ids'][sid],'scope':'visual review held; encoder candidate is not a qualification'} for sid in held]
assert note['native_contact_sha256']==sha(O/'native_contact.png') and note['cover_contact_sha256']==sha(O/'cover_decoded_contact.png')
assigned=set(read(A/'批量303_范围与进度.json')['ids']);assert set(note['accepted_ids'])<=assigned
ownership=read(A/'分工对齐_0952.json') if (A/'分工对齐_0952.json').exists() else None
if ownership:
 import re
 ownids=(set(read(A/'当前执行分工_1110.json')['own_ids']) if (A/'当前执行分工_1110.json').exists() else set(ownership['own_front157_plus_retained37_excluding_approved_ids']));doc=(A/'分工_SS_20261120.md').read_text(encoding='utf-8-sig');otherids=set(re.findall(r'\b292\d{5}\b',doc.split('## 主城窗当前精确111条（原序）')[1].split('## LZ保留精确37条')[0]));assert len(otherids)==111 and set(note['accepted_ids'])<=ownids and not set(note['accepted_ids'])&otherids
if ownership and (A/'最终口径_0921.json').exists():
 from ss_scope_guard_01a1f316_20261120 import current_scope
 latest_scope=current_scope();ownids=latest_scope['active'];assert set(note['accepted_ids'])<=ownids and not set(note['accepted_ids'])&latest_scope['completed'],('Approved SS ID closed or foreign owner',note['accepted_ids'])
elif ownership and (A/'bulk004_0906_禁发与交回.json').exists():
 ownids-=set(read(A/'bulk004_0906_禁发与交回.json')['ids']);assert set(note['accepted_ids'])<=ownids,('bulk004 encoding/review delegated to01a1f32a',note['accepted_ids'])
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');proofs=[]
for job,inp in [(nativejob,source),(encodejob,encsource)]:
 s=json.loads(subprocess.check_output([awm,'status',job,'--json'],encoding='utf-8'));v=json.loads(subprocess.check_output([awm,'verify',job,'--dir',str(inp),'--no-git','--json'],encoding='utf-8'));assert s['state']=='passed' and v['matches'];proofs.append({'status':s,'verify':v})
receipt_path=N/'receipt.json' if (N/'receipt.json').exists() else O/'device_receipt.json';receipt=read(receipt_path);assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed'];identity=read(source/'input.json');graph=Path(identity['original_PPtr_closure']);assert sha(graph)==identity['original_PPtr_closure_sha256'];at=datetime.now().astimezone().isoformat();records=[];archive_modes={}
assert any(i['job']==nativejob and i['dir']=='native' for i in proofs[-1]['status']['inputs'])
assert read(encsource/'source_job.json')['job']==nativejob and "archive.write(f,'frames/'+f.name)" in (encsource/'encode.py').read_text(encoding='utf-8-sig')
for old in selected:
 rec=json.loads(json.dumps(old));sid=rec['id'];request=read(source/'requests'/(sid+'-cycle.json'));assert request['cameraEuler']=={'x':45,'y':45,'z':0} and rec['max_foreground_edge_pixels']==0 and rec['max_exact_magenta_pixels']==0 and rec['max_motion_pixels']>0 and rec['native_engine_time_max_error_s']<.015
 assert rec['capture_request_sha256']==sha(source/'requests'/(sid+'-cycle.json'))
 for key in ['cover','detail','mp4','original_frames']:
  info=rec[key];f=O/info['path'];assert f.is_file() and sha(f)==info['sha256'];info['path']=str(f)
 assert rec['cover']['bytes']<=3*2**20 and rec['cover']['duration_ms']<=6000
 with Image.open(rec['cover']['path']) as im:assert sum(f.info.get('duration',0) for f in ImageSequence.Iterator(im))==rec['cover']['duration_ms'] and im.n_frames>1
 with zipfile.ZipFile(rec['original_frames']['path']) as z:
  frames=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'));assert len(frames)==rec['frames']
  native_samples=[N/sid/'cycle'/name for name in [frames[0],frames[len(frames)//2],frames[-1]]]
  if all(p.is_file() for p in native_samples):
   for name in [frames[0],frames[len(frames)//2],frames[-1]]:assert hashlib.sha256(z.read(name)).hexdigest()==sha(N/sid/'cycle'/name)
   archive_modes[sid]='ZIP samples compared to separately fetched original native PNGs'
  else:archive_modes[sid]='Original PNG ZIP from passed immutable AWM native-job input and verified encoder zip.write of source files; no duplicate loose native-frame download and no circular independent-comparison claim'
 rec.update(qualified=True,self_visual_review='passed',self_review_at=note['reviewed_at'],self_review_note=note['note'],leader_verdict='pending',ready_for_gallery=False,warnings=note.get('warnings',{}).get(sid,[]),source_native_job=nativejob,source_encode_job=encodejob,source_native_input=str(source),source_original_object_closure=str(graph),host_provenance=identity,default_appearance=False,acquisition_note='原配置Type='+rec['configuration_evidence']['Type']+'；是否在售未证')
 rec['combined_media_sha256']=hashlib.sha256(''.join(rec[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest();records.append(rec)
D.mkdir();(D/'逐款JSON').mkdir()
for rec in records:(D/'逐款JSON'/(rec['id']+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf-8')
for name,dest in [('native_contact.png','原区间接触表.png'),('cover_decoded_contact.png','封面实际解码接触表.png')]:shutil.copyfile(O/name,D/dest)
review={'at':at,'visual_review':note,'job_proofs':proofs,'device_receipt':{'path':str(receipt_path),'sha256':sha(receipt_path)},'source_worker_manifest_sha256':sha(O/'manifest.json'),'source_snapshot_not_replaced':True,'original_PNG_archive_evidence':archive_modes};(D/'自验.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
manifest={'at':at,'game':'SS','ids':[r['id'] for r in records],'records':records,'configuration_count':len(records),'appearance_count':len(records),'qualified_count':len(records),'leader_accepted_count':0,'leader_pending_count':len(records),'ready_for_gallery':False,'new_A_B_C':[len(records),0,0],'contact_sheet':str(D/'封面实际解码接触表.png'),'contact_sheet_sha256':sha(D/'封面实际解码接触表.png'),'native_contact_sheet':str(D/'原区间接触表.png'),'native_contact_sheet_sha256':sha(D/'原区间接触表.png'),'self_review':str(D/'自验.json'),'source_native_job':nativejob,'source_encode_job':encodejob,'blocked_candidates':m['blocked'],'shared_gallery_modified':False}
(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');(D/'README.md').write_text('# SS批量报审：自验通过，待leader\n\n精确ID：'+','.join(manifest['ids'])+'。封面原速≤6秒/≤3MiB，全长GIF/MP4/原PNG在manifest所列E盘详情。原Sprite平面45/45正交预览，原Shader/PS/Animator，非已证原客户端全环境；小主体保逐款标签。原区间与GIF实际解码接触表已放在此交付目录。\n\n冻结manifest不追加/改ready，leader按精确ID+组合媒体SHA批准另出回执。宿主APK及对应源码快照、原资源SHA已绑定；宿主版本与取景方式取逐款host_provenance及preview_camera_fit_mode，不以方法批准代替本批视觉批准。工具已卸载归还，不改网页。\n',encoding='utf-8')
root=read(A/'manifest.json');existing={r['id']:r for r in root['records']};assert not set(existing).intersection(manifest['ids']);existing.update({r['id']:r for r in records});root.update(at=at,records=list(existing.values()),qualified_count=len(existing),produced_sample_count=len(existing),leader_pending_count=sum(r.get('leader_verdict')=='pending' for r in existing.values()),ready_for_gallery=False,status='SS10_approved_bulk303_in_progress');root.setdefault('bulk_review_batches',[]).append({'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'ids':manifest['ids']});(A/'manifest.json').write_text(json.dumps(root,ensure_ascii=False,indent=2),encoding='utf-8')
progress=read(A/'批量303_范围与进度.json');done=progress.setdefault('self_verified_ids',[]);assert not set(done).intersection(manifest['ids']);done.extend(manifest['ids']);progress.update(at=at,self_verified_count=len(done),not_self_verified_count=303-len(done));(A/'批量303_范围与进度.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
sf=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(sf);state.update(checkpoint_at=at,phase='SS批量303新增自验'+str(len(records))+'，批量累计'+str(len(done))+'，首10已批另记',LW_delivery=str(A),SS_bulk_latest_manifest=str(D/'manifest.json'),SS_bulk_self_verified_ids=done)
for rec in records:
 key='state_of_survival-skin-'+rec['id'];events=state.setdefault('qualified_events',[]);assert not any(e.get('key')==key for e in events);events.append({'at':at,'category':'A','key':key,'source_manifest':str(D/'manifest.json'),'source_manifest_sha256':sha(D/'manifest.json'),'combined_media_sha256':rec['combined_media_sha256'],'scope':'SS bulk self-verified native resource preview, leader pending'})
if ownership:
 own_done=[sid for sid in existing if sid in ownids];state.update(phase='SS本窗'+str(len(ownids))+'范围新增'+str(len(records))+'，本窗累计自验'+str(len(own_done))+'；他窗25条已撤新增并交接',SS_own_assigned_self_verified_ids=own_done);root['own_assigned_self_verified_count']=len(own_done);(A/'manifest.json').write_text(json.dumps(root,ensure_ascii=False,indent=2),encoding='utf-8');(A/'本窗当前_范围与进度.json').write_text(json.dumps({'at':at,'authority':ownership['shared_doc'],'ids':sorted(ownids),'count':len(ownids),'self_verified_ids':own_done,'self_verified_count':len(own_done),'remaining_count':len(ownids)-len(own_done),'historical_303_not_own_scope':str(A/'批量303_范围与进度.json')},ensure_ascii=False,indent=2),encoding='utf-8')
sf.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'ids':manifest['ids'],'contacts':manifest['contact_sheet'],'max_cover_MiB':round(max(r['cover']['bytes'] for r in records)/2**20,3)},ensure_ascii=False))
