import tarfile
from pathlib import Path
p=Path(r'D:\gamelab_cache\la_device_presentation_20261117\source_gate')
t=tarfile.open(r'D:\gamelab_cache\last_asylum\probe_20261116\lua_src.tgz')
for m in t.getmembers():
 if m.isfile() and '/._' not in m.name and m.name.endswith(('/conditiontype.lua','/conditionmeet.lua')):
  out=p/m.name;out.parent.mkdir(parents=True,exist_ok=True);b=t.extractfile(m).read();out.write_bytes(b);lines=b.decode('utf-8','replace').splitlines();hits=[(i+1,l.strip()) for i,l in enumerate(lines) if '20103' in l or 'BuildingLevelToTargetLevel' in l];print(m.name,hits)
