"""Reuse verified source assembler for the two exact owned Shader candidates."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
B=E/'批量303'
D=B/'Shader动态待核2'
D.mkdir(exist_ok=True)
raw=(B/'Shader动态待核2_取源计划.json').read_bytes()
p=D/'取源计划.json'
if p.exists():assert p.read_bytes()==raw
else:p.write_bytes(raw)
p=R/'ss_bulk_prepare_01a1f316_20261120.py'
code=p.read_text(encoding='utf-8-sig')
for old,new in [("B=E/'批量303'","B=E/'批量303/Shader动态待核2'"),("B/'原生84_取源计划.json'","B/'取源计划.json'"),("read(O/'原逻辑依赖已解包.json')['records']","read(B.parent/'全部原逻辑源.json')['records']")]:
 assert old in code,old
 code=code.replace(old,new)
assert sys.argv[1]=='assemble'
exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
