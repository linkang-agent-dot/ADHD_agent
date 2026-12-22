"""Read distortion shader inputs separately; preserve previous mesh evidence."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_mesh_shader_probe_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');changes={"targets={'NexgenDragon/Exploration/Matcap Simple','NexgenDragon/GlobalPlanarShadow'}":"targets={'SS/FX/Distort_2Layer','SS/FX/Particle','FX/PowerVFX'}","out=E/'原Shader诊断/MeshBlack_R5'":"out=E/'原Shader诊断/DistortionBlack_R5'"}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
