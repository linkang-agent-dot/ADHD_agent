import json,sys,urllib.request
from pathlib import Path
root=Path(__file__).parent
jobs=[('playing',{'type':'UnityEditor.EditorApplication','member':'isPlaying','kind':'get'}),('compiling',{'type':'UnityEditor.EditorApplication','member':'isCompiling','kind':'get'}),('updating',{'type':'UnityEditor.EditorApplication','member':'isUpdating','kind':'get'}),('hold',{'type':'System.AppDomain','steps':[{'member':'CurrentDomain','kind':'get'},{'member':'GetData','kind':'call','args':['prestige_refresh_hold']}]})]
if len(sys.argv)>1 and sys.argv[1]=='release':
    owner=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json')
    assert json.loads(owner.read_text(encoding='utf-8'))['current_owner']=='01a1f1a8-9113-7120-acd3-c9bf2246cb81'
    jobs=[('unlock',{'type':'UnityEditor.EditorApplication','member':'UnlockReloadAssemblies','kind':'call'}),('allow-refresh',{'type':'UnityEditor.AssetDatabase','member':'AllowAutoRefresh','kind':'call'}),('clear-owned-hold',{'type':'System.AppDomain','steps':[{'member':'CurrentDomain','kind':'get'},{'member':'SetData','kind':'call','args':['prestige_refresh_hold',None],'argTypes':['System.String','System.Object']}]}),('refresh',{'type':'UnityEditor.AssetDatabase','member':'Refresh','kind':'call','args':[]})]
out={}
for label,payload in jobs:
    req=urllib.request.Request('http://127.0.0.1:21891/invoke',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=6) as response: value=json.load(response)
    except Exception as ex:value={'error':str(ex)}
    out[label]=value;print(label,json.dumps(value),flush=True)
(root/('native-'+('release' if len(sys.argv)>1 else 'state')+'.json')).write_text(json.dumps(out,indent=2),encoding='utf-8')
