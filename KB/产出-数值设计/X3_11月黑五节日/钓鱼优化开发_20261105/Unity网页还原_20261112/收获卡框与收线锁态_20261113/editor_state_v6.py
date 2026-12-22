import sys,json
from pathlib import Path
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from client import http_post
case=Path(__file__).parent
for member in ['isPlaying','isCompiling','isUpdating']:
 print(member,http_post('http://127.0.0.1:21891/invoke',{'type':'UnityEditor.EditorApplication','member':member,'kind':'get'},timeout=8),flush=True)
print('CanReload',http_post('http://127.0.0.1:21891/invoke',{'type':'UnityEditor.EditorApplication','member':'CanReloadAssemblies','kind':'call'},timeout=8),flush=True)
