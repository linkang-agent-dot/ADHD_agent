"""Exact source closure on D; light/sound semantics remain separate from inventory."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_assemble_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={"O=E/'脚本8'":"O=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/灯与声音')","J=E/'下载作业/20261120-014154-b84e4e'":"J=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/下载作业/20261120-111857-4cd5aa')","assert len(plan['selected_roots'])==8":"assert len(plan['selected_roots'])==4","assert {s['class'] for s in a['original_attached_scripts']} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})":"assert {s['class'] for s in a['original_attached_scripts']} <= {'UniversalAdditionalLightData','PlaySoundHelper','ParticleVisualEffect'}","原脚本闭包_仅ParticleSimple.json":"原脚本闭包_灯与声音待方法.json","str(E/'原脚本证据/Night与排序_原调用链.json')":"str(O/'原组件字段.json')"}
for old,new in changes.items():assert s.count(old)==(2 if old=='原脚本闭包_仅ParticleSimple.json' else 1),(old,s.count(old));s=s.replace(old,new)
s=s.replace('from pathlib import Path','from pathlib import Path\nimport shutil',1)
assert s.count('os.link(source,target)')==1
s=s.replace('os.link(source,target)','(os.link(source,target) if source.drive.lower()==target.drive.lower() else shutil.copyfile(source,target))')
exec(compile(s,str(p),'exec'))
