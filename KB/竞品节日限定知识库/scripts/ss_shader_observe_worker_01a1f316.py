"""Observe original six-second shader motion; never synthesize animation or qualify a GIF."""
import sys,json,hashlib,math,zipfile,shutil
from pathlib import Path
deps=Path('_deps');deps.mkdir(exist_ok=True)
for wheel in Path('wheels').glob('*.whl'):
 with zipfile.ZipFile(wheel) as z:
  assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());z.extractall(deps)
sys.path.insert(0,str(deps.resolve()))
import numpy as np
from PIL import Image,ImageDraw
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
N=Path('native/out');receipt=read(N/'receipt.json');assert receipt['uninstall']=='Success' and receipt['viewer_present_after'] is False and not receipt['game_client_installed']
batch=read(Path('batch.json'));out=Path('out');out.mkdir(exist_ok=True);rows=[];sheet=Image.new('RGB',(1250,225*len(batch['runs'])),'white');draw=ImageDraw.Draw(sheet)
for n,run in enumerate(batch['runs']):
 sid=run['id'];r=next(r for r in receipt['runs'] if r['id']==sid);row={'id':sid,'captured':r['captured'],'qualified':False,'new_A_B_C':[0,0,0]}
 try:
  assert r['captured'],r.get('error');folder=N/sid/'cycle';probe=read(folder/'probe.json');done=read(folder/'done.json');cfg=read(Path('requests')/(sid+'-cycle.json'));times=[json.loads(s) for s in (folder/'frames.jsonl').read_text(encoding='utf-8').splitlines()]
  assert done['done'] and not done['failed'] and not done['diagnosticOnly'] and probe['phase']=='done'
  assert probe['missingScripts']==0 and probe['graphics']=='OpenGLES3' and probe['colorSpace']=='Gamma' and probe['screenSleepTimeout']==-1
  assert cfg['seconds']==6 and cfg['fps']==12 and cfg['expectedParticles']==cfg['expectedAnimators']==0
  assert probe['particles']==probe['animators']==0 and probe['sprites']==cfg['expectedSprites']
  assert len(times)==probe['frames']==math.ceil(float(np.float32(cfg['seconds'])*np.float32(cfg['fps'])))
  assert probe['nightRuntimeLoad'] and probe['nightCount']==cfg['expectedNight'] and probe['nightAssetRequestCalls']==probe['nightCorrectTypeCalls']==0
  assert sorted(probe['nightOriginalTypes'])==sorted(cfg['expectedOriginalNightTypes'])
  if cfg['expectedOriginalSorters']:assert probe['originalSortingBindings']
  clock_error=max(abs(t['engineTime']-t['time']) for t in times);assert clock_error<.015
  files=[folder/'frames'/t['file'] for t in times];edge=magenta=motion=0;first=None;sample_indices=sorted({0,len(files)//4,len(files)//2,3*len(files)//4,len(files)-1});samples=[]
  for i,f in enumerate(files):
   with Image.open(f) as image:
    im=image.convert('RGB');pixels=np.asarray(im);bg=pixels[0,0];mask=np.any(pixels!=bg,axis=2);assert mask.any()
    if first is None:first=pixels.copy()
    motion=max(motion,int(np.any(pixels!=first,axis=2).sum()));edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()));magenta=max(magenta,int(np.all(pixels==[255,0,255],axis=2).sum()))
    if i in sample_indices:samples.append(im.resize((200,200)))
  dest=out/sid;dest.mkdir(exist_ok=True)
  for name in ['probe.json','done.json','frames.jsonl']:shutil.copyfile(folder/name,dest/name)
  for name,f in [('first.png',files[0]),('last.png',files[-1])]:shutil.copyfile(f,dest/name)
  with zipfile.ZipFile(dest/'observed_original_frames.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
   for f in files:z.write(f,'frames/'+f.name)
   for name in ['probe.json','done.json','frames.jsonl']:z.write(folder/name,name)
   z.write(Path('requests')/(sid+'-cycle.json'),'capture_request.json')
  row.update(observed_seconds=cfg['seconds'],frames=len(files),max_RGB_changed_pixels=motion,max_edge_pixels=edge,max_exact_magenta_pixels=magenta,native_clock_max_error_s=clock_error,all_observed_RGB_frames_equal=motion==0,possible_dynamic_candidate=motion>0 and edge==magenta==0,original_source_pixels_modified=False,permanent_static_or_full_client_equivalence_claimed=False,probe_sha256=sha(dest/'probe.json'),archive_sha256=sha(dest/'observed_original_frames.zip'))
  draw.text((8,n*225+3),sid+' | original6s | max RGB changed='+str(motion),fill='black')
  for i,sample in enumerate(samples):sheet.paste(sample,(25+i*250,n*225+20))
 except Exception as exc:row['error']=str(exc)
 rows.append(row)
sheet.save(out/'observed_contact.png');shutil.copyfile(N/'receipt.json',out/'device_receipt.json')
result={'records':rows,'dynamic_candidate_ids':[r['id'] for r in rows if r.get('possible_dynamic_candidate')],'static_observed_ids':[r['id'] for r in rows if r.get('all_observed_RGB_frames_equal')],'blocked':[r['id'] for r in rows if r.get('error')],'new_A_B_C':[0,0,0],'scope':'Only original six seconds observed; no permanent-static/full-client equivalence claim; no fabricated GIF.'}
(out/'observed.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='records'},ensure_ascii=False))
