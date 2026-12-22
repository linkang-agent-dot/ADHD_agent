"""Plan exact original sources for the two owned roots with no PS/Animator; no dynamic claim."""
from pathlib import Path
import json
p=Path(__file__).with_name('ss_extra_native2_plan_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig')
for old,new in [("['29201111','29201112']","['29201164','29201165']"),("assert r['native_only_dynamic_candidate']","assert not r['scripts'] and not r['component_counts'].get('ParticleSystem',0) and not r['component_counts'].get('Animator',0)"),('新定位原生2_取源计划.json','Shader动态待核2_取源计划.json'),('ss_extra_native2_0942','ss_shader2_1228')]:
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');j=json.loads((E/'批量303/Shader动态待核2_取源计划.json').read_text(encoding='utf-8-sig'));print(json.dumps({'pending_original_bundles':j['downloads'],'no_HTTP_request_performed':True},ensure_ascii=False))
