"""Reuse approved original native source pipeline for exact new roots 29201111/29201112."""
import sys,json
from pathlib import Path
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';D=B/'新原生2';D.mkdir(exist_ok=True);p=D/'取源计划.json';plan=(B/'新定位原生2_取源计划.json').read_bytes()
if p.exists():assert p.read_bytes()==plan
else:p.write_bytes(plan)
code=(R/'ss_bulk_prepare_01a1f316_20261120.py').read_text(encoding='utf-8-sig')
for old,new in [("B=E/'批量303'","B=E/'批量303/新原生2'"),("B/'原生84_取源计划.json'","B/'取源计划.json'"),("read(O/'原逻辑依赖已解包.json')['records']","read(B.parent/'全部原逻辑源.json')['records']"),("('ss_bulk_%03d_v4'%a.index)","'ss_bulk_010_v4'")]:
 assert old in code;code=code.replace(old,new)
sys.argv[0]=str(R/'ss_bulk_prepare_01a1f316_20261120.py');exec(compile(code,sys.argv[0],'exec'),{'__file__':sys.argv[0],'__name__':'__main__'})
