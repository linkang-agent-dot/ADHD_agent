"""Exact source plan for two owned, pure original type0 Visibility roots."""
from pathlib import Path
p=Path(__file__).with_name('ss_extra_native2_plan_01a1f316_20261120.py');code=p.read_text(encoding='utf-8-sig')
for old,new in [("['29201111','29201112']","['29200668','29200712']"),("assert r['native_only_dynamic_candidate']","assert r['scripts'] and all(s['class']=='NightElement' and s['source_fields']['type']==0 for s in r['scripts'])"),('新定位原生2_取源计划.json','Visibility2_取源计划.json'),('ss_extra_native2_0942','ss_visibility2_1245')]:
 assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
