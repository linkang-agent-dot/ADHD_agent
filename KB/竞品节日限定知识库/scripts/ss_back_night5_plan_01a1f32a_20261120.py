"""Keep the ten-root plan as history; only fetch the five passing Visibility-field roots."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_plan_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');ids={'29200835','29200688','29200026','29200182','29200178'}
old="selected=[r for r in audit['records'] if {s.get('class') for s in r.get('original_attached_scripts',[])} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})];assert len(selected)==8"
new="scope=read(D/'范围与进度.json');active={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};fields=read(E/'Night保留10/原Night与排序字段审计.json');passing={r['id'] for r in fields['records'] if r['Night_static_subset_fields_pass']};selected=[r for r in audit['records'] if r['id'] in "+repr(ids)+"];assert len(selected)==5 and {r['id'] for r in selected}<=active and {r['id'] for r in selected}<=passing"
changes={old:new,"E/'脚本8'":"E/'Night字段合格5'","E/'下载输入/ss_back_script8'":"E/'下载输入/ss_back_night5'","assert len(plan['selected_ids'])==8":"assert len(plan['selected_ids'])==5","Original Android Particle/SimpleVisualEffect paths must be reconstructed from actual native methods before rendering, not empty compatibility stubs.":"Five exact retained roots pass serialized Visibility type0/null fields only. Runtime requests still fail closed. Original Particle/Sorting behavior required. Does not restore world day/night or imply media acceptance."}
for old,new in changes.items():
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
