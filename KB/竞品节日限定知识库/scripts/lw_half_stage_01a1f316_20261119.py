"""Stage a bounded batch from our own172 roots, retaining original source receipts."""
import argparse,json,hashlib,shutil,struct,subprocess,zlib,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from lw_half_native_components_01a1f316 import original_empty_signal_receiver
import sys,warnings
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
B=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');C=B/'half_01a1f316';P=Path(r'D:\CompetitorRender\LWCityHalf_01a1f316_20261119')
ap=argparse.ArgumentParser();ap.add_argument('--offset',type=int,default=0);ap.add_argument('--limit',type=int,default=1);ap.add_argument('--skin-ids',nargs='+');ap.add_argument('--revision',default='r1');ap.add_argument('--retry-dir',default='original_cdn');ap.add_argument('--resolution',type=int,default=768);ap.add_argument('--width',type=int);ap.add_argument('--height',type=int);ap.add_argument('--fit-visible-pixels',action='store_true');ap.add_argument('--preflight',action='store_true');ap.add_argument('--c-stage',action='store_true');ap.add_argument('--e-stage',action='store_true');ap.add_argument('--front-transfer',action='store_true');ap.add_argument('--front-mixed-simple',action='store_true');args=ap.parse_args()
assert not args.front_mixed_simple or args.front_transfer
if args.front_transfer:
 assert args.skin_ids and args.e_stage,'Delegated front50 requires explicit IDs and owned E input'
 A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316'
