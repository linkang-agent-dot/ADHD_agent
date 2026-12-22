"""Freeze R3 full-interval pixel framing requests; no source resource edits."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_stage_nexgen8_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={"P=E/'UnityProjectNexgenR1'":"P=E/'UnityProjectNexgenR3'","out=E/'原生输入/ss_back_nexgen7_r1'":"out=E/'原生输入/ss_back_nexgen6_r3_pixelfit'","sid=row['id'];pr=profiles[sid]":"sid=row['id'];\n if sid not in {'29201147','29201564','29201188','29201387','29201145','29201454'}:continue\n pr=profiles[sid]","if seconds>60:":"if seconds>180:","compiled R1 host60s bound":"compiled R3 host180s bound","D/'Nexgen8新宿主待运行.json'":"D/'Nexgen6_R3取景待运行.json'","'padding':1.35,'capture':capture":"'padding':1.35,'pixelFit':True,'capture':capture"}
for old,new in changes.items():
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
anchor="runs=[];blocked=[]";assert s.count(anchor)==1;s=s.replace(anchor,"worker=out/'device_batch.py';worker_code=worker.read_text(encoding='utf-8');assert worker_code.count('time.monotonic()-start<360')==1;worker.write_text(worker_code.replace('time.monotonic()-start<360','time.monotonic()-start<900'),encoding='utf-8')\n"+anchor)
exec(compile(s,str(p),'exec'))
