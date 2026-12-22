"""Stage exact original Shader candidates for a 15-second native observation, not qualification."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent
p=R/'ss_bulk_prepare_01a1f316_20261120.py'
code=p.read_text(encoding='utf-8-sig')
for old,new in [("B=E/'批量303'","B=E/'批量303/Shader动态待核2'"),("B/'原生84_取源计划.json'","B/'取源计划.json'"),("('ss_bulk_%03d_v4'%a.index)","'ss_shader2_observe_v4_1235'"),("seconds=max(6,min(loop_ms/1000,60),clips,finite)","seconds=max(15,min(loop_ms/1000,60),clips,finite)"),("leader07:54 SS303 bulk authorized; original approved v4 input reused byte-identical","leader authorized owned SS front half; two Shader candidates, 15s native observation only, no dynamic qualification")]:
 assert old in code,old
 code=code.replace(old,new)
sys.argv=[str(p),'batch','--index','1']
exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
