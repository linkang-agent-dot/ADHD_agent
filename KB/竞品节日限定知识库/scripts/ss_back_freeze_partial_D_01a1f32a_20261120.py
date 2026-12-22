"""Existing strict partial freezer on D; no light-component scope asserted."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_freeze_partial_01a1f32a_20261120.py')
s=p.read_text(encoding='utf-8')
old="exec(compile(s,str(p),'exec'))"
assert s.count(old)==1
s=s.replace(old,"old=\"E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')\";assert s.count(old)==1;s=s.replace(old,\"E=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120')\")\n"+old)
exec(compile(s,str(p),'exec'))
