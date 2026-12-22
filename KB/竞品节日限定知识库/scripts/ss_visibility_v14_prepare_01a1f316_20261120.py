"""Extend only the exact next10 ID allowlist; retain V13's original-enum and original-sorter checks."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig');s=s.replace('N201_1440','S501_1555').replace('v11','v14').replace('v10','v13').replace('1.1','1.4').replace('1.0','1.3').replace('bundleVersionCode=12','bundleVersionCode=15').replace('bundleVersionCode=11','bundleVersionCode=14').replace('V10','V13')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
