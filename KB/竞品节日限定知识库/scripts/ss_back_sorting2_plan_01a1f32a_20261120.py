"""Plan the two exact pure sorting-layer roots, reusing the audited source planner."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_plan_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={"in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})":"== {'RendererSortingLayerModifier'}","assert len(selected)==8":"assert len(selected)==2","E/'脚本8'":"E/'排序2'","E/'下载输入/ss_back_script8'":"E/'下载输入/ss_back_sorting2'","assert len(plan['selected_ids'])==8":"assert len(plan['selected_ids'])==2","Original Android Particle/SimpleVisualEffect paths must be reconstructed from actual native methods before rendering, not empty compatibility stubs.":"Original RendererSortingLayerModifier Start/UpdateSortingLayer/InitOnce and serialized layer fields must match original native methods. No empty stubs."}
for old,new in changes.items():
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
