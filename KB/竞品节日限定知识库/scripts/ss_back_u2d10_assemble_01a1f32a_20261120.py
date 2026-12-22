"""Resolve U2D roots with original fields retained; source inventory only, no runtime claim."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_assemble_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={"O=E/'脚本8'":"O=E/'U2D10'","J=E/'下载作业/20261120-014154-b84e4e'":"J=E/'下载作业/20261120-102247-531290'","assert len(plan['selected_roots'])==8":"assert len(plan['selected_roots'])==10","assert {s['class'] for s in a['original_attached_scripts']} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})":"assert {s['class'] for s in a['original_attached_scripts']} <= {'NightElement','U2DSpriteMesh','U2DTextMesh','RendererSortingLayerModifier','RendererSortingOrderModifier'}","原脚本闭包_仅ParticleSimple.json":"原脚本闭包_U2D仅字段待方法.json","原脚本证据/Night与排序_原调用链.json":"U2D10/原U2D字段与网格.json"}
for old,new in changes.items():
 assert s.count(old)==(2 if old=='原脚本闭包_仅ParticleSimple.json' else 1),(old,s.count(old))
 s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
