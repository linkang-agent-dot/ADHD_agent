"""Extend eight exact claimed effect/Night roots; preserve V18 original runtime code."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py')
s=p.read_text(encoding='utf-8-sig').replace('N201_1440','F1001_1748').replace('v11','v19').replace('v10','v18').replace('1.1','1.9').replace('1.0','1.8').replace('bundleVersionCode=12','bundleVersionCode=20').replace('bundleVersionCode=11','bundleVersionCode=19').replace('V10','V18').replace('len(ids)==10','1<=len(ids)<=10')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
