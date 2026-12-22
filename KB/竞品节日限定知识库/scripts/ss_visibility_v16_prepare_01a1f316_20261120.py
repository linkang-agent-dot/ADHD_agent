"""Extend the source-audited S701 exact allowlist; retain V15 runtime semantics."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py')
s=p.read_text(encoding='utf-8-sig').replace('N201_1440','S701_1655').replace('v11','v16').replace('v10','v15').replace('1.1','1.6').replace('1.0','1.5').replace('bundleVersionCode=12','bundleVersionCode=17').replace('bundleVersionCode=11','bundleVersionCode=16').replace('V10','V15')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
