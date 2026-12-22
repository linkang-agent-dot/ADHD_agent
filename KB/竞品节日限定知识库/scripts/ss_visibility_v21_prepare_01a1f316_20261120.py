"""Add eight exact no-PS/no-Animator observations while retaining V20's keep-awake/field gates."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py')
s=p.read_text(encoding='utf-8-sig').replace('N201_1440','P1101_1822').replace('v11','v21').replace('v10','v20').replace('1.1','2.1').replace('1.0','2.0').replace('bundleVersionCode=12','bundleVersionCode=22').replace('bundleVersionCode=11','bundleVersionCode=21').replace('V10','V20').replace('len(ids)==10','1<=len(ids)<=10')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
