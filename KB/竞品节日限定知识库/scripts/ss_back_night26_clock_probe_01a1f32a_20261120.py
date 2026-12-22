"""Read Santa's original controller, including authored transitions; no replay changes."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_animator_probe_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');old="O=E/'脚本8'";assert s.count(old)==1;s=s.replace(old,"O=E/'Night字段合格5'");exec(compile(s,str(p),'exec'))
