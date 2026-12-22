"""Assemble exact original PPtr closure for five retained Night Visibility roots."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_assemble_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={"O=E/'脚本8'":"O=E/'Night字段合格5'","J=E/'下载作业/20261120-014154-b84e4e'":"J=E/'下载作业/20261120-044745-be3a11'","assert len(plan['selected_roots'])==8":"assert len(plan['selected_roots'])==5","assert {s['class'] for s in a['original_attached_scripts']} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})":"assert {s['class'] for s in a['original_attached_scripts']} <= {'NightElement','ParticleVisualEffect','RendererSortingLayerModifier'}","原脚本闭包_仅ParticleSimple.json":"原脚本闭包_仅NightParticleSorting.json"}
for old,new in changes.items():
 assert s.count(old)>=1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
