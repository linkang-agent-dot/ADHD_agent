import sys,time,json
from pathlib import Path
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from client import http_post
rows=[]
def call(member,typ='UnityEditor.EditorApplication',kind='call',timeout=35):
 r=http_post('http://127.0.0.1:21891/invoke',{'type':typ,'member':member,'kind':kind},timeout=timeout);rows.append({'member':member,'response':r});print(member,r,flush=True);return r
# v6 acquired one reload hold; its finally stopped at AllowAutoRefresh timeout.
# Release exactly that owned hold, even if the reply is lost in domain reload.
call('UnlockReloadAssemblies')
time.sleep(2)
call('CanReloadAssemblies',timeout=10)
call('Refresh',typ='UnityEditor.AssetDatabase')
Path(__file__).with_name('editor-v6-recovery.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
