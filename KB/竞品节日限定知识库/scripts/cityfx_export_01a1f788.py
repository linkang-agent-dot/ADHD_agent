"""Export original-speed D-FX media from complete native frames, preserving all foreground in a fixed crop."""
import argparse,hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from lw_half_gif_codec_01a1f316_20261119 import encode_timeline_gif
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--input-id',required=True);ap.add_argument('--job',required=True);ap.add_argument('--cover-start',type=float,default=0);args=ap.parse_args()
result=next((Path(j['result']) for j in read(A/'native_jobs.json')['jobs'].values() if j['job']==args.job and j.get('result')),E/'native_results'/args.job)
native=result/'out'/args.id/'cycle';audit=read(A/(args.id+'_'+args.job+'_原帧审计.json'));done=read(native/'done.json');probe=read(native/'probe.json');request=read(E/'native_inputs'/args.input_id/'requests'/(args.id+'-cycle.json'))
assert audit['max_edge_pixels']==0 and done['capture_complete'] and probe['sourceCountsMatch'] and not probe['loadErrors']
assert probe['hostRenderers']>0 and probe['hostMissingScripts']==0 and probe['nativeVisibleLights']>=1
frames=sorted((native/'frames').glob('frame_*.png'));timing=[json.loads(s) for s in (native/'frames.jsonl').read_text().splitlines() if s];assert len(frames)==len(timing)==done['frames']
out=Path('D:/CompetitorRender/DCityFX_01a1f788_20261120/deliveries')/(args.id+'_'+args.input_id);assert not out.exists();out.mkdir(parents=True)
boxes=[r['bbox'] for r in audit['rows'] if r['bbox']];im=Image.open(frames[0]);w,h=im.size
box=[max(0,min(b[0] for b in boxes)-8),max(0,min(b[1] for b in boxes)-8),min(w,max(b[2] for b in boxes)+8),min(h,max(b[3] for b in boxes)+8)]
assert all(box[0]<=b[0] and box[1]<=b[1] and box[2]>=b[2] and box[3]>=b[3] for b in boxes)
cropped=[Image.open(p).convert('RGB').crop(box) for p in frames]
start=round(args.cover_start*done['fps']);end=min(len(frames),start+6*done['fps']);assert start<end
durations=[r['duration_seconds'] for r in timing]
cover=encode_timeline_gif(out/'cover.gif',cropped[start:end],durations[start:end],done['fps'],3*2**20)
best=max(range(len(audit['rows'])),key=lambda i:audit['rows'][i]['foreground_pixels']);cropped[best].save(out/'cover.png')
ffmpeg=shutil.which('ffmpeg');ffprobe=shutil.which('ffprobe');assert ffmpeg and ffprobe
crop=f'crop={box[2]-box[0]}:{box[3]-box[1]}:{box[0]}:{box[1]},pad=ceil(iw/2)*2:ceil(ih/2)*2:0:0:color=0x55616f'
cmd=[ffmpeg,'-v','error','-framerate',str(done['fps']),'-i',str(native/'frames/frame_%06d.png'),'-vf',crop,'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'detail.mp4')]
r=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stderr
media=json.loads(subprocess.run([ffprobe,'-v','error','-show_streams','-show_format','-of','json',str(out/'detail.mp4')],capture_output=True,encoding='utf-8',errors='replace',check=True).stdout)
with zipfile.ZipFile(out/'original_frames.zip','w',zipfile.ZIP_STORED) as z:
    for f in [*frames,native/'frames.jsonl',native/'probe.json',native/'done.json']:z.write(f,arcname=str(f.relative_to(native)))
sheet=Image.new('RGB',(768,840),(239,242,244));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
with Image.open(out/'cover.gif') as gif:
    allframes=[f.convert('RGB').copy() for f in ImageSequence.Iterator(gif)]
for n,i in enumerate([0,len(allframes)//4,len(allframes)//2,len(allframes)-1]):
    x=n%2*384;y=n//2*420;f=allframes[i];f.thumbnail((384,384));sheet.paste(f,(x+(384-f.width)//2,y));draw.text((x+10,y+389),f'{args.id} · GIF实际解码 {i+1}/{len(allframes)}',font=font,fill=(20,35,45))
sheetpath=A/(args.id+'_'+args.input_id+'_GIF实际解码.png');sheet.save(sheetpath)
proof=dict(id=args.id,input_id=args.input_id,job=args.job,game='Last War',kind='主城特效',name=next(r['name'] for r in read(A/'scope.json')['records'] if r.get('skin_id')==args.id),cover=cover,files={k:dict(path=str(out/k),sha256=sha(out/k),bytes=(out/k).stat().st_size) for k in ['cover.gif','cover.png','detail.mp4','original_frames.zip']},duration_seconds=done['source_duration_seconds'],source_frames=done['frames'],source_fps=done['fps'],fixed_full_interval_crop=box,all_native_foreground_preserved=True,native_edge_pixels=audit['max_edge_pixels'],original_speed=True,cover_excerpt=start>0 or end<len(frames),detail_MP4_duration=float(media['format']['duration']),native_probe=str(native/'probe.json'),native_audit=str(A/(args.id+'_'+args.job+'_原帧审计.json')),source_request=str(E/'native_inputs'/args.input_id/'requests'/(args.id+'-cycle.json')),gif_decode_contact=str(sheetpath),original_native_pixels_modified=False,visual_reviewed=False,qualified=False,ready_for_gallery=False,display_scope='中性原资源组合预览：原特效＋原客户端默认回退世界城体；非原客户端装备/购买实拍。')
(A/(args.id+'_'+args.input_id+'_交付候选.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:proof[k] for k in ['id','cover','fixed_full_interval_crop','gif_decode_contact']},ensure_ascii=False))
