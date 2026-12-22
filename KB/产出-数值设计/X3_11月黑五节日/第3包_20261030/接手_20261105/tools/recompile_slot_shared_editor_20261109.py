"""Release exactly our refresh hold and request a real compile on the existing Editor."""
from pathlib import Path
import json,sys,subprocess,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
assert (D/'共享源码接入_续完回执.json').is_file()
report=D/'Unity实际编译.json';assert not report.exists()
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from _utils import http_post
events=[]
def invoke(t,m,kind='get',args=None):
 p={'type':t,'member':m,'kind':kind}
 if args is not None:p['args']=args
 r=http_post('http://127.0.0.1:21891/invoke',p,timeout=12)
 events.append({'type':t,'member':m,'result':r});(D/'刷新释放_操作日志.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 assert r.get('ok'),r;return r.get('result')
assert invoke('UnityEngine.Application','dataPath')=='C:/x3-project/client/Assets'
assert invoke('UnityEditor.EditorApplication','isPlaying') is False
key='SlotV5.01a1a97c.RefreshHeld'
assert invoke('UnityEditor.SessionState','GetBool','call',[key,False]) is True
invoke('UnityEditor.AssetDatabase','AllowAutoRefresh','call')
invoke('UnityEditor.SessionState','SetBool','call',[key,False])
cmd=[sys.executable,'-X','utf8','C:/x3-project/.agents/skills/DebugUtils/scripts/client.py','--port','21891','recompile','--timeout','240']
with (D/'Unity实际编译.log').open('wb') as stream:p=subprocess.run(cmd,cwd='C:/x3-project/client',stdout=stream,stderr=subprocess.STDOUT)
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'command':cmd,'exit':p.returncode,'shared_actual_compilation':True,'runtime_accepted':False}
report.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('UNITY_ACTUAL_RECOMPILE',p.returncode,flush=True)
raise SystemExit(p.returncode)
