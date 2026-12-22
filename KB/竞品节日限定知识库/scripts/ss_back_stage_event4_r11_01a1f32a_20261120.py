"""Freeze four exact event-free original Mecanim roots for the private R11 host."""
import json
from pathlib import Path
p=Path(__file__).with_name('ss_back_stage_nexgen8_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
audit=read(E/'GameEvent4/精确引用片段事件与绑定审计.json')
ids={'29201038','29201247','29201455','29201658'}
assert isinstance(audit,dict) and {r['id'] for r in audit['records']}==ids
assert all(not c['events'] and not c['mono_bindings'] for r in audit['records'] for c in r['clips'])
fields=read(E/'原脚本证据/世界事件原字段.json')['records']
selected=[r for r in fields if r['id'] in ids and r['script']['class']=='GameEventReceiver']
assert {r['id'] for r in selected}==ids and len(selected)==5
assert all(r['serialized_tree']['_type']==0 and r['same_object_animators'] for r in selected)
changes={"P=E/'UnityProjectNexgenR1'":"P=E/'UnityProjectNightR6'","O=E/'脚本8'":"O=E/'GameEvent4'","out=E/'原生输入/ss_back_nexgen7_r1'":"out=E/'原生输入/ss_back_event4_r11'","原脚本闭包_仅ParticleSimple.json":"原脚本闭包_仅GameEventFX.json","len(roots)==8":"len(roots)==4","{'Kingsgroup.NexgenDragonFramework.Runtime::NexgenDragon.ParticleVisualEffect','Kingsgroup.NexgenDragonFramework.Runtime::NexgenDragon.SimpleVisualEffect'}":"{'Assembly-CSharp::GameEventReceiver','Assembly-CSharp::NexgenDragon.FXQualityPlayer'}","if seconds>60:":"if seconds>180:","compiled R1 host60s bound":"compiled R11 host180s bound","D/'Nexgen8新宿主待运行.json'":"D/'GameEvent4_R11待运行.json'","'seconds':seconds,'padding':1.35,'capture':capture":"'seconds':seconds if capture else 3,'padding':1.35,'pixelFit':True,'capture':capture","leader08:33+08:59 own111; original Android Particle/SimpleVisualEffect method restoration, individual runtime and visual acceptance required":"Retained91 exact event-free Mecanim source-default roots; original GameEventReceiver/FXQuality methods, no GameSkill/manual Play/external trigger, source resources unchanged. New host candidate, runtime and actual GIF review required.","current111 only; eligible original pure wrapper roots, typed Android source methods restored, no host-triggered Play added":"Retained91 four original event-free Mecanim default roots. No non-null GameSkill, external VFX handles or original ILFix patches; not full game actor equivalence."}
for old,new in changes.items():assert s.count(old)>=1,(old,s.count(old));s=s.replace(old,new)
anchor='runs=[];blocked=[]';assert s.count(anchor)==1
s=s.replace(anchor,"worker=out/'device_batch.py';shutil.copyfile(E/'原生输入/ss_back_zero5b_r10/device_batch.py',worker)\n"+anchor)
exec(compile(s,str(p),'exec'))
