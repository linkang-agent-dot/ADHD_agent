"""Assemble leader-approved romantic chain with existing Chinese voice and QTE UI.
Usage: python build_romance.py 2|4 OUT.mp4
"""
import json
import os
from pathlib import Path
import subprocess
import sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent
OUT=Path(r'D:\KB_录屏过程稿\阿米娜第2层_20261113\romance_codex')
TOOLS=Path(r'C:\ADHD_agent\KB\方法论\tools')
SND=HERE.parents[1]/'五语新造型/声音'

def main():
 count=int(sys.argv[1]);target=Path(sys.argv[2]);target.parent.mkdir(parents=True,exist_ok=True)
 names=['L1','L2r','L3','L4r'][:count];parts=[];offsets={};t=0
 for name in names:
  src=HERE/'L1.mp4' if name=='L1' else OUT/(name+'.mp4')
  r=json.loads((OUT/('review_'+name)/'review.json').read_text(encoding='utf-8'))
  offsets[name]=t;parts.append({'src':str(src),'ss':0,'to':r['video_duration']});t+=r['video_duration']
 qs=[]
 settings=[('L1','hold','长按 · 扶住她的腰',[194,1152],None),
           ('L2r','swipe','下滑 · 把她拉近',[535,810],[535,1000]),
           ('L3','hold','长按 · 迎上去',[170,610],None)]
 for name,kind,text,p0,p1 in settings:
  if name not in names:continue
  r=json.loads((OUT/('review_'+name)/'review.json').read_text(encoding='utf-8'))
  q={'t0':offsets[name]+r['wait']['t0'],'t1':offsets[name]+r['wait']['t1'],
     'kind':kind,'text':text,'p0':p0,'loop':1,'side':'below'}
  if name=='L3':q['icon']='kiss'
  if p1:q['p1']=p1
  qs.append(q)
 voices=[];subs=[]
 def voice(name,wav,at,fit=None):
  c={'wav':str(OUT/(wav+'.wav')),'at':offsets[name]+at}
  if fit:c['fit']=fit
  voices.append(c)
 def sub(name,a,b,text,player=False):
  subs.append({'t0':offsets[name]+a,'t1':offsets[name]+b,'text':text,**({'player':True} if player else {})})
 voice('L1','N1_words',3.72,1.6);voice('L1','N1_hm',5.35,.75)
 sub('L1',3.72,6.1,'偷看多久啦？嗯？');sub('L1',6.5,8.2,'从你坐下就在看了。',True)
 voice('L2r','P3_first',.48,1.3);voice('L2r','P3_second',2.48,1.35)
 voice('L2r','P4_first',7.35,1.05);voice('L2r','P4_now',9.43,.88);voice('L2r','P4_you',11.05,1.35)
 sub('L2r',.48,3.9,'手这么烫……是在想我吧？');sub('L2r',4.3,6.0,'……被你发现了。',True)
 sub('L2r',7.35,12.4,'鱼不钓了。现在，只想钓你。')
 if count==4:
  # Filled/adjusted to measured mouth windows after source review.
  timing=json.loads((OUT/'later_voice_timing.json').read_text(encoding='utf-8'))
  for name in ['L3','L4r']:
   for c in timing[name]['voice']:voice(name,c['wav'],c['at'],c.get('fit'))
   for s in timing[name]['subs']:sub(name,s['t0'],s['t1'],s['text'],s.get('player',False))
 plan={'speaker':'阿米娜','skin_id':'5302004','video_parts':parts,'qte':qs,'subs':subs,
       'voice':{'mode':'clips','clips':voices,'lufs':-16},
       'bgm':{'clip':str(SND/'heroclub_qte_bgm_amina_sunset_doubao_src.mp3'),'lufs':-25,'duck':.7},
       'amb':{'clip':str(SND/'heroclub_qte_amb_amina_boat_cloth_doubao_src.mp3'),'lufs':-38},
       'sfx':[{'clip':str(SND/'heroclub_qte_react_amina_softlaugh_doubao_a.mp3'),'at':q['t1'],'lufs':-25} for q in qs],
       'out_lufs':-20}
 planpath=OUT/f'plan_{count}parts.json';planpath.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
 env=os.environ.copy();tmp=OUT/'tmp';tmp.mkdir(exist_ok=True)
 env.update(TEMP=str(tmp),TMP=str(tmp),ONEPIECE_KEEP_TMP='1',ONEPIECE_NO_UI='1',PYTHONUTF8='1')
 clean=OUT/f'clean_{count}parts.mp4'
 with (OUT/f'build_{count}parts.log').open('wb') as log:
  subprocess.run([sys.executable,str(TOOLS/'x3_onepiece_build.py'),str(planpath),str(clean)],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
 subprocess.run([sys.executable,str(HERE/'overlay_romance_stream.py'),str(clean),str(clean)+'.json',str(target)],env=env,check=True)
 print(target)

if __name__=='__main__':main()
