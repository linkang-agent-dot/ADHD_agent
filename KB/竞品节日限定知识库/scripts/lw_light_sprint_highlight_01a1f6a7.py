"""Pick complete native six-second windows for late-appearing subjects; no rerender or color edits."""
import argparse,hashlib,json,os,re,shutil,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent;E=Path(os.environ.get('LW_LIGHT_BATCH_ROOT','E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第三10'));AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();run=lambda args,**kw:subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw);ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','collect']);a=ap.parse_args();target=E/'highlight_inputs';P=E/'highlight_job.json';ids=os.environ.get('LW_LIGHT_HIGHLIGHT_IDS','16163,16170,16179').split(',');native=read(E/'jobs.json')['jobs'];reg=read(E/'encode_jobs.json')
variant_name=os.environ.get('LW_LIGHT_HIGHLIGHT_VARIANT','default');assert re.fullmatch('[A-Za-z0-9_-]+',variant_name)
if variant_name!='default':target=E/('highlight_inputs_'+variant_name);P=E/('highlight_job_'+variant_name+'.json')
if a.mode=='submit':
 assert not target.exists() and not P.exists();target.mkdir();base=Path(reg[ids[0]]['input']);shutil.copytree(base/'wheels',target/'wheels',copy_function=os.link);shutil.copyfile(base/'lw_codec.py',target/'lw_codec.py');(target/'ids.json').write_text(json.dumps(ids),encoding='utf-8')
 code='''import sys,json,zipfile,hashlib
from pathlib import Path
deps=Path('_deps');deps.mkdir(exist_ok=True)
for w in Path('wheels').glob('*.whl'):
 with zipfile.ZipFile(w) as z:z.extractall(deps)
sys.path.insert(0,str(deps.resolve()))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from lw_codec import encode_timeline_gif
out=Path('out');out.mkdir();rows=[];font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
for n,sid in enumerate(json.loads(Path('ids.json').read_text())):
 d=Path('n'+str(n))/'out'/sid/'cycle';ts=[json.loads(x) for x in (d/'frames.jsonl').read_text().splitlines()];fps=json.loads((d/'done.json').read_text())['fps'];frames=[Image.open(d/'frames'/r['file']).convert('RGB') for r in ts];bg=np.asarray(frames[0])[0,0];areas=[];boxes=[]
 for im in frames:
  a=np.asarray(im);mask=np.any(a!=bg,axis=2);ys,xs=np.where(mask);boxes.append((int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1));areas.append(int(mask.sum()))
 count=round(6*fps);choices=[i for i in range(len(frames)-count+1) if abs(sum(t['duration_seconds'] for t in ts[i:i+count])-6)<1e-6];assert choices
 start=max(choices,key=lambda i:(min(areas[i:i+count]),sum(areas[i:i+count])));b=boxes[start:start+count];w,h=frames[0].size;crop=(max(0,min(x[0] for x in b)-24),max(0,min(x[1] for x in b)-24),min(w,max(x[2] for x in b)+24),min(h,max(x[3] for x in b)+24));dest=out/sid;dest.mkdir();cover=encode_timeline_gif(dest/'cover.gif',[im.crop(crop) for im in frames[start:start+count]],[t['duration_seconds'] for t in ts[start:start+count]],fps,3*2**20);assert cover['duration_ms']==6000
 sheet=Image.new('RGB',(1280,340),'#25282e');draw=ImageDraw.Draw(sheet);draw.text((10,5),sid+' native '+str(round(ts[start]['time_seconds'],3))+'s +6s',font=font,fill='white')
 with Image.open(dest/'cover.gif') as im:
  decoded=[];t=0
  for f in ImageSequence.Iterator(im):decoded.append((t,f.convert('RGB').copy()));t+=f.info['duration']
  for c,at in enumerate([0,1500,3000,4500]):
   f=next(f for st,f in reversed(decoded) if st<=at);f.thumbnail((310,290));sheet.paste(f,(c*320+(320-f.width)//2,42+(290-f.height)//2))
 sheet.save(dest/'cover_decoded.png');cover['path']=Path(cover['path']).relative_to(out).as_posix();p=dest/'cover_decoded.png';rows.append({'id':sid,'cover':cover,'cover_decoded':{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()},'cover_start_native_frame':start,'cover_excerpt_start_seconds':ts[start]['time_seconds'],'crop':crop,'selection':'Maximize minimum native foreground over all72 frames, then mean, only full6s windows; manual visual review required.','source_modified':False})
Path('out/manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print('NATIVE_HIGHLIGHTS',[(r['id'],r['cover_excerpt_start_seconds']) for r in rows])
''';compile(code,str(target/'highlights.py'),'exec');(target/'highlights.py').write_text(code,encoding='utf-8');argv=[AWM,'run','--dir',str(target),'--no-git','--worker',os.environ.get('LW_LIGHT_HIGHLIGHT_WORKER','node27'),'--workspace','lw-light-native-highlights-01a1f6a7-'+'-'.join(ids)+'-'+variant_name]
 for n,sid in enumerate(ids):assert native[sid]['released'] and native[sid]['native_captured'];argv+=['--input',native[sid]['job']+':n'+str(n)]
 argv+=['--output','out/**','--timeout','10m','--detach','--','python','highlights.py'];r=run(argv,env=dict(os.environ,TEMP=str(E/'awm_temp'),TMP=str(E/'awm_temp')));jobs=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert jobs;P.write_text(json.dumps({'job':jobs[-1],'input':str(target),'ids':ids},indent=2),encoding='utf-8');print(jobs[-1]);raise SystemExit()
j=read(P);s=json.loads(run([AWM,'status',j['job'],'--json']).stdout);assert s['state']=='passed';v=json.loads(run([AWM,'verify',j['job'],'--json'],cwd=target).stdout);assert v['matches'];fetch=E/'highlight_results'/j['job'];fetch.mkdir(parents=True);run([AWM,'fetch',j['job'],'--to',str(fetch)]);rows=read(fetch/'out/manifest.json')
assert [r['id'] for r in rows]==j['ids']==ids and s['inputs']==[{'job':native[sid]['job'],'dir':'n'+str(n)} for n,sid in enumerate(ids)]
for r in rows:
 sid=r['id'];old_result=Path(reg[sid]['result']);m=read(old_result/'local_manifest.json')
 for k in ['cover','cover_decoded']:
  p=fetch/'out'/r[k]['path'];assert sha(p)==r[k]['sha256'];r[k]['path']=str(p);m[k]=r[k]
 m.update(cover_excerpt_start_seconds=r['cover_excerpt_start_seconds'],cover_crop_all_window_frames=r['crop'],cover_selection=r['selection'],highlight_encode_job=j['job'],unchanged_full_detail_media=True);variant=E/'highlight_variants'/sid;variant.mkdir(parents=True);(variant/'local_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');reg[sid].update(original_encode_result=str(old_result),result=str(variant),highlight_job=j['job'])
(E/'encode_jobs.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'ids':ids,'result':str(fetch),'starts':[(r['id'],r['cover_excerpt_start_seconds']) for r in rows]},ensure_ascii=False))
