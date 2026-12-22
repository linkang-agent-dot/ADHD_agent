"""Exact original light/sound clip event inventory on physical D."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_event4_exact_clip_audit_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');assert s.count("O=E/'GameEvent4'")==1;s=s.replace("O=E/'GameEvent4'","O=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/灯与声音')");exec(compile(s,str(p),'exec'))
