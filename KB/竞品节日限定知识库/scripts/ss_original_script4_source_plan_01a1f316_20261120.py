"""Plan original dependencies for four owned non-Night roots; source bodies remain unchanged."""
from pathlib import Path
p=Path(__file__).with_name('ss_extra_native2_plan_01a1f316_20261120.py');code=p.read_text(encoding='utf-8-sig')
for old,new in [("['29201111','29201112']","['29200001','29200002','29200019','29200022']"),("assert r['native_only_dynamic_candidate']","assert set(s['class'] for s in r['scripts'])<=set(['ParticleVisualEffect','SimpleVisualEffect','RendererSortingLayerRecursiveModifier'])"),("新定位原生2_取源计划.json","原脚本4_取源计划.json"),("ss_extra_native2_0942","ss_original_script4_1020"),("len(plan['selected_ids'])==2","len(plan['selected_ids'])==4")]:
 assert old in code;code=code.replace(old,new)
exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
