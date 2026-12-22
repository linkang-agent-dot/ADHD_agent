"""Assemble the required source-only bundles for the four owned original script roots."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';D=B/'原脚本4';D.mkdir(exist_ok=True);p=D/'取源计划.json';raw=(B/'原脚本4_取源计划.json').read_bytes()
if p.exists():assert p.read_bytes()==raw
else:p.write_bytes(raw)
p=R/'ss_bulk_prepare_01a1f316_20261120.py';code=p.read_text(encoding='utf-8-sig')
for old,new in [("B=E/'批量303'","B=E/'批量303/原脚本4'"),("B/'原生84_取源计划.json'","B/'取源计划.json'"),("read(O/'原逻辑依赖已解包.json')['records']","read(B.parent/'全部原逻辑源.json')['records']")]:assert old in code;code=code.replace(old,new)
assert sys.argv[1]=='assemble';exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
