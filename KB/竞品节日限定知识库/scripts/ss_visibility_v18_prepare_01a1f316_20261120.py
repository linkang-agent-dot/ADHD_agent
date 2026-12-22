"""Extend the final nine source-audited sorting candidates; preserve V17 semantics."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py')
s=p.read_text(encoding='utf-8-sig').replace('N201_1440','S901_1704').replace('v11','v18').replace('v10','v17').replace('1.1','1.8').replace('1.0','1.7').replace('bundleVersionCode=12','bundleVersionCode=19').replace('bundleVersionCode=11','bundleVersionCode=18').replace('V10','V17').replace('len(ids)==10','1<=len(ids)<=10')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
