"""Stage one immutable SS ten-root native run. Original reachable bundle files remain byte-identical."""
import json,sys,shutil,hashlib,math
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';P=E/'UnityProject';A=R.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
target=E/'原生输入/ss_native10_v3_0710';assert not target.exists();target.mkdir(parents=True)
assert shutil.disk_usage('D:/').free>=5*2**30
plan=read(O/'十根与依赖下载计划_原生组件10.json');graph=read(O/'十根原对象引用闭包.json');profile={r['id']:r for r in read(O/'十根原生渲染输入预检.json')['records']};logical={r['catalog']['id']:r for r in read(O/'原逻辑依赖已解包.json')['records']};roots={r['id']:r for r in plan['selected_roots']};assert graph['union_bundle_count']==88
for folder in ('original-bundles','requests','runtime-source'):(target/folder).mkdir()
for bid in graph['union_bundle_ids']:
 r=logical[bid];source=Path(r['path']);assert sha(source)==r['sha256'];shutil.copyfile(source,target/'original-bundles'/(str(bid)+'.unity3d'))
apk=P/'outputs/SsOriginalCapture.apk';assert read(P/'outputs/build-result.json')['result']=='Succeeded';shutil.copyfile(apk,target/'SsOriginalCapture.apk')
source_files=[P/'Assets/Preview/SsNativePlayer.cs',P/'Assets/Preview/SsNativePipelineAsset.cs',P/'Assets/Editor/SsNativeBuild.cs',P/'ProjectSettings/TagManager.asset',P/'Packages/manifest.json',P/'outputs/build-result.json',P/'outputs/android-process-result.json']
snapshot=[]
for f in source_files:
 dest=target/'runtime-source'/f.name;shutil.copyfile(f,dest);snapshot.append({'source':str(f),'copy':dest.relative_to(target).as_posix(),'sha256':sha(dest)})
shutil.copyfile(R/'ss_city_device_worker_01a1f316_20261120.py',target/'device_batch.py')
shutil.copyfile(Path('E:/CompetitorRender/LWHalf_01a1f316_20261120/原生输入/lw_half_01a1f316_16176_16274_retake_wide3_0221_r8/png_probe.py'),target/'png_probe.py')
runs=[]
for row in graph['records']:
 assert row['all_original_PPtrs_resolved'] and not row['unsupported_MonoBehaviour'];sid=row['id'];pr=profile[sid];loop_ms=1;finite=0
 for ps in pr['systems']:
  if ps['looping']:loop_ms=math.lcm(loop_ms,round(ps['lengthInSec']*1000))
  else:finite=max(finite,ps['lengthInSec']+max(ps['startDelay']['scalar'],ps['startDelay']['minScalar'])+max(ps['startLifetime']['scalar'],ps['startLifetime']['minScalar']))
 loop_seconds=loop_ms/1000;clip_seconds=max([0]+[(c['muscle_stop'] or 0)-(c['muscle_start'] or 0) for c in row['original_clips']]);seconds=max(6,min(loop_seconds,60),clip_seconds,finite);assert seconds<=60
 bundles=[{'name':logical[b]['catalog']['name'],'file':str(b)+'.unity3d','sha256':logical[b]['sha256']} for b in row['logical_bundle_ids']]
 for capture,label in ((False,'diagnostic'),(True,'cycle')):
  cfg={'skinId':sid,'runId':sid+'-'+label,'rootBundle':roots[sid]['bundle']['name'],'rootPath':row['resource_key'],'bundles':bundles,'fps':12,'width':768,'height':768,'expectedParticles':len(pr['systems']),'expectedAnimators':len(pr['animators']),'expectedSprites':pr['component_counts'].get('SpriteRenderer',0),'seconds':seconds,'padding':1.35,'capture':capture}
  (target/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
 runs.append({'id':sid,'seconds':seconds,'source_native_loop_duration_LCM':loop_seconds,'source_clip_max_seconds':clip_seconds,'strict_all_emitters_loop_claim':False,'original_bundle_count':len(bundles)})
authority={'at':datetime.now().astimezone().isoformat(),'leader_dispatch_time':'2026-11-20 07:10','authorization':'No downloading/installing GAME APK. Own render/probe tools may install/run on AWM idle devices; uninstall, return/register and retain receipts. SS10 first; then LW Nova21.'}
(A/'leader_0710_工具安装授权.json').write_text(json.dumps(authority,ensure_ascii=False,indent=2),encoding='utf-8')
contract={'sha256':sha(target/'SsOriginalCapture.apk'),'own_package':'com.tap4fun.ssoriginal','authority':authority,'source_snapshot':snapshot,'original_PPtr_closure':str(O/'十根原对象引用闭包.json'),'original_PPtr_closure_sha256':sha(O/'十根原对象引用闭包.json'),'original_bundles_unchanged':True,'no_game_APK':True,'qualification':False}
(target/'input.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2),encoding='utf-8');(target/'batch.json').write_text(json.dumps({'runs':runs},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'input':str(target),'APK_sha256':contract['sha256'],'source_bundles':88,'runs':runs,'game_APK_installed':False},ensure_ascii=False))
