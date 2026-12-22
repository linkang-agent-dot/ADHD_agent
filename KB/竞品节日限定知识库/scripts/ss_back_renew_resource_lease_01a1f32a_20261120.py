"""Reuse the existing active-own-job lease guard with a generic source-capture reason."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_renew_active_lease_01a1f32a_20261120.py')
s=p.read_text(encoding='utf-8');old='Long source121s capture still running'
assert s.count(old)==1
s=s.replace(old,'Active original-resource capture still running')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
