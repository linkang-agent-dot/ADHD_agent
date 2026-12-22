"""Exact1595 reachable clip callbacks/bindings; do not generalize whole-bundle events."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_event4_exact_clip_audit_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');old="O=E/'GameEvent4'";assert s.count(old)==1;s=s.replace(old,"O=E/'FX1595'");assert not Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/FX1595/精确引用片段事件与绑定审计.json').exists();exec(compile(s,str(p),'exec'))
