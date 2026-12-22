"""Local technical/ASR review and original-size frame extraction. No source edits.
Usage: python review_romance.py VIDEO OUTDIR [--asr]
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')

def run(args):
 p=subprocess.run([str(x) for x in args], capture_output=True)
 if p.returncode: raise RuntimeError(p.stderr.decode('utf-8','replace'))
 return p.stdout

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('src');ap.add_argument('out');ap.add_argument('--asr',action='store_true');a=ap.parse_args()
 src=Path(a.src);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',src]))
 v=next(x for x in probe['streams'] if x['codec_type']=='video'); fps=eval(v['r_frame_rate'],{'__builtins__':{}})
 n=int(v.get('nb_frames',round(float(v['duration'])*fps))); duration=n/fps
 run(['ffmpeg','-v','error','-i',src,'-f','null','-'])
 with src.open('rb') as fh:sha=hashlib.file_digest(fh,'sha256').hexdigest()
 raw=run(['ffmpeg','-v','error','-i',src,'-vf','scale=180:320,format=gray','-f','rawvideo','-'])
 f=np.frombuffer(raw,np.uint8).reshape(-1,320,180).astype(np.float32)
 mad=np.abs(np.diff(f,axis=0)).mean((1,2));luma=f.mean((1,2));dl=np.abs(np.diff(luma))
 win=round(1.5*fps);start=max(0,len(f)-round(4*fps));best=min(range(start,len(mad)-win+1), key=lambda i:mad[i:i+win].mean())
 report={'src':str(src),'sha256':sha,'probe':probe,'decode_exit':0,
         'jump_rule':'MAD>median*3 and MAD>6; movement can trigger; not a visual verdict',
         'jumps':[{'t':round((i+1)/fps,3),'mad':round(float(d),3)} for i,d in enumerate(mad) if d>np.median(mad)*3 and d>6],
         'luma_jumps_gt8':[{'t':round((i+1)/fps,3),'delta':round(float(d),3)} for i,d in enumerate(dl) if d>8],
         'luma_min_max':[float(luma.min()),float(luma.max())],
         'wait':{'t0':best/fps,'t1':(best+win)/fps,'mean_mad':float(mad[best:best+win].mean())},'video_duration':duration}
 font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',24)
 frame_dir=out/'full';frame_dir.mkdir(exist_ok=True)
 # Full-size half-second JPEGs, plus exact decoded first and last PNG anchors.
 run(['ffmpeg','-v','error','-y','-i',src,'-vf','fps=2','-q:v','2',frame_dir/'%03d.jpg'])
 run(['ffmpeg','-v','error','-y','-i',src,'-frames:v','1',out/'first.png'])
 run(['ffmpeg','-v','error','-y','-i',src,'-vf',f'select=eq(n\\,{n-1})','-frames:v','1','-vsync','0',out/'last.png'])
 images=sorted(frame_dir.glob('*.jpg'))
 for off in range(0,len(images),6):
  sheet=Image.new('RGB',(v['width']*3,(v['height']+35)*2),(15,15,15));d=ImageDraw.Draw(sheet)
  for j,path in enumerate(images[off:off+6]):
   x=(j%3)*v['width'];y=(j//3)*(v['height']+35)
   with Image.open(path) as im:sheet.paste(im,(x,y+35))
   d.text((x+5,y+3),f'{src.stem} {(off+j)/2:.1f}s',font=font,fill='yellow')
  sheet.save(out/f'full_sheet_{off//6+1}.jpg',quality=95)
 if a.asr:
  from faster_whisper import WhisperModel
  cache=Path.home()/'.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots'
  modeldir=next(p.parent for p in cache.glob('*/model.bin'))
  model=WhisperModel(str(modeldir),device='cpu',compute_type='int8',cpu_threads=2,local_files_only=True)
  audio=np.frombuffer(run(['ffmpeg','-v','error','-i',src,'-vn','-ac','1','-ar','16000','-f','f32le','-']),np.float32).copy()
  segments,info=model.transcribe(audio,language='zh',beam_size=5,vad_filter=False,word_timestamps=True)
  report['asr']=[{'start':s.start,'end':s.end,'text':s.text,'words':[{'start':w.start,'end':w.end,'text':w.word} for w in (s.words or [])]} for s in segments]
 (out/'review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:report[k] for k in ['src','jumps','luma_jumps_gt8','wait','video_duration']},ensure_ascii=False))
 if 'asr' in report: print('ASR',json.dumps(report['asr'],ensure_ascii=False))

if __name__=='__main__':main()
