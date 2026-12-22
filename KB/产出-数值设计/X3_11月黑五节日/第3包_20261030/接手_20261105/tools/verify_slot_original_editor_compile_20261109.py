"""Wait for original source compilation; never enter Play or replace client DLLs."""
from pathlib import Path
import sys,json,time,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts');from _utils import http_post
def get(t,m):
 r=http_post('http://127.0.0.1:21891/invoke',{'type':t,'member':m,'kind':'get'},timeout=10);assert r.get('ok'),r;return r['result']
deadline=time.monotonic()+600;stable=0
while stable<2:
 try:
  busy=get('UnityEditor.EditorApplication','isCompiling') or get('UnityEditor.EditorApplication','isUpdating')
  if busy:stable=0
  else:
   assert get('UnityEditor.EditorUtility','scriptCompilationFailed') is False,'ACTUAL_COMPILE_FAILED';stable+=1
 except(OSError,AssertionError,json.JSONDecodeError) as e:
  if 'ACTUAL_COMPILE_FAILED' in str(e):raise
  stable=0
 assert time.monotonic()<deadline,'Original source compile did not settle'
 if stable<2:time.sleep(5)
assert get('UnityEditor.EditorApplication','isPlaying') is False
original=json.loads((D/'Editor本轮原像_私有.json').read_text(encoding='utf-8'))
version=get('GameCommon.VersionControl','MESSAGE_VERSION');md5=get('GameCommon.VersionControl','MESSAGE_FILE_MD5');assert version==original['messageVersion']==2654
assert md5==original['messageMd5']
out={'at':datetime.datetime.now().astimezone().isoformat(),'isPlaying':False,'isCompiling':False,'scriptCompilationFailed':False,'messageVersion':version,'messageMd5':md5,'matches_original_protocol':True,'client_DLLs_not_swapped':True}
(D/'原源码重编_实际完成.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('Original source compiled, Edit mode, loaded protocol2654 matches pre-session',flush=True)
