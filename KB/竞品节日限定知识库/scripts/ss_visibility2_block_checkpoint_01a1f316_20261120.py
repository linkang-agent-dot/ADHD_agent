"""Freeze prepared V9 input and fresh worker-space block; no job submission or cleanup."""
import hashlib,json,subprocess
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';D=E/'原生输入/ss_visibility2_v9_1250';awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
w=next(w for w in json.loads(subprocess.check_output([awm,'workers','--json'],encoding='utf-8')) if w['name']=='mac13');assert w['state']=='online' and w['freeDisk']<3*2**30
device=next(d for d in json.loads(subprocess.check_output([awm,'devices','--json'],encoding='utf-8')) if d['serial']=='8URDU20430012610')
identity=read(D/'input.json');assert identity['ids']==['29200668','29200712'];assert sha(D/'SsOriginalCapture.apk')==identity['sha256']
assert read(P/'outputs/v9/build-result.json')['result']=='Succeeded' and read(P/'outputs/v9/build-result.json')['errors']==0 and read(P/'outputs/v9/android-process-result.json')['exitCode']==0
assert sorted(read(P/'outputs/v9/ndk-preferences-before.json'),key=lambda r:r['Name'])==sorted(read(P/'outputs/v9/ndk-preferences-after.json'),key=lambda r:r['Name'])
F=E/'宿主源码/v9_冻结宿主.json';assert not F.exists();write(F,{'ids':identity['ids'],'input':str(D),'input_sha256':sha(D/'input.json'),'APK':str(D/'SsOriginalCapture.apk'),'APK_SHA256':identity['sha256'],'immutable_runtime_sources':identity['runtime_source_files'],'semantic_source':identity['semantic_source'],'semantic_source_sha256':identity['semantic_source_sha256'],'build':'Succeeded/errors0/exit0','NDK_preferences_restored':True,'ready':False,'native_job':None,'scope':'Original type0 Visibility source high-detail lifecycle only; original prefab active flags retained. Full world day/night and all Night types not restored; original asset request fails.'})
N=A/'运行阻塞_VN2_1247';assert not N.exists();N.mkdir()
report={'at':datetime.now().astimezone().isoformat(),'ids':identity['ids'],'status':'blocked_before_job_submission','worker':{k:w.get(k) for k in ['name','state','freeDisk','capacity','deviceRunning','queued','lastSeen']},'minimum_worker_bytes':3*2**30,'device':{k:device.get(k) for k in ['serial','status','model','job','locked']},'worker_disk_guard_preserved':True,'job':None,'game_APK_downloaded':False,'own_tool_installed_for_this_attempt':False,'worker_files_deleted':False,'input':str(D),'input_sha256':sha(D/'input.json'),'frozen_host':str(F),'frozen_host_SHA256':sha(F),'source_closure':identity['original_PPtr_closure'],'source_closure_sha256':identity['original_PPtr_closure_sha256'],'owned_scope':173,'self_verified':46,'remaining':127,'new_A_B_C':[0,0,0],'next':'When worker>=3GiB, rerun fresh devices/workers and exact frozen VN2 input; never reclaim another job or clear other files. Read source-scope warnings and preserve original lifecycle fail-closed gates.'}
write(N/'manifest.json',report)
(N/'README.md').write_text('''# Night两根准备完成，worker空间阻塞

受众需要知道：源与宿主已可接管，但尚无真机结果，不能接库或计新增。

精确ID：29200668（原10秒区间）、29200712（原30秒区间）。完整原PPtr共24整包101.59MiB；只补3个官方小包271,855B，其余复用缓存。原type0 Visibility、原启用状态不改；V9复用对方冻结NightElement原分支字节，在本窗原V8加入精确两根allowlist/组件数量门禁、原PS/Animator/材质/排序检查。未恢复资源请求直接失败。不是完整原世界昼夜或全部Night运行环境。

独立宿主编译Succeeded、0 errors、exit0，NDK偏好前后相等。APK与全部源码冻结入口、原引用闭包和不可变输入见manifest。原V4/V7/V8已批/报审输入没有改写，新版不继承批准。

新鲜mac13磁盘不足3GiB门禁；本次无job、未装工具、未占手机、未删除文件。空间恢复后先fresh devices+workers，再用ss_visibility2_submit脚本和冻结输入提交；若已由他窗占用，选新的空闲兼容手机。原首次Shader核查job已结束并卸载归还。

当前自验46待leader、余127；Night120仍未计合格。字段审计92根符合type0字段范围、28根还要原判型，不将字段适配当成可接库证据。其他92也不在此APK的两根allowlist内。
''',encoding='utf-8')
note=A/'Night进展_1247_给协作窗.md';note.write_text('''# 本窗Night接管增量

本窗没有DayR5；日夜校准属于01a1f32a，准确入口`../SS_后半_01a1f32a/接管_续做.md`顶部。本窗不改对方工程、allowlist、在途、已批媒体或归属。

读了01a1f6a7冻结VisibilityR1语义，原NightElement字节不变复用于本窗V9。只允许自有29200668/29200712，均原type0且单Night、无其他脚本。字段审计本窗120=92 type0范围匹配+28需原判型；匹配不等于动态/运行资格。

两根原24包引用闭合，V9已编译/冻结；mac13仅约118MiB导致提交前门禁阻塞，无job/无安装。参见`运行阻塞_VN2_1247/manifest.json`。不删他人文件、不降门禁。原世界昼夜、low-level、热补状态均不冒充闭合，任何真实加载请求仍拒绝。

另29201164/29201165已补齐原图集并原生录15秒，各180帧RGB完全相同，无可辨动态；详见`原Shader动态核查2_1235/manifest.json`。不计新增，也不推广成完整客户端永久静态。
''',encoding='utf-8')
print(json.dumps({'manifest':str(N/'manifest.json'),'SHA256':sha(N/'manifest.json'),'worker_free_bytes':w['freeDisk'],'job':None,'new_A_B_C':[0,0,0]},ensure_ascii=False))
