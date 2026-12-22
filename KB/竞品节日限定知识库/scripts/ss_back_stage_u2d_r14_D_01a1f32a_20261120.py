"""Stage selected owned U2D roots, exact original fields and inactive paths included per request."""
import argparse,json,hashlib,math,shutil,os
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--out',required=True,type=Path);a=ap.parse_args()
S=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=D/'UnityProjectU2DInactiveR14';O=E/'U2D10';B=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert a.out.resolve().is_relative_to((D/'原生输入').resolve()) and not a.out.exists() and shutil.disk_usage('D:/').free>=5*2**30
build=rd(P/'outputs/build-result.json');process=rd(P/'outputs/android-process-result.json');semantic=rd(P/'outputs/semantic-source.json');assert build['result']=='Succeeded' and build['errors']==0 and process['exitCode']==0 and datetime.fromisoformat(process['at'])>=datetime.fromisoformat(semantic['at'])
assert sorted(rd(P/'outputs/ndk-preferences-before.json'),key=lambda r:r['Name'])==sorted(rd(P/'outputs/ndk-preferences-after.json'),key=lambda r:r['Name'])
for name,digest in semantic['source_files'].items():assert sha(P/name)==digest
scope=rd(B/'范围与进度.json');eligible={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};assert set(a.ids)<=eligible and set(a.ids)<=set(semantic['ids']) and 1<=len(a.ids)<=10
graph=rd(O/'十根原对象引用闭包.json');rows={r['id']:r for r in graph['records']};profiles={r['id']:r for r in rd(O/'十根原生渲染输入预检.json')['records']};scripts={r['id']:r for r in rd(O/'原脚本闭包_U2D仅字段待方法.json')['records']};roots={r['id']:r for r in rd(O/'取源计划.json')['selected_roots']};logical={r['catalog']['id']:r for r in rd(O/'原逻辑依赖已解包.json')['records']};fields=rd(O/'原U2D字段与网格.json')['records'];inactive=rd(O/'原U2D有效激活与回调范围.json')['records'];bindings={r['id']:r for r in rd(O/'U2D原禁用父节点_精确动画激活审计.json')['records']}
boolnames={'m_Degenerate','m_needLockWidth','m_needLockHeight'};intnames={'m_FillType','m_AspectRatioSource','m_FontStyle','m_FontSize','m_Anchor','m_HorizontalWrapMode','m_VerticalWrapMode','m_Effect','m_SortingOrder'}
def typed(name,v):
 r=dict(name=name)
 if name in boolnames:r.update(kind='bool',boolValue=bool(v))
 elif name in intnames:r.update(kind='int',intValue=int(v))
 elif isinstance(v,str):r.update(kind='string',stringValue=v)
 elif isinstance(v,dict) and 'm_PathID' in v:r.update(kind='object',objectNonNull=v['m_PathID']!=0)
 elif isinstance(v,dict) and 'r' in v:r.update(kind='color',vectorValue=dict(x=v['r'],y=v['g'],z=v['b'],w=v['a']))
 elif isinstance(v,dict) and 'x' in v:r.update(kind='vector2',vectorValue=dict(x=v['x'],y=v['y'],z=0,w=0))
 elif isinstance(v,(int,float)):r.update(kind='float',floatValue=v)
 else:raise AssertionError((name,v))
 return r
a.out.mkdir();(a.out/'requests').mkdir();(a.out/'original-bundles').mkdir();(a.out/'runtime-source').mkdir()
for name in ['SsOriginalCapture.apk']:shutil.copyfile(P/'outputs'/name,a.out/name)
for name in ['device_batch.py','png_probe.py']:shutil.copyfile(D/'原生输入/ss_back_1336_r12'/name,a.out/name)
for p in (P/'Assets').rglob('*'):
 if p.is_file() and p.suffix in ['.cs','.asmdef','.xml']:
  dst=a.out/'runtime-source'/p.relative_to(P/'Assets');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
