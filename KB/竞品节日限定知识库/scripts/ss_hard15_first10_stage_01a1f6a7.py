"""Source-only compatibility proof and isolated10-skin input. Reuse unchanged R14b, no source/material edits."""
import json,hashlib,sys,shutil,math,zlib,os
from pathlib import Path
from datetime import datetime
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');O=D/'首5原源闭包';M=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/原生输入/ss_back_u2d_remaining5_r14b_wait10');H=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/原生输入/ss_back_u2d5_r14b');E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
originals={r['id']:r for r in read(D/'原始交接证据快照.json')['records']};profiles={r['id']:r for r in read(O/'十根原生渲染输入预检.json')['records']};graph=read(O/'十根原对象引用闭包.json');roots={r['id']:r for r in read(O/'十根与依赖下载计划_原生组件10.json')['selected_roots']};logical={r['catalog']['id']:r for r in read(O/'原逻辑依赖已解包.json')['records']};bycab={n['name'].lower():r for r in logical.values() for n in r['nodes'] if n['name'].lower().startswith('cab-')};cache={}
def asset(cab,pid):
 if cab not in cache:
  env=UnityPy.load(bycab[cab]['path']);cache[cab]=(env,next(o.assets_file for o in env.objects if o.assets_file.name.lower()==cab))
 return cache[cab][1].objects[int(pid)]
boolnames={'m_Degenerate','m_needLockWidth','m_needLockHeight'};intnames={'m_FillType','m_AspectRatioSource','m_FontStyle','m_FontSize','m_Anchor','m_HorizontalWrapMode','m_VerticalWrapMode','m_Effect','m_SortingOrder'}
def typed(k,v):
 r={'name':k}
 if k in boolnames:r.update(kind='bool',boolValue=bool(v))
 elif k in intnames:r.update(kind='int',intValue=int(v))
 elif isinstance(v,str):r.update(kind='string',stringValue=v)
 elif isinstance(v,dict) and 'm_PathID' in v:r.update(kind='object',objectNonNull=v['m_PathID']!=0)
 elif isinstance(v,dict) and 'r' in v:r.update(kind='color',vectorValue=dict(x=v['r'],y=v['g'],z=v['b'],w=v['a']))
 elif isinstance(v,dict) and 'x' in v:r.update(kind='vector2',vectorValue=dict(x=v['x'],y=v['y'],z=0,w=0))
 elif isinstance(v,(int,float)):r.update(kind='float',floatValue=v)
 else:raise AssertionError((k,v))
 return r
