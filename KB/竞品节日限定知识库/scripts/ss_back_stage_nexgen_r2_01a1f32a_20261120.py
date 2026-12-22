"""Freeze R2 subset without modifying any R1 input or source asset."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_stage_nexgen8_01a1f32a_20261120.py')
s=p.read_text(encoding='utf-8')
changes={"P=E/'UnityProjectNexgenR1'":"P=E/'UnityProjectNexgenR2'","out=E/'原生输入/ss_back_nexgen7_r1'":"out=E/'原生输入/ss_back_nexgen4_r2'","sid=row['id'];pr=profiles[sid]":"sid=row['id'];\n if sid not in {'29201063','29201387','29201454','29201145'}:continue\n pr=profiles[sid]","if seconds>60:":"if seconds>180:","compiled R1 host60s bound":"compiled R2 host180s bound","D/'Nexgen8新宿主待运行.json'":"D/'Nexgen4_R2新宿主待运行.json'"}
for old,new in changes.items():
 assert s.count(old)==1,(old,s.count(old))
 s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
