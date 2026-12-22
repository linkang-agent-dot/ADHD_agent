"""Scoped X3 maintenance runtime hooks. No source writes, desktop control, or forced kills.

Profile fixes repo/owner/sid/uid/log directory. Stop uses the server's public
GMStopServer -> StopAsync path; builds follow official startup-script projects.
"""
import argparse,datetime,json,os,re,socket,subprocess,sys,time
from pathlib import Path
import psutil
sys.path.insert(0,str(Path(__file__).parent))
from unity_bridge import Bridge
from x3_gm import send_cmds

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--profile',required=True);ap.add_argument('--phase',required=True,choices=['hold','stop','build','start','verify','restore-preferences']);a=ap.parse_args()
 p=json.loads(Path(a.profile).read_text(encoding='utf-8'));repo=Path(p['repo']).resolve();out=Path(p['log_root']).resolve();out.mkdir(exist_ok=True,parents=True)
 assert repo==Path(r'C:\x3-project') and p['sid']==3080 and p['csid']==65 and p['uid']==30978
 assert json.loads(Path(p['owner_file']).read_text(encoding='utf-8-sig'))['current_owner'] in [p['session'],p['session'][:8]]
 stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');events=[]
 def record(event,**d):
  events.append({'at':datetime.datetime.now().astimezone().isoformat(),'event':event,**d});(out/(a.phase+'-'+stamp+'.json')).write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8');print(event,json.dumps(d,ensure_ascii=False)[:900],flush=True)
 def run(argv,cwd,extra_env=None):
  logfile=out/(a.phase+'-'+stamp+'-'+str(len(events))+'.log');env=os.environ.copy();env.update(extra_env or {})
  with logfile.open('xb') as f:r=subprocess.run(argv,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT)
  record('command',argv=argv,exit=r.returncode,log=str(logfile));assert r.returncode==0,'command failed: '+str(logfile)
  return logfile
 def code(text,label,timeout=90):
  b=Bridge(port=p['bridge_port'],timeout=timeout)
  try:r=b.send({'type':'execute_code','params':{'action':'execute','code':text,'compiler':'roslyn','safety_checks':False}})
  finally:b.close()
  path=out/(label+'-'+stamp+'.json');path.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
  assert r.get('status')=='success',str(r)[:1500]
  data=r.get('result',r.get('data',{}));assert isinstance(data,dict) and data.get('success') is True,str(r)[:1500]
  record('bridge',label=label,response=str(path));return r
 def servers():
  result=[]
  for process in psutil.process_iter(['pid','name']):
   try:
    d=process.info
    if not any(x in (d.get('name') or '') for x in ['GameServer','MapServer','CenterServer']):continue
    d.update(cmdline=process.cmdline(),exe=process.exe(),cwd=process.cwd());cmd=d['cmdline'];exe=d['exe'];cwd=d['cwd']
    if not (Path(exe).is_relative_to(repo/'server') or cwd and Path(cwd).is_relative_to(repo/'server')):continue
    assert '-sid' in cmd;sid=int(cmd[cmd.index('-sid')+1]);assert sid in (p['sid'],p['csid']),'foreign local sid; stop maintenance'
    result.append(d)
   except(psutil.NoSuchProcess,psutil.AccessDenied):continue
  return result
 key='X3Maintenance.'+p['session'][:8]+'.AutoRefreshHeld'
 hold='''if(UnityEditor.EditorApplication.isPlaying||UnityEditor.EditorApplication.isCompiling||UnityEditor.EditorApplication.isUpdating)throw new System.Exception("Editor busy");
if(UnityEditor.SceneManagement.EditorSceneManager.GetActiveScene().isDirty)throw new System.Exception("Scene dirty");
if(!UnityEditor.SessionState.GetBool("KEY",false)){UnityEditor.AssetDatabase.DisallowAutoRefresh();UnityEditor.SessionState.SetBool("KEY",true);}return "OWN_REFRESH_HOLD";'''.replace('KEY',key)
 if a.phase=='hold':code(hold,'editor_hold');return
 if a.phase=='stop':
  # Stop Play first; a second read-only poll confirms it before source work.
  proof=Path(p['editor_hold_preconfirmed']) if p.get('editor_hold_preconfirmed') else None
  if proof is None or not proof.is_file() or time.time()-proof.stat().st_mtime>=900:
   code('if(UnityEditor.EditorApplication.isCompiling)throw new System.Exception("compile busy");if(UnityEditor.EditorApplication.isPlaying)UnityEditor.EditorApplication.isPlaying=false;return "STOP_PLAY_REQUESTED";','stop_play')
   time.sleep(2);code(hold,'editor_hold')
  else:
   record('reuse_own_recent_hold',proof=str(proof))
  for name,sid,nid in [('MapServer',p['sid'],p['sid']+1),('GameServer',p['sid'],p['sid']),('CenterServer',p['csid'],p['csid'])]:
   alive=[d for d in servers() if d['name'].startswith(name)]
   if not alive:record('already_stopped',project=name);continue
   t0=time.time();logdirs=[repo/'server/Resource/logs',repo/'server'/name/'bin/Debug/net8.0/logs'];prefix={'MapServer':'map-'+str(sid),'GameServer':'game-'+str(sid),'CenterServer':'center'}[name];offsets={str(f):f.stat().st_size for logdir in logdirs for f in logdir.glob(prefix+'*.log')}
   response=send_cmds(['HEngine.GameServer.Instance.GMStopServer();'],wait=15,port=23000+nid);(out/(name+'-graceful-stop-'+stamp+'.txt')).write_text(response,encoding='utf-8')
   deadline=time.time()+60
   while time.time()<deadline and any(d['name'].startswith(name) for d in servers()):time.sleep(1)
   assert not any(d['name'].startswith(name) for d in servers()),'graceful stop timed out; no forced kill'
   fresh=''
   for f in [f for logdir in logdirs for f in logdir.glob(prefix+'*.log')]:
    with f.open('rb') as stream:stream.seek(offsets.get(str(f),0));fresh+=stream.read().decode('utf-8','replace')
   # Log4net is destroyed inside StopAsync, so its final banner may be dropped.
   # Require the actual normal-stop/module-destruction chain plus process exit.
   normal_chain='stopping ...' in fresh and ('PreDestroy module' in fresh or 'Destroying module' in fresh)
   assert 'Server Stop Success' in fresh or normal_chain,'missing normal-stop chain '+name
   record('graceful_stop_verified',project=name,old_pids=[d['pid'] for d in alive],duration=time.time()-t0,final_banner='Server Stop Success' in fresh,normal_module_stop=normal_chain)
  return
 if a.phase=='build':
  assert not servers(),'stop this server set before build'
  for name in ['CenterServer.Hotfix','GameServer.Hotfix','MapServer.Hotfix']:
   run(['dotnet','build',str(repo/'server'/name/(name+'.csproj')),'--nologo','-v:minimal'],repo/'server')
  targets=[repo/'client/Assets/Res/Config/ProtoGen']+[repo/'server'/name/'bin/Debug/net8.0/Assets/Res/Config/ProtoGen' for name in ['GameServer','MapServer','CenterServer']]
  # Rollback restores original client bytes verbatim, not a re-export of missing
  # old feature TSV. Feed that verified source to the three rebuilt consumers.
  argv=['python','-X','utf8',str(Path(__file__).with_name('x3_protogen_feed_check.py')),'--export',str(targets[0]),'--feed','--backup-dir',str(out/('feed-preimages-'+stamp))]
  for t in targets:argv+=['--target',str(t)]
  run(argv,repo/'server');return
 if a.phase=='start':
  assert not servers(),'server already running; do not launch twice'
  for name,sid,nid in [('CenterServer',p['csid'],p['csid']),('GameServer',p['sid'],p['sid']),('MapServer',p['sid'],p['sid']+1)]:
   logfile=run(['python','-X','utf8',str(repo/'server/Tools/launch_local_process.py'),name,str(sid),str(nid),str(p['csid'])],repo/'server',{'X3_START_LOG_DIR':str(out/'bootstrap')})
   receipt=json.loads(logfile.read_text(encoding='utf-8').strip());stdout=Path(receipt['stdout']);deadline=time.time()+180
   while time.time()<deadline:
    data=stdout.read_text(encoding='utf-8',errors='replace') if stdout.exists() else ''
    if 'Server Start Success' in data:break
    if any(x in data for x in ['Server Start Failed','NodeID already used','Unhandled exception']):raise RuntimeError('server startup failed: '+str(stdout))
    time.sleep(2)
   else:raise RuntimeError('ready timeout: '+str(stdout))
   assert any(d['name'].startswith(name) for d in servers()),'ready banner but no live child'
   record('fresh_ready',project=name,bootstrap=receipt)
  return
 if a.phase=='restore-preferences':
  before=Path(p['editor_before']).as_posix();cs='''if(UnityEditor.EditorApplication.isPlaying||UnityEditor.EditorApplication.isCompiling)throw new System.Exception("busy");var saved=Newtonsoft.Json.Linq.JObject.Parse(System.IO.File.ReadAllText(@"PATH"));foreach(var pair in (Newtonsoft.Json.Linq.JObject)saved["prefs"]){var v=pair.Value;if(!(bool)v["exists"])UnityEngine.PlayerPrefs.DeleteKey(pair.Key);else if((string)v["kind"]=="int")UnityEngine.PlayerPrefs.SetInt(pair.Key,(int)v["value"]);else UnityEngine.PlayerPrefs.SetString(pair.Key,(string)v["value"]);}UnityEngine.PlayerPrefs.Save();UnityEditor.SceneManagement.EditorSceneManager.OpenScene((string)saved["scene"]);return "PREFERENCES_RESTORED_SCENE_REOPENED_NO_SAVE";'''.replace('PATH',before)
  code(cs,'restore_preferences');return
 if a.phase=='verify':
  assert len(servers())==3,'three live children required'
  # Balance only our own refresh hold, then use the project's blocking recompile
  # bridge. It reports completion/errors rather than just acknowledging a request.
  code('if(UnityEditor.EditorApplication.isPlaying)throw new System.Exception("Play active");if(UnityEditor.SessionState.GetBool("KEY",false)){UnityEditor.AssetDatabase.AllowAutoRefresh();UnityEditor.SessionState.SetBool("KEY",false);}return "OWN_REFRESH_RELEASED";'.replace('KEY',key),'release_refresh')
  run(['python','-X','utf8',str(repo/'.agents/skills/DebugUtils/scripts/client.py'),'--port',str(p['debug_port']),'recompile','--timeout','240'],repo)
  code('''if(UnityEditor.EditorApplication.isPlaying||UnityEditor.EditorApplication.isCompiling||UnityEditor.EditorApplication.isUpdating)throw new System.Exception("busy");var boot=UnityEngine.Object.FindObjectOfType<GameBootInstall.GameBoot>();if(boot==null||boot.gameObject.scene.isDirty)throw new System.Exception("boot scene unavailable/dirty");var f=typeof(GameBootInstall.GameBoot).GetField("gameServerID",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);f.SetValue(boot,3080);UnityEditor.EditorApplication.isPlaying=true;return "PLAY3080_MEMORY_ONLY_RETAIN_FASTLOGIN30978";''','start_login')
  deadline=time.time()+180;statefile=out/('login_state-'+stamp+'.json')
  probe='''if(!UnityEditor.EditorApplication.isPlaying)return "EDIT";if(Logic.G.Player==null)return "PENDING";var data=new{uid=Logic.G.PlayerID,sid=Logic.G.ServerID,version=GameCommon.VersionControl.MESSAGE_VERSION,md5=GameCommon.VersionControl.MESSAGE_FILE_MD5,scene=UnityEngine.SceneManagement.SceneManager.GetActiveScene().name};var json=Newtonsoft.Json.JsonConvert.SerializeObject(data);System.IO.File.WriteAllText(@"PATH",json);return json;'''.replace('PATH',statefile.as_posix())
  while time.time()<deadline:
   code(probe,'login_probe',timeout=45)
   if statefile.exists():break
   time.sleep(3)
  assert statefile.exists(),'login timeout';state=json.loads(statefile.read_text(encoding='utf-8'));assert state['uid']==p['uid'] and state['sid']==p['sid'],state
  # Require the loaded client protocol to equal the source actually rebuilt.
  version=(repo/'client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs').read_text(encoding='utf-8-sig');expected=int(re.search(r'MESSAGE_VERSION\s*=\s*(\d+)',version)[1]);md5=re.search(r'MESSAGE_FILE_MD5\s*=\s*"([^"]+)"',version)[1];assert state['version']==expected and state['md5']==md5
  record('login_verified',state=state,state_path=str(statefile));return

if __name__=='__main__':main()
