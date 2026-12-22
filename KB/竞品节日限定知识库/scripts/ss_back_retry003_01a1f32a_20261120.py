"""Stage the failed-install original batch003 unchanged for a free-phone retry."""
import hashlib,json,os,subprocess
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
task=read(A/'SS_01a1f316/批量原生作业.json')['jobs']['003'];assert task['native_job']=='20261120-004949-589eea' and not task.get('encode_job');status=json.loads(subprocess.check_output([awm,'status',task['native_job'],'--json'],encoding='utf-8'));assert status['state']=='failed' and 'install' in status['tail']
source=U/'原生输入'/task['native_input'];dest=E/'原生输入/ss_back_retry003_v4';assert not dest.exists();ids=[r['id'] for r in read(source/'batch.json')['runs']];scope=read(D/'范围与进度.json');assert set(ids)<=set(r['id'] for r in scope['records'])
for p in source.rglob('*'):
 if p.is_file():target=dest/p.relative_to(source);target.parent.mkdir(parents=True,exist_ok=True);os.link(p,target)
assert sha(dest/'SsOriginalCapture.apk')=='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a'
assert all(sha(p)==sha(dest/p.relative_to(source)) for p in source.rglob('*') if p.is_file() and p.suffix!='.unity3d')
at=datetime.now().astimezone().isoformat();record={'at':at,'ids':ids,'failed_upstream_job':task['native_job'],'original_input':str(source),'retry_input':str(dest),'all_files_hardlinked_byte_identical':True,'owner':'01a1f32a','state':'staged_before_borrow'};(D/'原批003重试接管.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
p=A/'SS_01a1f316/分工_SS_20261120.md';text=p.read_text(encoding='utf-8');p.write_text(text+'\n## 原批003失败重试归属 '+at+'\n\n原作业20261120-004949-589eea工具安装300秒超时，无原帧。本窗01a1f32a接管相同原输入/v4 APK的换空闲设备重试及后处理；请01a1f316不重复发003。精确ID：'+','.join(ids)+'。原请求/资源/代码逐字节保留，不动旧作业。机器回执../SS_后半_01a1f32a/原批003重试接管.json。\n',encoding='utf-8')
print(json.dumps(record,ensure_ascii=False))
