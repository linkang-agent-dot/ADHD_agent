import tarfile
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_display_chain_20261117/code')
with tarfile.open(r'D:\gamelab_cache\last_asylum\probe_20261116\lua_src.tgz') as t:
 for m in t.getmembers():
  if not m.isfile() or '/._' in m.name or not m.name.endswith('.lua'):continue
  scope='/scenes/worldscene/' in m.name or m.name.endswith('/mathf.lua') or m.name.endswith('/colorutil.lua')
  if not scope:continue
  b=t.extractfile(m).read()
  if (b'SetGlobal' in b and '/scenes/worldscene/' in m.name) or m.name.endswith(('/mathf.lua','/colorutil.lua')):
   p=P/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
   lines=b.decode('utf-8','replace').splitlines();print(m.name,[(i+1,s.strip()) for i,s in enumerate(lines) if 'SetGlobal' in s or 'NormalizeVector4Dir' in s or 'HexStringToColor' in s][:20])
