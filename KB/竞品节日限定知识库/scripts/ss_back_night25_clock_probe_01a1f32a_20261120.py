"""Read original25 controllers into a job-scoped directory; original media untouched."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_animator_probe_01a1f32a_20261120.py')
s=p.read_text(encoding='utf-8')
old="O=E/'脚本8'"
assert s.count(old)==1
s=s.replace(old,"O=E/'Night保留10闭包'")
old="dest=E/'原时钟诊断'/a.id"
assert s.count(old)==1
s=s.replace(old,"dest=E/'原时钟诊断'/a.id/a.job")
exec(compile(s,str(p),'exec'))
