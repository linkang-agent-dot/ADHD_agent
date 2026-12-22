"""Reuse the exact original mesh-slot reader for964; separate immutable evidence."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_nullmesh_source_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');old="{'29201292','29201053'}";assert s.count(old)==1;s=s.replace(old,"{'29200964'}");s=s.replace('SS两根原网格空材质槽_只读证据.json','SS964原影子空材质槽_只读证据.json');exec(compile(s,str(p),'exec'))
