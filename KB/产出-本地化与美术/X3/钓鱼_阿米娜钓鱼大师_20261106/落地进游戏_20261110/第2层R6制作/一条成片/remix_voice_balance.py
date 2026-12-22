"""Balance phrase levels before mixing; copy the approved encoded video unchanged.
Usage: python remix_voice_balance.py FINAL META PLAN OUT.mp4
"""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
spec=importlib.util.spec_from_file_location('onepiece',r'C:\ADHD_agent\KB\方法论\tools\x3_onepiece_build.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
src,meta_path,plan_path,out=map(Path,sys.argv[1:5])
meta=json.loads(meta_path.read_text(encoding='utf-8'));plan=json.loads(plan_path.read_text(encoding='utf-8'))
extras=[(q['t1'],q.get('_extra',0)) for q in meta['qte']]
shift=lambda t:t+sum(e for b,e in extras if t>=b-1e-6)
n=round(meta['total']*m.SR);voice=np.zeros((n,2),np.float32);spans=[];levels=[]
for c in plan['voice']['clips']:
 d=m.dur(c['wav']);tempo=min(1.35,max(.75,d/c['fit'])) if c.get('fit') else None
 x=m.load(c['wav'],tempo);before=float(m.lufs_of(x))
 target=-22 if '_hm' in Path(c['wav']).stem else -18
 x=m.to_lufs(x,target);at=shift(c['at']);m.place(voice,x,at);spans.append((at,at+len(x)/m.SR))
 levels.append({'clip':c['wav'],'source_lufs':before,'target_lufs':target,'gain_db':target-before,'at':at,'tempo':tempo})
mix=m.to_lufs(voice,-16)
for key,target in [('bgm',-25),('amb',-38)]:
 a=plan[key];x=m.to_lufs(m.load(a['clip']),a.get('lufs',target));x=np.tile(x,(n//len(x)+1,1))[:n]
 e=m.env_spans(n,spans,a.get('duck',1))
 if key=='bgm':
  fi,fo=int(.8*m.SR),int(1.2*m.SR);e[:fi]*=np.linspace(0,1,fi);e[-fo:]*=np.linspace(1,0,fo)
 mix+=x*e[:,None]
for a in plan['sfx']:m.place(mix,m.to_lufs(m.load(a['clip']),a.get('lufs',-25)),shift(a['at']))
premix=plan_path.parent/'premix_balanced.wav'
p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(m.SR),'-ac','2','-i','-','-c:a','pcm_s24le',str(premix)],input=(mix*.5).astype(np.float32).tobytes(),capture_output=True,check=True)
log=subprocess.run(['ffmpeg','-i',str(premix),'-af','loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,check=True).stderr.decode('utf-8','replace')
r=json.loads(log[log.rindex('{'):log.rindex('}')+1])
af=f"loudnorm=I=-20:TP=-1.5:LRA=11:measured_I={r['input_i']}:measured_TP={r['input_tp']}:measured_LRA={r['input_lra']}:measured_thresh={r['input_thresh']}:offset={r['target_offset']}:linear=true,alimiter=limit=0.7:level=disabled,aresample=48000"
subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-i',str(premix),'-filter_complex',f'[1:a]{af}[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(meta['total']),str(out)],check=True)
meta['loudness_after_LUFS_TP']=m.measure(str(out));meta['phrase_level_balance']=levels;meta['video_copy_from']=str(src)
Path(str(out)+'.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print('audio remixed, video copied:',out,'loudness',meta['loudness_after_LUFS_TP'])
