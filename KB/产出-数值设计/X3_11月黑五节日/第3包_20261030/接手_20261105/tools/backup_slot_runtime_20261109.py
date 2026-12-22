"""Finish a successful-but-response-timed-out capture via the healthy HTTP bridge."""
from pathlib import Path
import sys,json,shutil,hashlib,psutil
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project')
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from _utils import http_post
def invoke(t,m,kind='get',args=None):
 payload={'type':t,'member':m,'kind':kind}
 if args is not None:payload['args']=args
 r=http_post('http://127.0.0.1:21891/invoke',payload,timeout=8);assert r.get('ok'),r;return r.get('result')
assert invoke('UnityEditor.EditorApplication','isPlaying') is False
assert invoke('UnityEditor.EditorApplication','isCompiling') is False
key='SlotV5.01a1a97c.RefreshHeld'
assert invoke('UnityEditor.SessionState','GetBool','call',[key,False]) is True,'Timed-out request did not hold refresh; do not repeat blindly'
before=D/'Editor本轮原像_私有.json';j=json.loads(before.read_text(encoding='utf-8'))
assert j['project']=='C:/x3-project/client/Assets' and j['messageVersion']==2654
backups=[]
roots=[M/'client/Library/ScriptAssemblies']+[M/'server'/name/'bin/Debug/net8.0' for name in ['GameServer','GameServer.Hotfix','CenterServer','CenterServer.Hotfix','MapServer','MapServer.Hotfix']]
for folder in roots:
 if not folder.is_dir():continue
 for f in folder.iterdir():
  if not f.is_file() or f.suffix.lower() not in ['.dll','.pdb','.json']:continue
  dest=P/'runtime_original'/f.relative_to(M);assert not dest.exists();dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
  backups.append({'path':f.relative_to(M).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
(D/'编译输出原像.json').write_text(json.dumps(backups,ensure_ascii=False,indent=2),encoding='utf-8')
processes=[]
for p in psutil.process_iter(['pid','name','exe','cmdline','cwd']):
 try:
  x=p.info
  if any(x['name'].startswith(n) for n in ['GameServer','MapServer','CenterServer']) and x['exe'] and Path(x['exe']).is_relative_to(M/'server'):processes.append(x)
 except (psutil.NoSuchProcess,psutil.AccessDenied):pass
(D/'本地服务原像.json').write_text(json.dumps(processes,ensure_ascii=False,indent=2),encoding='utf-8')
profile=json.loads((R.parents[1]/'主仓合df方案_20261104/执行_20261105_批准1358/T3_1644/runtime_profile.json').read_text(encoding='utf-8'))
profile.update(session='01a1a97c-b721-7f83-8299-f789594ce6f4',editor_before=str(before),log_root=str(D/'runtime'))
(D/'runtime_profile.json').write_text(json.dumps(profile,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'refresh_held':True,'compiled_output_files_backed_up':len(backups),'local_processes':[{'pid':p['pid'],'name':p['name']} for p in processes],'original_boot':j['boot'],'original_account_server':j['prefs']['AccountGuard_ServerId']['value'],'source_written':False},ensure_ascii=False))
