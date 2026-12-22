import tarfile
from collect_eight_game_assets import CACHE
p=CACHE/'last_asylum/city_presentation/code'
t=tarfile.open(r'D:\gamelab_cache\last_asylum\probe_20261116\lua_src.tgz')
for m in t.getmembers():
 if not m.isfile() or '/._' in m.name:continue
 if m.name.endswith('/worldmodelutil.lua') or ('/logic/ui/' in m.name and ('skin' in m.name.lower() or 'appearance' in m.name.lower())):
  b=t.extractfile(m).read()
  if m.name.endswith('/worldmodelutil.lua') or b'SwitchModelBg' in b or b'isCityBg' in b:
   out=p/m.name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b);print(m.name,len(b))
