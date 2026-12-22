"""Reuse exact Night/sorter staging for shader-motion observations; no qualification is implied."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_stage_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig');old="('effects' if a.allow_effects else 'sorting')";assert s.count(old)==1;s=s.replace(old,"('effects' if a.allow_effects else 'probe')");exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
