from pathlib import Path
import tarfile
P=Path(r'D:\gamelab_cache\la_display_chain_20261117/code')
with tarfile.open(r'D:\gamelab_cache\last_asylum\probe_20261116\lua_src.tgz') as t:
 m=t.getmember('lua/luascript/logic/map/worldmapenum.lua');p=P/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read());print(p)