requests={};audits=[]
for row in graph['records']:
 sid=row['id'];assert row['all_original_PPtrs_resolved'];pr=profiles[sid];original=originals[sid];src=Path(original['source_file']);assert sha(src)==original['source_sha256'];env=UnityPy.load(str(src));objs={o.path_id:o for o in env.objects};trs={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'};gos={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='GameObject'};go_tr={v['m_GameObject']['m_PathID']:pid for pid,v in trs.items()}
 def path(pid):
  t=trs[pid];par=t['m_Father'];assert par['m_FileID']==0
  return (path(par['m_PathID'])+'/' if par['m_PathID'] else '')+gos[t['m_GameObject']['m_PathID']]['m_Name']
 profile=read(Path(original['source_profile'])) if original.get('source_profile') else {'scripts':[]};scripts=profile.get('scripts',[]);assert len(scripts)==pr['component_counts'].get('MonoBehaviour',0)
 expected=[s['assembly'].removesuffix('.dll')+'::'+(s.get('namespace','')+'.' if s.get('namespace') else '')+s['class'] for s in scripts];nodes=[];sorting=[];inactive=set()
 for s in scripts:
  fields=s['source_fields'];cls=s['class']
  if cls=='NightElement':assert fields['type'] in [0,2147483647] and all(not fields[k]['m_PathID'] for k in ['inAnim','inSprite','inLight']) and not fields['inAmbientIntensity'] and not fields['inBloom']
  else:assert cls in ['U2DSpriteMesh','U2DTextMesh','RendererSortingLayerModifier','RendererSortingOrderModifier']
  if cls not in ['U2DSpriteMesh','U2DTextMesh','RendererSortingLayerModifier','RendererSortingOrderModifier']:continue
  gid=fields['m_GameObject']['m_PathID'];tp=go_tr[gid];anc=[]
  while tp:
   if not gos[trs[tp]['m_GameObject']['m_PathID']]['m_IsActive']:anc.append(path(tp))
   tp=trs[tp]['m_Father']['m_PathID']
  assert anc,('U2D/sorting not original inactive',sid,cls);inactive.update(anc)
  n=dict(path=path(go_tr[gid]),type=(s.get('namespace','')+'.' if s.get('namespace') else '')+cls,scriptEnabled=bool(fields['m_Enabled']),fields=[typed(k,v) for k,v in fields.items() if k not in ['m_GameObject','m_Enabled','m_Script','m_Name']])
  (nodes if cls.startswith('U2D') else sorting).append(n)
 maps=[]
 for a in pr['animators']:
  base=path(go_tr[a['tree']['m_GameObject']['m_PathID']]);mp={}
  for pid in trs:
   full=path(pid)
   if full==base or full.startswith(base+'/'):mp.setdefault(zlib.crc32(full[len(base):].lstrip('/').encode())&0xffffffff,[]).append(full)
  maps.append(mp)
 events=[];risks=[];unknown=[]
 for c in row['original_clips']:
  tree=asset(c['cab'],c['path_id']).read_typetree();events.extend(tree.get('m_Events',[]))
  for b in tree.get('m_ClipBindingConstant',{}).get('genericBindings',[]):
   typ=b.get('typeID',b.get('typeId'));assert typ!=114,('Original MB clip binding',sid,b)
   if typ==1 and inactive:
    targets={p for mp in maps for p in mp.get(b['path'],[])}
    if len(targets)!=1:unknown.append(b)
    if targets&inactive:risks.append(b)
 assert not events and not unknown and not risks,('Unclosed original callback/activation',sid,len(events),len(unknown),len(risks))
 empty=[]
 for r in pr['renderers']:
  if r['type'] in ['MeshRenderer','SkinnedMeshRenderer']:
   empty.extend(path(go_tr[r['game_object']['m_PathID']])+' | slot='+str(i) for i,v in enumerate(r.get('m_Materials',[])) if not v['m_PathID'])
 if sid in ['29200526','29200597']:seconds=read(E/('原生输入/ss_visibility_N202_v11_1450/requests/'+sid+'-cycle.json'))['seconds']
 elif sid=='29201669':seconds=read(E/('原生输入/ss_pixelP03_v5_1030/requests/'+sid+'-cycle.json'))['seconds']
 else:seconds=max(6,max([0]+[(c['muscle_stop'] or 0)-(c['muscle_start'] or 0) for c in row['original_clips']]),max([0]+[s['lengthInSec'] for s in pr['systems']]))
 assert 0<seconds<=180
 requests[sid]=dict(skinId=sid,rootBundle=roots[sid]['bundle']['name'],rootPath=row['resource_key'],bundles=[dict(name=logical[b]['catalog']['name'],file=str(b)+'.unity3d',sha256=logical[b]['sha256']) for b in row['logical_bundle_ids']],fps=12,width=768,height=768,expectedParticles=len(pr['systems']),expectedAnimators=len(pr['animators']),expectedSprites=pr['component_counts'].get('SpriteRenderer',0),expectedScripts=expected,sourceInactiveU2D=nodes,sourceInactiveSorting=sorting,expectedOriginalNullMeshSlots=empty,seconds=seconds,padding=1.35,pixelFit=True,cameraEuler=dict(x=45,y=45,z=0))
 audits.append({'id':sid,'source_sha256':sha(src),'source_inactive_U2D':len(nodes),'inactive_ancestors':sorted(inactive),'clips':len(row['original_clips']),'clip_events':0,'activation_risks':0,'unresolved_GO_bindings':0,'whole_PPtr_resolved':True,'seconds':seconds,'no_runtime_or_original_changes':True})
(D/'首5原源兼容审计.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':audits,'ready_for_visual_not_asserted':True},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'source_audits':audits},ensure_ascii=False),flush=True)
parent=read(H/'input.json');assert sha(H/'SsOriginalCapture.apk')==parent['sha256']
for name,h in parent['runtime_source_files'].items():assert sha(H/name)==h
main=read(M/'batch.json');assert len(main['runs'])==5
for r in main['runs']:requests[r['id']]=read(M/'requests'/(r['id']+'-cycle.json'))
assert len(requests)==10 and shutil.disk_usage('D:/').free>=5*2**30+1024*2**20
Q=D/'原生输入/ss_hard_first10_r14b_2355';assert not Q.exists();(Q/'requests').mkdir(parents=True);(Q/'original-bundles').mkdir()
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py']:os.link(H/name,Q/name)
shutil.copytree(H/'runtime-source',Q/'runtime-source');shutil.copyfile(H/'semantic-source.json',Q/'semantic-source.json');runs=[]
for sid,cfg in requests.items():
 for label,capture in [('diagnostic',False),('cycle',True)]:
  x=dict(cfg,runId=sid+'-'+label,capture=capture);x['seconds']=cfg['seconds'] if capture else 3
  (Q/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
 for b in cfg['bundles']:
  dest=Q/'original-bundles'/b['file'];src=M/'original-bundles'/b['file'] if sid not in originals else Path(next(r['path'] for r in logical.values() if r['sha256']==b['sha256']))
  if dest.exists():assert sha(dest)==b['sha256']
  else:
   assert src.is_file() and sha(src)==b['sha256']
   if src.drive.lower()==dest.drive.lower():os.link(src,dest)
   else:shutil.copyfile(src,dest)
  assert sha(dest)==b['sha256']
 runs.append({'id':sid,'seconds':cfg['seconds'],'owner':'01a1f6a7' if sid in originals else '01a1f32a','not_full_world_equivalence':True})
(Q/'batch.json').write_text(json.dumps({'runs':runs,'same_original_shader_material_assets':True,'new_visual_qualification':False},ensure_ascii=False,indent=2),encoding='utf-8')
identity=dict(parent,revision=Q.name,ids=list(requests),derived_from_frozen_input=str(H),derived_input_sha256=sha(H/'input.json'),scope_extension_source_audit=str(D/'首5原源兼容审计.json'),scope_extension_source_audit_sha256=sha(D/'首5原源兼容审计.json'),compiled_host_source_unchanged=True,APK_unchanged=True,source_scope='Original inactive U2D and original source-pink candidates with all original PPtrs; runtime checks unchanged; no new world lifecycle equivalence',own_ids=[r['id'] for r in runs if r['owner']=='01a1f6a7'],joint_owner_ids=[r['id'] for r in runs if r['owner']=='01a1f32a'],semantic_source=str(Q/'semantic-source.json'),original_PPtr_closure=str(O/'十根原对象引用闭包.json'),original_PPtr_closure_sha256=sha(O/'十根原对象引用闭包.json'),ready=False)
(Q/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(Q),'runs':runs,'APK':parent['sha256'],'new_build':False,'needs_joint_owner_confirmation_before_submit':True},ensure_ascii=False))
