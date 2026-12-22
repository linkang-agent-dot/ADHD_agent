"""All ten retained original Night roots, exact PPtr closure; unknown enum stays source data."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_night5_assemble_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');changes={"O=E/'Night字段合格5'":"O=E/'Night保留10闭包'","J=E/'下载作业/20261120-044745-be3a11'":"J=E/'下载作业/20261120-051934-75979d'","assert len(plan['selected_roots'])==5":"assert len(plan['selected_roots'])==10"}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
