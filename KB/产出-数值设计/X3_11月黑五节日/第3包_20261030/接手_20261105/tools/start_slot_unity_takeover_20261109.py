"""Record explicit user handoff and read the sole live Editor; never applies source."""
from pathlib import Path
import sys,json,datetime,hashlib,subprocess,os
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';D.mkdir(exist_ok=True)
sid='01a1a97c-b721-7f83-8299-f789594ce6f4'
owner=R.parents[1]/'海妖拼图_20261030/共享Unity_20261102.json'
assert owner.is_file(),owner
old=owner.read_bytes();save=D/'共享owner_交回前原像.json';assert not save.exists();save.write_bytes(old)
state=json.loads(old.decode('utf-8-sig'))
state.update(at=datetime.datetime.now().astimezone().isoformat(),current_owner=sid,state='slot_v5_runtime_takeover',
             authority='2026-11-09用户：你可以用unity了，干活！；承接上一轮已列明的受控源码/协议接入、重编译、实机录屏范围。',
             recording=False,bridge_open=True)
state.setdefault('history',[]).append({'at':state['at'],'owner':sid,'action':'用户直接交回Unity，重新取本轮原像，旧owner快照只保留不覆盖'})
owner.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from _utils import http_post
base='http://127.0.0.1:21891'
queries=[('project','UnityEngine.Application','dataPath'),('play','UnityEditor.EditorApplication','isPlaying'),
         ('compiling','UnityEditor.EditorApplication','isCompiling'),('player','Logic.G','PlayerID')]
result={k:http_post(base+'/invoke',{'type':typ,'member':member,'kind':'get'},timeout=10) for k,typ,member in queries}
assert result['project'].get('result','').replace('\\','/').lower()=='c:/x3-project/client/assets'
assert result['compiling'].get('result') is False
(D/'接手运行状态.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'}
raw=subprocess.check_output(['git','-C','C:/x3-project','status','--porcelain=v1','-uall','-z'],env=env)
entries=[x for x in raw.split(b'\0') if x]
(D/'现场status.z').write_bytes(raw)
(D/'现场摘要.json').write_text(json.dumps({'status_entries':len(entries),'status_sha256':hashlib.sha256(raw).hexdigest(),
  'owner_original_sha256':hashlib.sha256(old).hexdigest(),'shared_code_written':False,'source_candidate_tree':'82caa0c2d8b50956a3e1b45bbdd2e3c3a56df2e1'},indent=2),encoding='utf-8')
cp=Path('C:/ADHD_agent/CodexMemory/CLAUDE_REVIEW_CHECKPOINT.md');s=cp.read_text(encoding='utf-8')
import re
s=re.sub(r'^last_reviewed_utc:.*$', 'last_reviewed_utc: '+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),s,count=1,flags=re.M)
cp.write_text(s+'\n2026-11-09 slot Unity takeover: reviewed changed project_case_board; no new slot decision adopted. Current user handoff overrides stale shared owner; fresh baseline required.\n',encoding='utf-8')
print(json.dumps({'evidence':str(D),'status_entries':len(entries),'runtime':result,'shared_code_written':False},ensure_ascii=False))
