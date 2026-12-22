"""Freeze only visually reviewed Nova media; approvals are separate immutable receipts."""
import argparse,hashlib,json,subprocess,zipfile
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageSequence
R=Path(__file__).resolve().parent.parent;P=R/'美术资产/交付暂存/A主城_20261119';A=P/'LW_Nova重试_01a1f316';E=Path('E:/CompetitorRender/LWNova_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--name',required=True);ap.add_argument('--groups',nargs='+',required=True);a=ap.parse_args();assert '/' not in a.name and '\\' not in a.name
registry=read(A/'编码作业.json');notes=read(A/'逐组自验.json');D=A/a.name;assert not D.exists()
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');proofs=[];records=[];at=datetime.now().astimezone().isoformat()
for group in a.groups:
 task=registry[group];note=notes[group];encjob=task['encode_job'];nativejob=task['native_job'];out=E/'导出作业'/encjob/'out';native=E/'原生作业'/nativejob/'out';source=E/'原生输入'/task['source_input'];encode=E/'导出输入'/task['encode_input']
 candidate=read(out/'manifest.json');assert candidate['candidate_count']>0
 assert note['source_contact_sha256']==sha(out/'native_contact.png') and note['decoded_contact_sha256']==sha(out/'cover_decoded_contact.png') and note['visually_accepted_ids']==[r['id'] for r in candidate['records']]
 assert note['verdict']=='self_visual_pass' and note['reviewed_at']<=at
 for job,inp in [(nativejob,source),(encjob,encode)]:
  status=json.loads(subprocess.check_output([awm,'status',job,'--json'],encoding='utf-8'));verify=json.loads(subprocess.check_output([awm,'verify',job,'--dir',str(inp),'--no-git','--json'],encoding='utf-8'));assert status['state']=='passed' and verify['matches'];proofs.append({'job':job,'status':status,'verify':verify})
 receipt=read(native/'receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed']
 for original in candidate['records']:
  rec=json.loads(json.dumps(original));sid=rec['id'];assert sid in note['visually_accepted_ids']
  for key in ['cover','details','original_render_frames_mp4','original_frames']:
   info=rec[key];media=out/info['path'];assert media.is_file() and sha(media)==info['sha256'];info['path']=str(media)
  assert rec['cover']['bytes']<=3*2**20 and rec['cover']['duration_ms']<=6000 and rec['max_foreground_edge_pixels']==0 and rec['max_exact_magenta_pixels']==0 and rec['motion_changed_pixels']>0
  with Image.open(rec['cover']['path']) as im:assert sum(f.info.get('duration',0) for f in ImageSequence.Iterator(im))==rec['cover']['duration_ms'] and im.n_frames>1
  with zipfile.ZipFile(rec['original_frames']['path']) as z:
   frame_names=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'));assert len(frame_names)==rec['native_frames']
   for name in [frame_names[0],frame_names[len(frame_names)//2],frame_names[-1]]:assert hashlib.sha256(z.read(name)).hexdigest()==sha(native/sid/'cycle'/name)
  rec.update(qualified=True,self_visual_review='passed',self_review_at=note['reviewed_at'],self_review_note=note['note'],source_native_input=str(source),source_encode_job=encjob,source_native_job=nativejob,host_provenance=read(source/'input.json'),source_capture_request_sha256=sha(source/'requests'/(sid+'-cycle.json')),leader_verdict='pending',ready_for_gallery=False,display_note='原资源中性宿主预览·原Nova UV/apply；非原客户端全环境等价',warnings=note.get('warnings',{}).get(sid,[]))
  if sid=='16088':rec['display_note']='原资源中性宿主预览·原空根Director保留/原自动子Timeline；非原客户端全环境等价'
  if sid=='16151':rec['source_counter_caveat']='原Counter同节点无Renderer，原Count可为0；保原组件/原判断，不伪造扭曲材质。原UV/apply仍逐保存帧执行。'
  rec['combined_media_sha256']=hashlib.sha256(''.join(rec[k]['sha256'] for k in ['cover','details','original_render_frames_mp4','original_frames']).encode()).hexdigest();records.append(rec)
assert len({r['id'] for r in records})==len(records)
D.mkdir();(D/'逐款JSON').mkdir()
for rec in records:(D/'逐款JSON'/(rec['id']+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf-8')
review={'at':at,'groups':{g:notes[g] for g in a.groups},'job_proofs':proofs,'no_source_pixel_recolor':True,'game_APK_installed':False,'website_modified':False,'new_media_requires_fresh_approval':True}
(D/'自验_实际解码.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
manifest={'at':at,'game':'Last War','configuration_count':len(records),'appearance_count':len(records),'qualified_count':len(records),'leader_accepted_count':0,'leader_pending_count':len(records),'ready_for_gallery':False,'new_A_B_C':[len(records),0,0],'ids':[r['id'] for r in records],'records':records,'self_review':str(D/'自验_实际解码.json'),'source_job_proofs':proofs,'all_media_on_E':True,'shared_gallery_modified':False}
(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(D/'README.md').write_text('# 重试：自验通过，待leader\n\n精确ID：'+','.join(manifest['ids'])+'。Nova根使用原UV/apply、原Timeline/PS及匹配V23冻结APK/源码；16088独立双Director分支用匹配V25冻结宿主，不冒称Nova效果。完整区间GIF/MP4/PNG ZIP及高光封面都在manifest绝对路径。封面原速≤6s/≤3MiB；中性宿主预览，非原游戏全环境等价。自验记录绑定实际原区间采样与新GIF四时点接触表SHA。工具卸载与归还回执在对应原生作业。\n\n冻结manifest不再追加/改ready；leader批准另记回执，仅绑定此次ID+组合媒体SHA。未修改旧已批产物或网页。\n',encoding='utf-8')
rootfile=A/'manifest.json';root=read(rootfile) if rootfile.exists() else {'records':[],'review_batches':[],'leader_accepted_count':0};existing={r['id']:r for r in root['records']};assert not set(existing).intersection(manifest['ids']),'Do not overwrite prior self-reviewed media'
existing.update({r['id']:r for r in records});root.update(at=at,game='Last War',records=list(existing.values()),configuration_count=len(existing),qualified_count=len(existing),ready_for_gallery=False);root['review_batches'].append({'path':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'ids':manifest['ids']});rootfile.write_text(json.dumps(root,ensure_ascii=False,indent=2),encoding='utf-8')
sf=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';s=read(sf);s.update(checkpoint_at=at,phase='Nova重试新增自验'+str(len(records))+'，累计'+str(len(existing))+'；leader待验',LW_delivery=str(A),Nova_review_manifest=str(D/'manifest.json'),Nova_review_manifest_sha256=sha(D/'manifest.json'))
for rec in records:
 key='last_war-skin-'+rec['id'];events=s.setdefault('qualified_events',[])
 if not any(e.get('key')==key for e in events):events.append({'at':at,'category':'A','key':key,'source_manifest':str(D/'manifest.json'),'source_manifest_sha256':sha(D/'manifest.json'),'combined_media_sha256':rec['combined_media_sha256'],'scope':'Nova retry self-verified native preview, leader pending; no approval double count'})
sf.write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'ids':manifest['ids'],'self_qualified':len(records),'max_cover_MiB':round(max(r['cover']['bytes'] for r in records)/2**20,3)},ensure_ascii=False))
