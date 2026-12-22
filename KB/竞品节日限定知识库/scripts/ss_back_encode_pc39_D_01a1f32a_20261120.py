"""Reuse verified E wheel cache read-only while all new encoder inputs remain on D."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_encode_pc39_variant_01a1f32a_20261120.py')
s=p.read_text(encoding='utf-8')
old="assert a.source.resolve().is_relative_to((E/'导出输入').resolve()) and a.out.resolve().is_relative_to((E/'导出输入').resolve())"
assert s.count(old)==1
s=s.replace(old,"assert a.source.resolve().is_relative_to(Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/导出输入').resolve()) and a.out.resolve().is_relative_to(Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/导出输入').resolve())")
old="shutil.copytree(R/'wheels',a.out/'wheels',copy_function=os.link)"
assert s.count(old)==1
s=s.replace(old,"shutil.copytree(R/'wheels',a.out/'wheels',copy_function=shutil.copyfile)")
exec(compile(s,str(p),'exec'))
