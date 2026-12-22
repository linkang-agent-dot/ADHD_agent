"""Reuse approved QTE UI sprites/animation, stream RGBA to ffmpeg; no PNG cache.
Usage: python overlay_romance_stream.py CLEAN META OUT
Loop duration is included so the hint remains visible until success.
"""
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
tool=Path(r'C:\ADHD_agent\KB\方法论\tools\x3_qte_ui_overlay.py')
spec=importlib.util.spec_from_file_location('approved_qte_ui',tool)
ui=importlib.util.module_from_spec(spec);spec.loader.exec_module(ui)

def main():
 clean,mp,out=sys.argv[1:4]
 meta=json.loads(Path(mp).read_text(encoding='utf-8'))
 qs=[]
 for q in meta['qte']:
  # Q supports freeze; display the same approved animation over the entire ping-pong wait.
  qq=dict(q,freeze=q.get('_extra',q.get('freeze',0)))
  obj=ui.Q(qq,q['text'].split('·')[-1].strip(),side=q.get('side','below'),hold_sec=1.0)
  if q.get('icon')=='kiss':
   obj.kiss=True
   obj.core=ui.core_layer('kiss')
  qs.append(obj)
 extras=[(q['t1'],q.get('_extra',0)) for q in meta['qte']]
 shift=lambda t:t+sum(e for end,e in extras if t>=end-1e-6)
 subs=[dict(t0=shift(s['t0']),t1=shift(s['t1']),L=ui.sub_layer(s['text'],None if s.get('player') else '阿米娜')) for s in meta['subs']]
 outline=ui.outline_layer();total=meta['total'];n=math.ceil(total*24)
 logpath=Path(out).with_suffix('.encode.log')
 with logpath.open('wb') as err:
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','720x1280','-r','24','-i','-',
    '-i',clean,'-filter_complex','[1:v][0:v]overlay=0:0:eof_action=pass,format=yuv420p[v]',
    '-map','[v]','-map','1:a','-c:v','libx264','-crf','16','-r','24','-c:a','copy','-t',str(total),out],stdin=subprocess.PIPE,stderr=err)
  try:
   for i in range(n):
    t=i/24;f=Image.new('RGBA',(720,1280),(0,0,0,0))
    for s in subs:
     if s['t0']-.15<=t<=s['t1']+.15:
      f.alpha_composite(ui.with_alpha(s['L'],min(1,(t-s['t0']+.15)/.15,(s['t1']+.15-t)/.15)))
    for q in qs:q.draw(f,t,outline)
    p.stdin.write(f.tobytes())
    if i%240==0:print('overlay',i,'/',n,flush=True)
  finally:p.stdin.close()
  code=p.wait()
 if code:raise RuntimeError(logpath.read_text(encoding='utf-8',errors='replace'))
 print(out,n,'frames')

if __name__=='__main__':main()
