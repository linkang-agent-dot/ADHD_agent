from pathlib import Path
import sys,json,time,shutil,hashlib,subprocess
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import x3_branch_trial as trial
from unity_bridge import Bridge
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from client import http_post
case=Path(__file__).parent;wt=Path('E:/x3p-wt-fishing-review-fixes-20261113');repo=Path('C:/x3-project');run=Path('E:/X3FishingReopen_20261113_100206')
build=json.loads((case/'build-v7/command.json').read_text(encoding='utf-8'));assert build['exit']==0
assert trial.git(repo,'branch','--show-current').decode().strip()=='local/fishing-review-20261113_100206'
prior={}
for name in ['overlay-receipt.json','overlay-v2-receipt.json','overlay-v3-receipt.json','overlay-v4-receipt.json','overlay-v6-receipt.json']:
 for row in json.loads((case/name).read_text(encoding='utf-8')):prior[row['path']]=row['sha256']
files=[]
for value in json.loads((case/'inspection.json').read_text(encoding='utf-8'))['targets']:
 p=Path(value)
 if not p.is_relative_to(wt) or not p.is_file():continue
 rel=p.relative_to(wt).as_posix()
 assert build['targets_sha256'][str(p)]==trial.digest(p),'Source changed since offline compile: '+rel
 if trial.digest(repo/rel)==trial.digest(p):continue
 assert 'Crafting' not in rel,'External fubox files excluded'
 if not (repo/rel).exists():
  assert not trial.git(repo,'ls-files','--',rel).strip(),'Tracked source unexpectedly absent: '+rel
 elif rel in prior:assert trial.digest(repo/rel)==prior[rel], 'Concurrent source change: '+rel
 elif (case/'media-before-v6'/rel).is_file():assert trial.digest(repo/rel)==trial.digest(case/'media-before-v6'/rel),rel
 else:
  base=trial.git(wt,'show','HEAD:'+rel)
  assert (repo/rel).read_bytes().replace(b'\r\n',b'\n')==base.replace(b'\r\n',b'\n'),'New file main baseline differs: '+rel
 files.append({'path':rel,'expected':trial.digest(repo/rel),'candidate':trial.digest(p)})
assert files
(case/'overlay-v7-plan.json').write_text(json.dumps(files,ensure_ascii=False,indent=2),encoding='utf-8')
print('PLAN',len(files),'files',flush=True)

def ed(kind,member,args=None,typ='UnityEditor.EditorApplication',timeout=20):
 data={'type':typ,'member':member,'kind':kind}
 if args is not None:data['args']=args
 r=http_post('http://127.0.0.1:21891/invoke',data,timeout=timeout);assert r.get('ok'),r
 return r.get('result')
b=Bridge(port=6401,timeout=40)
try:
 for _ in range(25):
  r=b.send({'type':'execute_code','params':{'action':'execute','safety_checks':False,'code':'var w=UI.WndMgr.GetByTypeName("UIActivityFishGame");if(w==null)return "safe";var f=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;return (!(bool)w.GetType().GetField("mFishing",f).GetValue(w)&&!(bool)w.GetType().GetField("mResultFlowActive",f).GetValue(w))?"safe":"busy";'}})
  assert r.get('result',{}).get('success'),r
  if r['result']['data']['result']=='safe':break
  time.sleep(2)
 else:raise RuntimeError('User still in fishing/reward flow; no interruption')
finally:b.close()
backup=case/'overlay-v7-before';assert not backup.exists()
snap=trial.read(run/'baseline/snapshot.json')
for row in files:
 rel=row['path'];assert trial.digest(repo/rel)==row['expected'],rel
 if rel not in snap['files']:
  snap['files'][rel]=trial.digest(repo/rel)
  if (repo/rel).is_file():
   dst=run/'baseline/original'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(repo/rel,dst)
trial.save(run/'baseline/snapshot.json',snap)
held=False;refresh_held=False
try:
 if ed('get','isPlaying'):ed('set','isPlaying',[False])
 for _ in range(40):
  if not ed('get','isPlaying'):break
  time.sleep(.5)
 else:raise RuntimeError('Cannot leave Play')
 assert ed('call','CanReloadAssemblies'),'Another owner holds reload'
 ed('call','DisallowAutoRefresh',typ='UnityEditor.AssetDatabase');refresh_held=True
 ed('call','LockReloadAssemblies');held=True
 receipts=[]
 for row in files:
  rel=row['path'];assert trial.digest(repo/rel)==row['expected'],'Changed while stopping: '+rel
  dst=backup/rel;dst.parent.mkdir(parents=True,exist_ok=True)
  if (repo/rel).is_file():shutil.copy2(repo/rel,dst)
  (repo/rel).parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(wt/rel,repo/rel);assert trial.digest(wt/rel)==trial.digest(repo/rel)
  receipts.append({'path':rel,'sha256':trial.digest(repo/rel),'before_sha256':trial.digest(dst)})
 (case/'overlay-v7-receipt.json').write_text(json.dumps(receipts,indent=2),encoding='utf-8')
finally:
 if refresh_held:
  try:ed('call','AllowAutoRefresh',typ='UnityEditor.AssetDatabase',timeout=35)
  except Exception as e:print('AllowAutoRefresh ack unavailable; still release owned reload hold:',str(e)[:160],flush=True)
 if held:
  try:ed('call','UnlockReloadAssemblies')
  except Exception as e:print('Unlock ack interrupted by reload; verify CanReloadAssemblies:',str(e)[:160],flush=True)
try:ed('call','Refresh',typ='UnityEditor.AssetDatabase')
except Exception as e:print('Refresh ack interrupted; verify native state:',str(e)[:160],flush=True)
print('APPLIED V7',len(files),flush=True)
