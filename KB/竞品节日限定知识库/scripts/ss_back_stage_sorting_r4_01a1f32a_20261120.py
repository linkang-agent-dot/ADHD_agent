"""Freeze two source-exact serialized sorting-layer roots for the R4 host."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_stage_nexgen8_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={"P=E/'UnityProjectNexgenR1'":"P=E/'UnityProjectSortingR4'","O=E/'脚本8'":"O=E/'排序2'","out=E/'原生输入/ss_back_nexgen7_r1'":"out=E/'原生输入/ss_back_sorting2_r4'","原脚本闭包_仅ParticleSimple.json":"原脚本闭包_仅SortingLayer.json","len(roots)==8":"len(roots)==2","{'Kingsgroup.NexgenDragonFramework.Runtime::NexgenDragon.ParticleVisualEffect','Kingsgroup.NexgenDragonFramework.Runtime::NexgenDragon.SimpleVisualEffect'}":"{'Assembly-CSharp-firstpass::NexgenDragon.RendererSortingLayerModifier'}","if seconds>60:":"if seconds>180:","compiled R1 host60s bound":"compiled R4 host180s bound","D/'Nexgen8新宿主待运行.json'":"D/'Sorting2_R4待运行.json'","'padding':1.35,'capture':capture":"'padding':1.35,'pixelFit':True,'capture':capture"}
for old,new in changes.items():
 assert s.count(old)>=1,(old,s.count(old));s=s.replace(old,new)
anchor="runs=[];blocked=[]";assert s.count(anchor)==1;s=s.replace(anchor,"worker=out/'device_batch.py';worker_code=worker.read_text(encoding='utf-8');assert worker_code.count('time.monotonic()-start<360')==1;worker.write_text(worker_code.replace('time.monotonic()-start<360','time.monotonic()-start<900'),encoding='utf-8')\n"+anchor)
s=s.replace("ss_back_sorting2_r4'","ss_back_sorting2_r4_identity_complete'")
s=s.replace('Sorting2_R4待运行.json','Sorting2_R4身份补齐待运行.json')
old='leader08:33+08:59 own111; original Android Particle/SimpleVisualEffect method restoration, individual runtime and visual acceptance required';assert s.count(old)==1;s=s.replace(old,'leader SS assignment; current active91 excludes delegated Night20; original serialized RendererSortingLayerModifier Start/property restored in its original assembly, root-scoped constructor-state equivalence only; individual runtime and visual acceptance required')
old='current111 only; eligible original pure wrapper roots, typed Android source methods restored, no host-triggered Play added';assert s.count(old)==1;s=s.replace(old,'Current active91 only; exact two original serialized SortingLayer roots, original Start and same-object renderer layer setter restored; no source component changes, no host-triggered Play; full original interval pixel framing')
exec(compile(s,str(p),'exec'))
