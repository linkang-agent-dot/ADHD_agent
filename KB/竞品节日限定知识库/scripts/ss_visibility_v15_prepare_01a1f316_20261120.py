"""Extend the source-audited S601 exact allowlist; retain V14 runtime semantics."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py')
s=p.read_text(encoding='utf-8-sig').replace('N201_1440','S601_1634').replace('v11','v15').replace('v10','v14').replace('1.1','1.5').replace('1.0','1.4').replace('bundleVersionCode=12','bundleVersionCode=16').replace('bundleVersionCode=11','bundleVersionCode=15').replace('V10','V14')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
