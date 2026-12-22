"""Extend the source-audited S801 exact allowlist; retain V16 runtime semantics."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py')
s=p.read_text(encoding='utf-8-sig').replace('N201_1440','S801_1659').replace('v11','v17').replace('v10','v16').replace('1.1','1.7').replace('1.0','1.6').replace('bundleVersionCode=12','bundleVersionCode=18').replace('bundleVersionCode=11','bundleVersionCode=17').replace('V10','V16')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
