from pathlib import Path
import sys,json,time,shutil,hashlib,subprocess
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import x3_branch_trial as trial
from unity_bridge import Bridge
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from client import http_post
case=Path(__file__).parent;wt=Path('E:/x3p-wt-fishing-review-fixes-20261113');repo=Path('C:/x3-project');run=Path('E:/X3FishingReopen_20261113_100206')
assert json.loads((case/'build-v4/command.json').read_text(encoding='utf-8'))['exit']==0
assert trial.git(repo,'branch','--show-current').decode().strip()=='local/fishing-review-20261113_100206'
files=['client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.WebLayout.cs']
prior=json.loads((case/'overlay-receipt.json').read_text(encoding='utf-8'))
for rel in files:
 row=next((x for x in prior if x['path']==rel),None)
 expected=row['sha256'] if row else hashlib.sha256(subprocess.check_output(['git','-C',str(wt),'show','HEAD:'+rel])).hexdigest()
 assert trial.digest(repo/rel)==expected, 'Concurrent source change: '+rel
backup=case/'overlay-v4-before';assert not backup.exists()
snap=trial.read(run/'baseline/snapshot.json')
for rel in files:
 if rel not in snap['files']:
  snap['files'][rel]=trial.digest(repo/rel)
  dst=run/'baseline/original'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(repo/rel,dst)
trial.save(run/'baseline/snapshot.json',snap)
def ed(kind,member,args=None,typ='UnityEditor.EditorApplication'):
 data={'type':typ,'member':member,'kind':kind}
 if args is not None:data['args']=args
 r=http_post('http://127.0.0.1:21891/invoke',data,timeout=20);assert r.get('ok'),r
 return r.get('result')
b=Bridge(port=6401,timeout=40)
try:
 for _ in range(25):
  r=b.send({'type':'execute_code','params':{'action':'execute','safety_checks':False,'code':'var w=UI.WndMgr.GetByTypeName("UIActivityFishGame");if(w==null)return "safe";var f=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;return (!(bool)w.GetType().GetField("mFishing",f).GetValue(w)&&!(bool)w.GetType().GetField("mResultFlowActive",f).GetValue(w))?"safe":"busy";'}})
  assert r.get('result',{}).get('success'),r
  if r['result']['data']['result']=='safe':break
  time.sleep(2)
 else:raise RuntimeError('User still in fishing flow; no interruption')
finally:b.close()
held=False
try:
 if ed('get','isPlaying'):ed('set','isPlaying',[False])
 for _ in range(40):
  if not ed('get','isPlaying'):break
  time.sleep(.5)
 else:raise RuntimeError('Cannot leave Play')
 assert ed('call','CanReloadAssemblies'),'Another owner holds reload'
 ed('call','DisallowAutoRefresh',typ='UnityEditor.AssetDatabase');ed('call','LockReloadAssemblies');held=True
 receipts=[]
 for rel in files:
  dst=backup/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(repo/rel,dst)
  shutil.copy2(wt/rel,repo/rel);assert trial.digest(wt/rel)==trial.digest(repo/rel)
  receipts.append({'path':rel,'sha256':trial.digest(repo/rel),'before_sha256':trial.digest(dst)})
 (case/'overlay-v4-receipt.json').write_text(json.dumps(receipts,indent=2),encoding='utf-8')
finally:
 if held:
  ed('call','UnlockReloadAssemblies');ed('call','AllowAutoRefresh',typ='UnityEditor.AssetDatabase')
try:ed('call','Refresh',typ='UnityEditor.AssetDatabase')
except Exception as e:print('Refresh ack interrupted; verify log:',str(e)[:200])
print('APPLIED V4')
