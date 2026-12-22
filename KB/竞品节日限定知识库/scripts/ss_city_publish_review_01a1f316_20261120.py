"""Freeze SS10 self-reviewed original media for leader review; gallery readiness stays false."""
import json,hashlib,sys,subprocess,zipfile,shutil
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageSequence
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');encjob='20261119-233935-686bcf';nativejob='20261119-233614-db5fa8';OUT=E/'导出作业'/encjob/'out';N=E/'原生作业'/nativejob/'out';source=E/'原生输入/ss_native10_v4_4545_0735';encsource=E/'导出输入/ss_encode_v4_4545_0741r2';D=A/'报审_样本10_0745'
assert not D.exists();D.mkdir();(D/'逐款JSON').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');proofs=[]
for job,inputdir in ((nativejob,source),(encjob,encsource)):
 status=json.loads(subprocess.check_output([awm,'status',job,'--json'],encoding='utf-8'));verify=json.loads(subprocess.check_output([awm,'verify',job,'--dir',str(inputdir),'--no-git','--json'],encoding='utf-8'));assert status['state']=='passed' and verify['matches'];proofs.append({'job':job,'status':status,'verify':verify})
receipt=read(N/'receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed'];assert all(r['captured'] for r in receipt['runs']) and len(receipt['runs'])==10
candidate=read(OUT/'manifest.json');assert candidate['candidate_count']==10 and not candidate['blocked'];records=[];at=datetime.now().astimezone().isoformat()
for original in candidate['records']:
 r=json.loads(json.dumps(original));sid=r['id'];cfg=read(source/'requests'/(sid+'-cycle.json'));probe=read(N/sid/'cycle/probe.json');assert cfg['cameraEuler']=={'x':45,'y':45,'z':0} and probe['cameraEuler']=={'x':45.0,'y':45.0,'z':0.0}
 assert r['capture_request_sha256']==sha(source/'requests'/(sid+'-cycle.json')) and r['max_foreground_edge_pixels']==0 and r['max_exact_magenta_pixels']==0 and r['max_motion_pixels']>0 and r['native_engine_time_max_error_s']<.015
 for key in ('cover','detail','mp4','original_frames'):
  info=r[key];p=OUT/info['path'];assert p.is_file() and sha(p)==info['sha256'];info['path']=str(p)
 assert r['cover']['bytes']<=3*2**20 and r['cover']['duration_ms']<=6000
 with Image.open(r['cover']['path']) as im:
  duration=sum(f.info.get('duration',0) for f in ImageSequence.Iterator(im));assert duration==r['cover']['duration_ms'] and im.n_frames>=2
 archive=Path(r['original_frames']['path'])
 with zipfile.ZipFile(archive) as z:
  frame_names=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'));assert len(frame_names)==r['frames']
  for name in (frame_names[0],frame_names[len(frame_names)//2],frame_names[-1]):assert hashlib.sha256(z.read(name)).hexdigest()==sha(N/sid/'cycle'/name)
 warnings=['主体偏小·待重取景'] if sid=='29201204' else []
 r.update(qualified=True,self_visual_review='passed',self_review_at=at,self_review_scope='Original full-interval start/quarter/mid/three-quarter/end contact and actual cover GIF decoded at four timestamps; original plane-aligned view, complete subject, clean background; full-frame edges, native clocks and original bindings audited.',warnings=warnings,retake_pending=bool(warnings),leader_verdict='pending',ready_for_gallery=False,source_native_job=nativejob,source_encode_job=encjob,source_native_input=str(source),source_original_object_closure=str(E/'官方DLC_0554/十根原对象引用闭包.json'),acquisition_note='原配置Type='+r['configuration_evidence']['Type']+'；非默认Image/非0 ID；是否在售未核',default_appearance=False)
 (D/'逐款JSON'/(sid+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');records.append(r)
review={'at':at,'reviewer':'Codex01a1f316','ids':[r['id'] for r in records],'original_native_contact':{'path':str(OUT/'native_contact.png'),'sha256':sha(OUT/'native_contact.png')},'actual_GIF_four_timestamp_contact':{'path':str(OUT/'cover_decoded_contact.png'),'sha256':sha(OUT/'cover_decoded_contact.png')},'verdict':'SELF_VISUAL_PASS_LEADER_PENDING','warning_ids':{'29201204':'主体偏小·待重取景；主体完整，不宣称全周期尺度修好'},'no_source_pixels_repainted':True,'source_sprite_plane_camera_evidence':str(E/'官方DLC_0554/十根原生渲染输入预检.json'),'original_client_world_camera_asserted':False,'job_proofs':proofs,'device_receipt':{'path':str(N/'receipt.json'),'sha256':sha(N/'receipt.json')},'original_worker_candidate_manifest_sha256':sha(OUT/'manifest.json')}
(D/'自验_实际解码.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
manifest={'at':at,'scope':'SS first10 exact original world roots, native original resources; source Sprite-plane-aligned preview, not original game-client full environment','game':'SS','version':'1.27.200 /5155 /config1793005693','configuration_count':10,'appearance_count':10,'qualified_count':10,'leader_accepted_count':0,'leader_pending_count':10,'ready_for_gallery':False,'records':records,'new_A_B_C':[10,0,0],'ids':[r['id'] for r in records],'self_review':str(D/'自验_实际解码.json'),'source_native_job':nativejob,'source_encode_job':encjob,'game_client_installed':False,'own_tool_uninstalled':True,'device_return_receipt':str(N/'receipt.json'),'all_media_on_E':True,'shared_gallery_modified':False}
(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(D/'README.md').write_text('# SS首10：自验通过，待leader\n\n10配置/10独立原世界根，GIF自验通过；未获leader放行，ready=false。精确ID：'+','.join(manifest['ids'])+'。\n\n原Sprite平面45/45正交预览，原Shader/材质/PS/Animator原速原生播放，非原客户端全环境等价；封面均原速6秒，标节选，全原生记录GIF/MP4/PNG ZIP留详情。29201204主体偏小，保“主体偏小·待重取景”，不宣称全周期尺度修好。原配置个人解锁；是否在售未核。\n\n[实际GIF四时点](<'+str(OUT/'cover_decoded_contact.png').replace('\\','/')+'>) · [原区间接触表](<'+str(OUT/'native_contact.png').replace('\\','/')+'>)\n\n来源、四类媒体绝对路径与SHA见manifest.json；自验_实际解码.json绑定原生/编码作业与原帧ZIP。所有大媒体在E，未写网页。冻结报审manifest不再追加或改ready；正式批准另建回执/manifest。\n',encoding='utf-8')
root=read(A/'manifest.json');root.update(at=at,status='SS10_self_verified_leader_pending',configuration_count=10,appearance_count=10,qualified_count=10,produced_sample_count=10,records=records,blocked=[],leader_accepted_count=0,leader_pending_count=10,ready_for_gallery=False,new_A_B_C=[10,0,0],latest_review_manifest=str(D/'manifest.json'),latest_review_manifest_sha256=sha(D/'manifest.json'),source_native_job=nativejob,source_encode_job=encjob,render_blocker=None,own_tool_uninstalled=True,device_return_receipt=str(N/'receipt.json'));(A/'manifest.json').write_text(json.dumps(root,ensure_ascii=False,indent=2),encoding='utf-8')
for r in records:
 p=A/'DLC逐款JSON'/(r['id']+'.json');d=read(p);d.update(status='self_visual_verified_leader_pending',rendered=True,qualified=True,ready_for_gallery=False,render_blocker=None,media_record=str(D/'逐款JSON'/(r['id']+'.json')),warnings=r['warnings']);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
statepath=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statepath);state.update(checkpoint_at=at,phase='SS首10 GIF自验通过待leader；工具卸载归还，转LW Nova21原链重试',owned_active_AWM_jobs=[],SS_self_verified_ids=manifest['ids'],SS_review_manifest=str(D/'manifest.json'),SS_review_manifest_sha256=sha(D/'manifest.json'),next_steps=['SS首10已报审，保持冻结版本/待leader','LW Nova20+16088双Director按原链重试，先源审计再借空闲机','只夜班写网页；不把自验/作业passed计为leader通过'])
state.setdefault('current_files',{})['SS_review_manifest']=str(D/'manifest.json');statepath.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'ids':manifest['ids'],'qualified':10,'leader_pending':10,'ready_for_gallery':False,'max_cover_MiB':round(max(r['cover']['bytes'] for r in records)/2**20,3)},ensure_ascii=False))
