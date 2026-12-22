"""Apply the same source-audited allowlist-only host extension to the remaining eight pure roots."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig');s=s.replace('N201_1440','N301_1454').replace('v11','v12').replace('v10','v11').replace('len(ids)==10','len(ids)==8').replace('1.1','1.2').replace('1.0','1.1').replace('bundleVersionCode=12','bundleVersionCode=13').replace('bundleVersionCode=11','bundleVersionCode=12')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
