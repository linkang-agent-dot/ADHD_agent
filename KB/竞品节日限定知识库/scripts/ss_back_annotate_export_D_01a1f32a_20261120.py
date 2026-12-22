"""Existing exact export annotations; E codec cache read only, new input on D."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_annotate_mixed_export_01a1f32a_20261120.py')
s=p.read_text(encoding='utf-8')
old="assert a.input.resolve().is_relative_to((E/'导出输入').resolve())"
assert s.count(old)==1
s=s.replace(old,"assert a.input.resolve().is_relative_to(Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/导出输入').resolve())")
exec(compile(s,str(p),'exec'))
