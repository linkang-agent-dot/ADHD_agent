import json
from pathlib import Path
p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118/evidence/datain_permissions.json');j=json.loads(p.read_text(encoding='utf-8-sig'));print('games',j.get('games'));print('asset_tables',[x for x in j.get('tables',[]) if 'asset' in x or 'user_login' in x])
r=json.loads(Path(r'C:\Users\linkang\.claude\skills\igame-skill\igame-routes.json').read_text(encoding='utf-8'))
def walk(x):
 if isinstance(x,dict):
  if 'path' in x and any(k in str(x.get('path')) for k in ['game_info','ticket/all/page']):print(json.dumps(x,ensure_ascii=False))
  for k,v in x.items():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(r)
