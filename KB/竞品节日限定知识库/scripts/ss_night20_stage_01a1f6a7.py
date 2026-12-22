"""Immutable own SS Visibility inputs: first two-root probe, then the exact twenty in tens."""
import argparse,hashlib,json,math,os,shutil,sys
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--batch',choices=['probe','001','002'],required=True);a=ap.parse_args()
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');P=E/'UnityProjectVisibilityR1';U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');F=U/'原生输入/ss_native10_v4_4545_0735'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
build=read(P/'outputs/build-result.json');process=read(P/'outputs/android-process-result.json');assert build['result']=='Succeeded' and build['errors']==0 and process['exitCode']==0
assert sorted(read(P/'outputs/ndk-preferences-before.json'),key=lambda r:r['Name'])==sorted(read(P/'outputs/ndk-preferences-after.json'),key=lambda r:r['Name'])
semantic=read(P/'outputs/semantic-source.json')
for name,h in semantic['source_files'].items():assert sha(P/name)==h
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7';scope=read(A/'范围与进度.json');audit=read(E/'来源证据/Night20_原序列化字段.json');ids=[r['id'] for r in audit['records']];assert set(ids)==set(scope['active_ids'])
selected=['29200821','29200875'] if a.batch=='probe' else ids[:10] if a.batch=='001' else ids[10:]
graph=read(E/'来源证据/Night20_原对象引用闭包.json');assert graph['all20_static_PPtrs_resolved'];bygraph={r['id']:r for r in graph['records']};bundles={r['id']:r for r in graph['bundles']};roots={r['id']:r for r in audit['records']};assets=read(U/'官方DLC_0554/asset_rows_GR.json');catalog={r['id']:r for r in read(U/'官方DLC_0554/bundle_rows_GR.json')}
out=E/'原生输入'/('ss_visibility_'+a.batch);assert not out.exists();out.mkdir(parents=True);(out/'requests').mkdir();(out/'original-bundles').mkdir()
union={b for sid in selected for b in bygraph[sid]['logical_bundle_ids']}
for bid in sorted(union):
    b=bundles[bid];p=Path(b['path']);assert sha(p)==b['sha256'];os.link(p,out/'original-bundles'/f'{bid}.unity3d')
shutil.copyfile(P/'outputs/SsOriginalCapture.apk',out/'SsOriginalCapture.apk');shutil.copyfile(P/'outputs/semantic-source.json',out/'semantic-source.json')
for name in ['device_batch.py','png_probe.py']:shutil.copyfile(F/name,out/name)
worker=out/'device_batch.py';s=worker.read_text(encoding='utf-8');assert s.count("PKG='com.tap4fun.ssoriginal'")==1;s=s.replace("PKG='com.tap4fun.ssoriginal'","PKG='com.tap4fun.ssvisibility01a1f6a7'").replace('time.monotonic()-start<360','time.monotonic()-start<900');worker.write_text(s,encoding='utf-8')
for p in (P/'Assets').rglob('*'):
    if p.is_file() and p.suffix in ('.cs','.asmdef','.xml'):
        q=out/'runtime-source'/p.relative_to(P/'Assets');q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
runs=[]
for sid in selected:
    root=roots[sid];g=bygraph[sid];env=UnityPy.load(root['source_path']);systems=[]
    for obj in env.objects:
        if obj.type.name!='ParticleSystem':continue
        t=obj.read_typetree();init=t['InitialModule'];systems.append({'length':t['lengthInSec'],'looping':t['looping'],'speed':t['simulationSpeed'],'delay':t['startDelay'],'lifetime':init['startLifetime'],'playOnAwake':t['playOnAwake']})
    milliseconds=[round(t['length']*1000) for t in systems if t['looping'] and t['speed']>0 and t['length']>0];lcm=math.lcm(*milliseconds)/1000 if milliseconds else 0
    finite=max([0]+[(t['length']+max(t['delay']['scalar'],t['delay']['minScalar'])+max(t['lifetime']['scalar'],t['lifetime']['minScalar']))/t['speed'] for t in systems if not t['looping'] and t['speed']>0])
    clip=max([0]+[c['muscle'].get('m_StopTime',0)-c['muscle'].get('m_StartTime',0) for c in g['clips']]);period=max(6,min(lcm,60),finite,clip);assert period<=180,('Original interval needs separate host',sid,period)
    seconds=6 if a.batch=='probe' else period
    rootmatches=[r for r in assets if r['name']==root['resource_key']];assert len(rootmatches)==1;rootbid=rootmatches[0]['bundle'];expected=['Assembly-CSharp::NightElement']*len(root['scripts'])
    for capture,label in [(False,'diagnostic'),(True,'cycle')]:
        cfg={'skinId':sid,'runId':sid+'-'+label,'rootBundle':catalog[rootbid]['name'],'rootPath':root['resource_key'],'bundles':[{'name':bundles[b]['name'],'file':f'{b}.unity3d','sha256':bundles[b]['sha256']} for b in g['logical_bundle_ids']],'fps':12,'width':768,'height':768,'expectedParticles':root['component_counts'].get('ParticleSystem',0),'expectedAnimators':root['component_counts'].get('Animator',0),'expectedSprites':root['component_counts'].get('SpriteRenderer',0),'expectedScripts':expected,'seconds':seconds,'padding':1.35,'capture':capture,'pixelFit':True,'cameraEuler':{'x':45,'y':45,'z':0},'nightRuntimeLoad':True,'previewScope':'original_prefab_state_no_world_override'}
        (out/'requests'/f'{sid}-{label}.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
    runs.append({'id':sid,'seconds':seconds,'source_required_interval_s':period,'source_loop_LCM_s':lcm,'finite_particle_interval_s':finite,'source_clip_max_seconds':clip,'strict_all_emitters_loop_claim':False,'original_systems':systems,'source_root':root['source_path'],'source_root_sha256':root['sha256'],'original_bundle_count':len(g['logical_bundle_ids']),'expectedScripts':expected,'previewScope':'original_prefab_state_no_world_override'})
(out/'batch.json').write_text(json.dumps({'runs':runs,'diagnostic_only':a.batch=='probe','purpose':'source-branch qualification pending; original prefab activation, original native motion, no world-state assertion'},ensure_ascii=False,indent=2),encoding='utf-8')
identity={'at':datetime.now().astimezone().isoformat(),'revision':out.name,'package':'com.tap4fun.ssvisibility01a1f6a7','sha256':sha(out/'SsOriginalCapture.apk'),'ids':selected,'source_index_version':'1.27.200.5155','source_closure':str(E/'来源证据/Night20_原对象引用闭包.json'),'source_closure_sha256':sha(E/'来源证据/Night20_原对象引用闭包.json'),'semantic_source_sha256':sha(out/'semantic-source.json'),'runtime_source_files':{str(p.relative_to(out)):sha(p) for p in (out/'runtime-source').rglob('*') if p.is_file()},'source_original_bytes_unchanged':True,'original_active_flags_unchanged':True,'host_variant_leader_approved':False,'full_Night_runtime_restored':False,'world_daynight_or_patch_equivalence_asserted':False,'build_result':build,'build_process':process,'ready':False}
(out/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(out),'ids':selected,'seconds':[r['seconds'] for r in runs],'apk_sha256':identity['sha256'],'ready':False},ensure_ascii=False))
