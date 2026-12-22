"""Version/freeze a nonvisual keep-awake host fix and upgrade immutable, unqualified capture inputs."""
import argparse,hashlib,json,os,shutil
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare','freeze','stage']);ap.add_argument('--version',required=True);ap.add_argument('--previous');ap.add_argument('--scope-input',action='append',default=[]);ap.add_argument('--input');ap.add_argument('--revision');a=ap.parse_args();assert a.version.startswith('v') and a.version[1:].isdigit()
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';D=P/'outputs'/a.version
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
from ss_scope_guard_01a1f316_20261120 import validate_ids
if a.mode=='prepare':
 assert a.previous and a.scope_input and not D.exists() and shutil.disk_usage('D:/').free>=5*2**30
 prev=read(E/'宿主源码'/(a.previous+'_冻结宿主.json'))
 for name,h in prev['source_files'].items():assert sha(P/name)==h,('Private project changed since prior freeze',name)
 ids=sorted({sid for name in a.scope_input for sid in read(E/'原生输入'/name/'input.json')['ids']});validate_ids(ids)
 f=P/'Assets/Preview/SsNativePlayer.cs';s=f.read_text(encoding='utf-8');assert all('"'+sid+'"' in s for sid in ids)
 for old,new in [('public int nightCorrectTypeCalls;','public int screenSleepTimeout;public int nightCorrectTypeCalls;'),('Application.runInBackground=true;','Screen.sleepTimeout=SleepTimeout.NeverSleep;ev.screenSleepTimeout=Screen.sleepTimeout;Application.runInBackground=true;'),('cfg=JsonUtility.FromJson<Request>(File.ReadAllText(Path.Combine(dataRoot,"request.json")));','cfg=JsonUtility.FromJson<Request>(File.ReadAllText(Path.Combine(dataRoot,"request.json")));if(ev.screenSleepTimeout!=SleepTimeout.NeverSleep)throw new Exception("Host keep-awake flag did not bind");')]:assert s.count(old)==1,old;s=s.replace(old,new)
 f.write_text(s,encoding='utf-8');f=P/'Assets/Editor/SsNativeBuild.cs';s=f.read_text(encoding='utf-8');old='outputs/'+a.previous+'/';assert s.count(old)==2;s=s.replace(old,'outputs/'+a.version+'/').replace('SsOriginalCapture_'+a.previous+'.apk','SsOriginalCapture_'+a.version+'.apk');oldversion=str((int(a.previous[1:])-10)//10+1)+'.'+str((int(a.previous[1:])-10)%10);newversion=str((int(a.version[1:])-10)//10+1)+'.'+str((int(a.version[1:])-10)%10)
 for old,new in [('bundleVersion="'+oldversion+'"','bundleVersion="'+newversion+'"'),('bundleVersionCode='+str(int(a.previous[1:])+1),'bundleVersionCode='+str(int(a.version[1:])+1))]:assert s.count(old)==1,old;s=s.replace(old,new)
 f.write_text(s,encoding='utf-8');D.mkdir();write(D/'android-prepared.json',{'runtime_version':a.version,'scope_ids':ids,'asset_free':True,'ready':False})
 launcher=E/('build_ss_host_'+a.version+'.ps1');assert not launcher.exists();launcher.write_text((E/('build_ss_host_'+a.previous+'.ps1')).read_text(encoding='utf-8-sig').replace('outputs/'+a.previous,'outputs/'+a.version),encoding='utf-8-sig')
 write(D/'semantic-source.json',{'scope_ids':ids,'parent_frozen_host':str(E/'宿主源码'/(a.previous+'_冻结宿主.json')),'scope_inputs':a.scope_input,'host_capture_max_seconds':180,'NightElement_SHA256':sha(P/'Assets/NightElement.cs'),'only_host_change':'Set app-local Screen.sleepTimeout=NeverSleep, record/check its binding, increment build version. Original resource, camera, speed, clock, source scripts and field gates unchanged. Does not unlock a device or override manual/system locks.','source_files':{str(f.relative_to(P)):sha(f) for f in (P/'Assets').rglob('*') if f.is_file() and f.suffix in ('.cs','.asmdef','.xml')},'ready':False,'full_world_Night_equivalence':False});print(json.dumps({'launcher':str(launcher),'scope_ids':ids},ensure_ascii=False))
elif a.mode=='freeze':
 build=read(D/'build-result.json');process=read(D/'android-process-result.json');sem=read(D/'semantic-source.json');assert build['result']=='Succeeded' and build['errors']==0 and process['exitCode']==0;assert sorted(read(D/'ndk-preferences-before.json'),key=lambda r:r['Name'])==sorted(read(D/'ndk-preferences-after.json'),key=lambda r:r['Name'])
 for name,h in sem['source_files'].items():assert sha(P/name)==h
 f=E/'宿主源码'/(a.version+'_冻结宿主.json');assert not f.exists();apk=D/('SsOriginalCapture_'+a.version+'.apk');write(f,{'APK':str(apk),'APK_SHA256':sha(apk),'semantic_source':str(D/'semantic-source.json'),'semantic_source_sha256':sha(D/'semantic-source.json'),'source_files':sem['source_files'],'build':build,'process':process,'NDK_restored':True,'capture_max_seconds':180,'claimed_ids':sem['scope_ids'],'NightElement_source_unchanged':sem['NightElement_SHA256'],'app_local_keep_awake':True,'full_world_Night_equivalence':False,'ready':False});print(json.dumps({'frozen':str(f),'APK_SHA256':sha(apk)},ensure_ascii=False))
else:
 assert a.input and a.revision and a.revision.replace('_','').isalnum();S=E/'原生输入'/a.input;out=E/'原生输入'/a.revision;assert S.is_dir() and not out.exists();identity=read(S/'input.json');assert sha(S/'SsOriginalCapture.apk')==identity['sha256'];f=E/'宿主源码'/(a.version+'_冻结宿主.json');frozen=read(f);ids=identity['ids'];validate_ids(ids);assert set(ids)<=set(frozen['claimed_ids']);assert not set(ids)&set(read(A/'本窗当前_范围与进度.json')['self_verified_ids']);assert sha(Path(frozen['APK']))==frozen['APK_SHA256'];out.mkdir()
 for p in S.rglob('*'):
  if not p.is_file():continue
  rel=p.relative_to(S)
  if rel.parts[0]=='runtime-source' or rel.as_posix() in ['input.json','SsOriginalCapture.apk','semantic-source.json']:continue
  q=out/rel;q.parent.mkdir(parents=True,exist_ok=True);os.link(p,q)
 shutil.copyfile(frozen['APK'],out/'SsOriginalCapture.apk');shutil.copyfile(frozen['semantic_source'],out/'semantic-source.json')
 for name,h in frozen['source_files'].items():assert sha(P/name)==h;q=out/'runtime-source'/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(P/name,q)
 closure=Path(identity['original_PPtr_closure']);assert sha(closure)==identity['original_PPtr_closure_sha256'];q=out/closure.name
 if not q.exists():shutil.copyfile(closure,q)
 identity.update(revision=out.name,host_revision=a.version,derived_from_input=str(S),derived_from_input_json_sha256=sha(S/'input.json'),parent_APK_SHA256=identity['sha256'],sha256=frozen['APK_SHA256'],frozen_host_manifest=str(f),semantic_source=str(out/'semantic-source.json'),semantic_source_sha256=sha(out/'semantic-source.json'),original_PPtr_closure=str(q),runtime_source_files={str(p.relative_to(out)):sha(p) for p in (out/'runtime-source').rglob('*') if p.is_file()},source_snapshot=[{'copy':str(p.relative_to(out)),'sha256':sha(p)} for p in (out/'runtime-source').rglob('*') if p.is_file()],host_only_keep_awake_change=True);write(out/'input.json',identity);print(json.dumps({'input':str(out),'ids':ids,'APK_SHA256':identity['sha256'],'original_requests_resources_and_speed_unchanged':True},ensure_ascii=False))