for name in ['build-result.json','android-process-result.json','ndk-preferences-before.json','ndk-preferences-after.json']:shutil.copyfile(P/'outputs'/name,a.out/'runtime-source'/name)
shutil.copyfile(P/'ProjectSettings/TagManager.asset',a.out/'runtime-source/TagManager.asset')
runs=[]
for sid in a.ids:
 row=rows[sid];pr=profiles[sid];sc=scripts[sid];assert sc['all_reachable_source_scripts_accounted'] and row['all_original_PPtrs_resolved'];expected=[r['assembly'].removesuffix('.dll')+'::'+(r['namespace']+'.' if r['namespace'] else '')+r['class'] for r in sc['original_scripts']]
 nodes=[]
 for f in fields:
  if f['id']!=sid or f['script']['class'] not in ['U2DSpriteMesh','U2DTextMesh']:continue
  act=next(r for r in inactive if r['id']==sid and r['original_script_path_id']==f['script']['path_id']);assert not act['effective_original_active'] and act['original_inactive_ancestors']
  tree=f['tree'];nodes.append(dict(path=act['path'],type=f['script']['class'],scriptEnabled=bool(tree['m_Enabled']),fields=[typed(k,v) for k,v in tree.items() if k not in ['m_GameObject','m_Enabled','m_Script','m_Name']]))
 assert len(nodes)==2
 sorting=[]
 for f in fields:
  if f['id']!=sid or f['script']['class'] not in ['RendererSortingLayerModifier','RendererSortingOrderModifier']:continue
  same=next(v for v in fields if v['id']==sid and v['script']['class'] in ['U2DSpriteMesh','U2DTextMesh'] and v['tree']['m_GameObject']==f['tree']['m_GameObject'])
  act=next(v for v in inactive if v['id']==sid and v['original_script_path_id']==same['script']['path_id']);assert not act['effective_original_active']
  tree=f['tree'];sorting.append(dict(path=act['path'],type='NexgenDragon.'+f['script']['class'],scriptEnabled=bool(tree['m_Enabled']),fields=[typed(k,v) for k,v in tree.items() if k not in ['m_GameObject','m_Enabled','m_Script','m_Name']]))
 assert len(sorting)==4
 loop=math.lcm(*[round(q['lengthInSec']*1000) for q in pr['systems'] if q['looping']])/1000;finite=max([0]+[q['lengthInSec']+max(q['startDelay']['scalar'],q['startDelay']['minScalar'])+max(q['startLifetime']['scalar'],q['startLifetime']['minScalar']) for q in pr['systems'] if not q['looping']]);clips=max([0]+[(q['muscle_stop'] or 0)-(q['muscle_start'] or 0) for q in row['original_clips']]);seconds=max(6,min(loop,60),finite,clips);assert seconds<=180
 for label,capture in [('diagnostic',False),('cycle',True)]:
  cfg=dict(skinId=sid,runId=sid+'-'+label,rootBundle=roots[sid]['bundle']['name'],rootPath=row['resource_key'],bundles=[dict(name=logical[b]['catalog']['name'],file=str(b)+'.unity3d',sha256=logical[b]['sha256']) for b in row['logical_bundle_ids']],fps=12,width=768,height=768,expectedParticles=len(pr['systems']),expectedAnimators=len(pr['animators']),expectedSprites=pr['component_counts'].get('SpriteRenderer',0),expectedScripts=expected,sourceInactiveU2D=nodes,seconds=seconds if capture else 3,padding=1.35,pixelFit=True,capture=capture,cameraEuler=dict(x=45,y=45,z=0))
  cfg['sourceInactiveSorting']=sorting
  (a.out/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
  for b in row['logical_bundle_ids']:
   src=Path(logical[b]['path']);dst=a.out/'original-bundles'/(str(b)+'.unity3d');assert sha(src)==logical[b]['sha256']
   if not dst.exists():
    cached=D/'原生输入/ss_back_u2d977_r14/original-bundles'/(str(b)+'.unity3d')
    if cached.is_file() and sha(cached)==logical[b]['sha256']:os.link(cached,dst)
    else:shutil.copyfile(src,dst)
 runs.append(dict(id=sid,seconds=seconds,strict_all_emitters_loop_claim=False,source_clip_max_seconds=clips,source_inactive_U2D_count=len(nodes)))
shutil.copyfile(P/'outputs/semantic-source.json',a.out/'semantic-source.json');parent=dict(revision=a.out.name,sha256=sha(a.out/'SsOriginalCapture.apk'),own_package='com.tap4fun.ssoriginal',hostScreenSleepTimeout=-1,no_game_APK=True,original_PPtr_closure=str(O/'十根原对象引用闭包.json'),original_PPtr_closure_sha256=sha(O/'十根原对象引用闭包.json'),original_script_closure=str(O/'原脚本闭包_U2D仅字段待方法.json'),original_script_closure_sha256=sha(O/'原脚本闭包_U2D仅字段待方法.json'),semantic_source=str(a.out/'semantic-source.json'),semantic_source_sha256=sha(a.out/'semantic-source.json'),runtime_source_files={str(p.relative_to(a.out)):sha(p) for p in (a.out/'runtime-source').rglob('*') if p.is_file()},authority='Retained SS roots, original inactive U2D constructor/fields branch only; exact original ancestry/fields/zero-active-callback checks. New native/visual candidate, no full active UI lifecycle equivalence.',source_scripts_removed=False,source_original_resources_changed=False,qualification=False,host_variant_leader_approved=False,u2d_original_inactive_scope=True)
(a.out/'input.json').write_text(json.dumps(parent,ensure_ascii=False,indent=2),encoding='utf-8');(a.out/'batch.json').write_text(json.dumps(dict(runs=runs,scope='Original inactive namebar retained; any activation, field mismatch or unsupported callback rejects. Complete requested intervals; not automatic visual qualification.'),ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(input=str(a.out),runs=runs,APK_sha256=parent['sha256']),ensure_ascii=False))