assert 384<=args.resolution<=4096
assert not(args.c_stage and args.e_stage)
assert (args.width is None)==(args.height is None)
if args.width is not None:assert 384<=args.width<=4096 and 384<=args.height<=4096
assert args.retry_dir in ['original_cdn','original_cdn_retry1','original_cdn_retry2']
scope=json.loads((A/'范围与避撞.json').read_text(encoding='utf-8'))['records'];chosen=[r for r in scope if r['id'] in args.skin_ids] if args.skin_ids else scope[args.offset:args.offset+args.limit];assert chosen
if args.skin_ids:assert len(chosen)==len(set(args.skin_ids)), 'Explicit IDs must all belong to our172-root scope'
supported={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent'}
if args.front_mixed_simple:supported.add('SimpleAnimation')
for r in chosen:
 assert r['component_counts'].get('PlayableDirector',0)==1,('Unreviewed original director topology',r['id'],r['component_counts'].get('PlayableDirector',0))
 env=UnityPy.load(Path(r['source']['path']).read_bytes());objs={o.path_id:o for o in env.objects};ts={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'}
 root=next(pid for pid,t in ts.items() if str(t['m_GameObject']['m_PathID'])==str(r['root_path_id']));gids=set();todo=[root]
 while todo:
  t=ts[todo.pop()];gids.add(t['m_GameObject']['m_PathID']);todo.extend(p['m_PathID'] for p in t['m_Children'])
 classes=[]
 for o in objs.values():
  if o.type.name!='MonoBehaviour':continue
  t=o.read_typetree()
  if t.get('m_GameObject',{}).get('m_PathID') not in gids:continue
  sp=t['m_Script'];assert sp['m_FileID']==0;script=objs[sp['m_PathID']].read_typetree()
  if not original_empty_signal_receiver(script,t):classes.append(script['m_ClassName'])
 assert not(set(classes)-supported),('Unsupported source component preflight',r['id'],sorted(set(classes)-supported))
mapping=json.loads((B/'city_root_dlc_map.json').read_text(encoding='utf-8'));index=mapping['bundle_index'];source_rows={r['id']:r for r in mapping['records']}
all_ids=set();closures={}
for r in chosen:
 todo=[b['id'] for b in source_rows[r['id']]['bundles']];visited=set()
 while todo:
  bid=todo.pop()
  if bid in visited:continue
  visited.add(bid);todo.extend(index[str(bid)]['dependencies'])
 closures[r['id']]=visited;all_ids.update(visited)
sourcepaths={};missing=[]
for bid in all_ids:
 b=index[str(bid)];found=False
 for folder in [B/'original_cdn',C/'original_cdn',C/'original_cdn_retry1',C/'original_cdn_retry2']:
  f=folder/b['name'];receipt=f.with_suffix('.bundle.receipt.json')
  if f.is_file() and receipt.is_file():
   d=json.loads(receipt.read_text(encoding='utf-8'))
   if d.get('accepted') and f.stat().st_size==b['size']:sourcepaths[bid]=f;found=True;break
 if not found:missing.append(bid)
expected=sum(index[str(b)]['size'] for b in missing);normalized=sum(index[str(b)]['size']+32 for b in all_ids)
stats={'own_ordinals':[r['ordinal'] for r in chosen],'ids':[r['id'] for r in chosen],'bundle_count':len(all_ids),'new_bundles':len(missing),'new_bytes':expected,'runtime_bytes':normalized,'freeGiB':round(shutil.disk_usage('D:/').free/2**30,3)}
print('PLAN',json.dumps(stats),flush=True)
if args.preflight:
 ((A/'源审计' if args.front_transfer else C)/'pending_downloads.json').write_text(json.dumps([index[str(b)] for b in missing],ensure_ascii=False,indent=2),encoding='utf-8');raise SystemExit
if args.e_stage:
 assert not missing,'E-stage uses validated existing D originals only'
 assert shutil.disk_usage('E:/').free-normalized-64*2**20>=5*2**30,'Keep E>=5GiB after owned input'
 staging_root=Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120/原生输入' if args.front_transfer else 'E:/CompetitorRender/LWHalf_01a1f316_20261120/原生输入');runtime_cache=staging_root/'_immutable_runtime_cache'
elif args.c_stage:
 assert not missing,'C-stage uses validated existing D originals only; no new D downloads'
 assert shutil.disk_usage(A).free-normalized-64*2**20>=5*2**30,'Keep C>=5GiB after owned source/runtime input'
 staging_root=A/'原生输入';runtime_cache=staging_root/'_immutable_runtime_cache'
else:
 assert shutil.disk_usage('D:/').free-expected-normalized>=5*2**30,'Keep D>=5GiB after exact planned source/runtime bundles'
 staging_root=Path(r'D:\gamelab_cache\_awm\20261119');runtime_cache=C/'immutable_runtime_cache'
OUT=staging_root/f'lw_half_01a1f316_{chosen[0]["id"]}_{chosen[-1]["id"]}_{args.revision}'
assert not OUT.exists(),OUT
(OUT/'original-bundles').mkdir(parents=True);(OUT/'requests').mkdir()
if not args.c_stage:(C/args.retry_dir).mkdir(exist_ok=True)
def immutable_link(data,destination,suffix):
 # Hash-addressed owned cache: only new files are linked; frozen old job inputs stay unchanged.
 digest=hashlib.sha256(data).hexdigest();cache=runtime_cache;cache.mkdir(parents=True,exist_ok=True);cached=cache/(digest+suffix)
 if cached.exists():assert hashlib.sha256(cached.read_bytes()).hexdigest()==digest,'Immutable runtime cache differs'
 else:
  with cached.open('xb') as handle:handle.write(data)
 assert not destination.exists();os.link(cached,destination)
 assert hashlib.sha256(destination.read_bytes()).hexdigest()==digest
 return digest
def fetch(bid):
 b=index[str(bid)];f=C/args.retry_dir/b['name'];assert not f.exists(),'Do not overwrite failed/incomplete source'
 url='https://lastwar-cdn.akamaized.net/hotupdate/com.fun.lastwar.gp/Android/'+b['name']
 run=subprocess.run(['curl.exe','-sS','--fail-with-body','--location','--connect-timeout','15','--max-time','90','--max-filesize',str(b['size']+1024),'-o',str(f),'-w','%{http_code}',url],capture_output=True,encoding='utf-8',errors='replace')
 raw=f.read_bytes() if f.exists() else b'';accepted=run.returncode==0 and run.stdout=='200' and len(raw)==b['size'] and zlib.crc32(raw)==b['crc'] and raw.startswith(b'UnityFS')
 receipt={'at':datetime.now().astimezone().isoformat(),'url':url,'accepted':accepted,'http':run.stdout,'exit':run.returncode,'bytes':len(raw),'expected_bytes':b['size'],'sha256':hashlib.sha256(raw).hexdigest(),'crc32':zlib.crc32(raw),'expected_crc32':b['crc'],'error':run.stderr[:250]}
 f.with_suffix('.bundle.receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');assert accepted,receipt
 return bid,f
with ThreadPoolExecutor(max_workers=3) as pool:
 for bid,f in pool.map(fetch,missing):sourcepaths[bid]=f
specs={};proof=[]
for bid in sorted(all_ids):
 b=index[str(bid)];f=sourcepaths[bid];raw=f.read_bytes();assert len(raw)==b['size'] and zlib.crc32(raw)==b['crc']
 pos=8;version=struct.unpack_from('>I',raw,pos)[0];pos+=4;assert version==7;strings=[]
 for _ in range(2):end=raw.index(0,pos);strings.append(raw[pos:end]);pos=end+1
 size,compressed,uncompressed,flags=struct.unpack_from('>QIII',raw,pos);assert size==len(raw)
 old_start=(pos+20+15)//16*16;head=b'UnityFS\0'+struct.pack('>I',version)+strings[0]+b'\0'+b'2019.4.41f1\0';new_start=(len(head)+20+15)//16*16
 normalized=head+struct.pack('>QIII',len(raw)+new_start-old_start,compressed,uncompressed,flags);normalized+=b'\0'*(new_start-len(normalized));normalized+=raw[old_start:];assert normalized[new_start:]==raw[old_start:]
 dest=OUT/'original-bundles'/b['name'];immutable_link(normalized,dest,'.bundle')
 specs[bid]={'name':b['name'],'file':b['name'],'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'originalSha256':hashlib.sha256(raw).hexdigest()};proof.append({'id':bid,'source':str(f),'source_sha256':specs[bid]['originalSha256'],'runtime_sha256':specs[bid]['sha256'],'compressed_payload_unchanged':True})
runs=[]
for r in chosen:
 mr=source_rows[r['id']];env=UnityPy.load(sourcepaths[mr['bundles'][0]['id']].read_bytes());ab=next(o for o in env.objects if o.type.name=='AssetBundle');objects=ab.assets_file.objects
 ptr=next(v['asset'] for k,v in ab.read_typetree()['m_Container'] if k.lower()==mr['manifest_paths'][0]);assert str(ptr['m_PathID'])==str(r['root_path_id'])
 gos={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='GameObject'};trs={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='Transform'}
 root=next(pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==ptr['m_PathID']);paths={};todo=[(root,[])]
 while todo:
  tid,path=todo.pop();t=trs[tid];paths[t['m_GameObject']['m_PathID']]=path;todo.extend((c['m_PathID'],path+[i]) for i,c in enumerate(t['m_Children']))
 def ref(p):
  if not p['m_PathID']:return None
  assert p['m_FileID']==0
  o=objects[p['m_PathID']];go=o.path_id if o.type.name=='GameObject' else o.read_typetree()['m_GameObject']['m_PathID'];return paths[go]
 lods=[];scripts=[];directors=[];null_main=[];orphan_renderers=[]
 for o in objects.values():
  if o.type.name!='ParticleSystemRenderer':continue
  t=o.read_typetree();gid=t['m_GameObject']['m_PathID'];materials=t['m_Materials']
  if gid not in paths:continue
  particle=[]
  for cp in gos[gid]['m_Component']:
   cp=cp.get('component',cp);co=objects[cp['m_PathID']]
   if co.type.name=='ParticleSystem':particle.append(co.read_typetree())
  if not particle:orphan_renderers.append({'path':paths[gid],'sourceRendererPathId':str(o.path_id)})
  if len(materials)>=2 and not materials[0]['m_PathID'] and materials[1]['m_PathID'] and len(particle)==1 and particle[0].get('TrailModule',{}).get('enabled'):null_main.append({'path':paths[gid],'sourceRendererPathId':str(o.path_id),'sourceTrailMaterialPathId':str(materials[1]['m_PathID'])})
 for o in objects.values():
  if o.type.name not in ['MonoBehaviour','PlayableDirector']:continue
  t=o.read_typetree();gid=t.get('m_GameObject',{}).get('m_PathID')
  if gid not in paths:continue
  if o.type.name=='PlayableDirector':directors.append(t);continue
  sp=t['m_Script'];assert sp['m_FileID']==0;name=objects[sp['m_PathID']].read_typetree()['m_ClassName'];scripts.append(name)
  script=objects[sp['m_PathID']].read_typetree()
  assert name in supported or original_empty_signal_receiver(script,t),('Unsupported source component',r['id'],name)
  if name=='SceneLODEffect':
   for item in t['objects']:
    mn,mx=item['range']['x'],item['range']['y'];ro=objects.get(item['renderer']['m_PathID'])
    lods.append({'objectPath':ref(item['gameObject']),'minLOD':mn,'maxLOD':mx,'isMain':mn<=0 and mx>=999,'particlePath':ref(item['particle']),'hasParticle':bool(item['particle']['m_PathID']),'rendererPath':ref(item['renderer']),'hasRenderer':bool(item['renderer']['m_PathID']),'rendererType':ro.type.name if ro else None})
 assert len(directors)==1,('Unreviewed exact-root director topology',r['id'],len(directors))
 config={'bundles':[specs[b] for b in sorted(closures[r['id']])],'rootBundle':mr['bundles'][0]['name'],'rootPath':mr['manifest_paths'][0],'skinId':r['id'],'fps':12,'resolution':args.resolution,'expectedParticles':r['component_counts'].get('ParticleSystem',0),'expectedAnimators':r['component_counts'].get('Animator',0),'expectedDirectors':1,'expectedManualLODCount':scripts.count('SceneLODEffect'),'lods':lods,'originalScripts':scripts,'fitParticleBounds':True,'fitVisiblePixels':args.fit_visible_pixels}
 config['originalNullMainMaterials']=null_main
 config['originalOrphanPSRenderers']=orphan_renderers
 config['expectedNativeEmptySignalReceivers']=scripts.count('SignalReceiver')
 if args.front_mixed_simple:
  support=json.loads((A/'源审计/runtime_support'/(r['id']+'_runtime_support.json')).read_text(encoding='utf-8'))
  assert scripts.count('SimpleAnimation')>0 and sorted(support['scripts'])==sorted(scripts) and str(support['rootPathId'])==str(r['root_path_id'])
  config.update(timelineMode=True,restoreSimpleAnimations=True,expectedSimpleAnimations=scripts.count('SimpleAnimation'),expectedRestoredScripts=sum(s!='SceneLODEffect' for s in scripts),originalControllers=[],expectedWorldEffects=0,originalZeroCapacityMaterials=support.get('originalZeroCapacityMaterials',[]))
 if args.width is not None:config.update(width=args.width,height=args.height)
 for capture,label in [(False,'diagnostic'),(True,'cycle')]:
  request=dict(config,capture=capture,runId=r['id']+'-'+label);(OUT/'requests'/(r['id']+'-'+label+'.json')).write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf-8')
 runs.append({'id':r['id'],'name':r['name'],'ordinal':r['ordinal'],'key':r['key'],'aliases':[{'id':r['id'],'key':r['key'],'name':r['name'],'configured_root':r['configured_root']}],'original_director':directors[0],'source_root_sha256':r['source']['sha256'],'source_root_path_id':r['root_path_id'],'source_scope':'Original2019 Timeline DLL/native animation+PS, source-CIL LOD0, neutral native-pass preview; original scene/postprocess not recreated'})
host_archive=json.loads((A/'原宿主_V15/manifest.json').read_text(encoding='utf-8')) if args.front_mixed_simple else None
apk=Path(host_archive['apk_preserved_in_immutable_input']) if host_archive else P/'outputs/LwCityOriginal.apk';assert apk.is_file()
if host_archive:assert hashlib.sha256(apk.read_bytes()).hexdigest()==host_archive['apk_sha256']
immutable_link(apk.read_bytes(),OUT/'LwCityOriginal.apk','.apk')
(OUT/'input.json').write_text(json.dumps({'package':'com.tap4fun.lwcityoriginal' if host_archive else 'com.tap4fun.lwcityhalf01a1f316','sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'source_project':str(A/'原宿主_V15/manifest.json') if host_archive else str(P)},indent=2),encoding='utf-8')
(OUT/'batch.json').write_text(json.dumps({'runs':runs,'configuration_count':len(runs),'appearance_count':len(runs),'source_proof':proof,'camera':{'euler':[45,0,0],'field_of_view':10},'source_scope':'Original native Timeline/PS; preview lighting only','ready_for_gallery':False},ensure_ascii=False,indent=2),encoding='utf-8')
for f in ['device_batch.py','png_probe.py']:
 source_name='device_batch_internal.py' if f=='device_batch.py' else f
 if host_archive:code=(Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入/lwcity_v14-timeline-Q5-0407')/f).read_text(encoding='utf-8')
 else:code=(R/'scripts/lw_city_half_01a1f316'/source_name).read_text(encoding='utf-8').replace('com.tap4fun.lwcityoriginal','com.tap4fun.lwcityhalf01a1f316')
 if f=='device_batch.py':code=code.replace('while time.monotonic()-start<150:', 'while time.monotonic()-start<240:').replace("call('pull',ROOT+'/output',str(target/'failure-outputs'),check=False)","call('pull',ROOT+'/output/'+runid,str(target/'failure-outputs'),check=False)")
 (OUT/f).write_text(code,encoding='utf-8')
print('STAGED',json.dumps({'out':str(OUT),'runs':[r['id'] for r in runs],'bundles':len(specs),'host':'frozen V15 original Simple+Timeline' if host_archive else 'own existing R8 native Timeline','apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest()},ensure_ascii=False),flush=True)
