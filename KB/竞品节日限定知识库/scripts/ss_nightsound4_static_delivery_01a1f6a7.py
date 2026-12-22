"""Local native-static delivery. Never synthesizes animation from still frames."""
import hashlib,json,shutil,subprocess,sys,zipfile
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path('D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121');JOB='20261120-173928-545b57'
P=D/'原生作业'/JOB/'out';O=D/'交付暂存/Night2_日间默认静图';O.mkdir(parents=True,exist_ok=True)
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
receipt=rd(P/'receipt.json');assert receipt['uninstall']=='Success' and receipt['viewer_present_after'] is False and not receipt['game_client_installed']
assert all(shutil.disk_usage(x+':/').free>=5*2**30 for x in ['C','D','E']), 'Disk below5GiB: stop new encoding'
handoff=rd(D/'正式交接原文.json');sources={r['id']:r for r in handoff['records']};records=[]
for sid in ['29200832','29200690']:
 q=P/sid/'cycle';probe=rd(q/'probe.json');frames=sorted((q/'frames').glob('frame_*.png'));timeline=[json.loads(x) for x in (q/'frames.jsonl').read_text().splitlines()]
 assert len(frames)==len(timeline)==72 and probe['frames']==72 and probe['phase']=='done' and not probe['error'] and not probe['loadErrors']
 assert probe['particles']==probe['animators']==probe['missingScripts']==0 and probe['sprites']==2
 assert len(probe['originalNightTypeStates'])==1 and 'active=False' in probe['originalNightTypeStates'][0]
 assert all(probe[k]==0 for k in ['nightEnable','nightDisable','nightRefresh','nightUnload','nightAssetRequests','nightCorrectTypeCalls'])
 images=[np.asarray(Image.open(f).convert('RGB')) for f in frames];assert len({hashlib.sha256(a.tobytes()).hexdigest() for a in images})==1,'Native motion exists; static-only exporter refuses it'
 a=images[0];bg=a[0,0];mask=np.max(np.abs(a.astype(np.int16)-bg.astype(np.int16)),axis=2)>12
 ys,xs=np.where(mask);assert len(xs)>1000;edge=int(mask[0,:].sum()+mask[-1,:].sum()+mask[:,0].sum()+mask[:,-1].sum());assert edge==0
 magenta=int(((a[:,:,0]>240)&(a[:,:,1]<20)&(a[:,:,2]>240)).sum());assert magenta==0
 bbox=[max(0,int(xs.min())-24),max(0,int(ys.min())-24),min(a.shape[1],int(xs.max())+25),min(a.shape[0],int(ys.max())+25)]
 target=O/sid;target.mkdir(exist_ok=True);Image.fromarray(a).crop(bbox).save(target/'cover.png');shutil.copy2(frames[0],target/'native_full.png')
 mp4=target/'native_observation_6s.mp4';log=target/'local_encode.log'
 cmd=[shutil.which('ffmpeg'),'-y','-hide_banner','-loglevel','error','-framerate','12','-i',str(q/'frames/frame_%06d.png'),'-frames:v','72','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(mp4)]
 run=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace');log.write_text(run.stdout+run.stderr,encoding='utf-8');assert run.returncode==0,log
 fprobe=subprocess.run([shutil.which('ffprobe'),'-v','error','-count_frames','-show_entries','stream=width,height,nb_read_frames:format=duration','-of','json',str(mp4)],capture_output=True,encoding='utf-8',errors='replace',check=True);encoded=json.loads(fprobe.stdout);assert int(encoded['streams'][0]['nb_read_frames'])==72 and abs(float(encoded['format']['duration'])-6)<.01
 archive=target/'native_frames.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for f in frames:z.write(f,'frames/'+f.name)
  for name in ['frames.jsonl','probe.json','done.json']:z.write(q/name,name)
 for name in ['probe.json','frames.jsonl']:shutil.copy2(q/name,target/name)
 record=dict(id=sid,resource_key=sources[sid]['resource_key'],has_dynamic=True,media_format='PNG',default_observation_static=True,label='日间默认形态·夜间灯效未还原；本次原生观察静止',source_sha256=sources[sid]['original_source_sha256'],job=JOB,native_frame_count=72,native_duration_seconds=6,unique_native_RGB_frames=1,foreground_pixels=int(mask.sum()),foreground_edge_pixels=edge,exact_error_magenta_pixels=magenta,cover_crop_native_xyxy=bbox,color_material_animation_edits=False,night_world_branch_restored=False,source= sources[sid]['original_source'],native_probe_sha256=sha(q/'probe.json'),native_receipt_sha256=sha(P/'receipt.json'),ready_for_gallery=False,leader_approval='pending',self_visual_review='pending',files={name:dict(path=str(target/name),sha256=sha(target/name),bytes=(target/name).stat().st_size) for name in ['cover.png','native_full.png','native_observation_6s.mp4','native_frames.zip']})
 write(target/'manifest.json',record);records.append(record)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
sheet=Image.new('RGB',(1000,690),'#f0f2f5');dr=ImageDraw.Draw(sheet)
dr.text((24,14),'SS Night2 · 原生静图 · 待 leader 审核',font=font,fill='black')
for i,r in enumerate(records):
 x=i*500;im=Image.open(O/r['id']/'cover.png').convert('RGB');im.thumbnail((448,488));sheet.paste(im,(x+(500-im.width)//2,78+(488-im.height)//2));dr.text((x+24,575),r['id']+' / PNG',font=font,fill='black');dr.text((x+24,613),'日间默认形态·夜间灯效未还原',font=small,fill='black');dr.text((x+24,645),'72 原帧观察静止 / 无材质或颜色补改',font=small,fill='black')
sheet.save(O/'contact_sheet.png')
manifest=dict(at=datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(),ids=[r['id'] for r in records],native_job=JOB,qualified_count=0,visual_review_pending=True,ready_for_gallery=False,scope='Native prefab default observation only. Source Night UV mechanism remains dynamic; default active day form observed static. PNG cover, no fabricated GIF; MP4 preserves observed interval.',records=records,contact_sheet=dict(path=str(O/'contact_sheet.png'),sha256=sha(O/'contact_sheet.png')))
write(O/'manifest.json',manifest)
jobs=rd(D/'jobs.json');jobs['jobs']['Night2'].update(released=True,native_captured=True,terminal_state='passed',receipt=str(P/'receipt.json'),receipt_sha256=sha(P/'receipt.json'));write(D/'jobs.json',jobs)
print(json.dumps(dict(output=str(O),ids=manifest['ids'],frames_each=72,static_native_RGB=True,visual_review_pending=True),ensure_ascii=False))
