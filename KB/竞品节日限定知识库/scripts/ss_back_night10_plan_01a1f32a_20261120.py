"""Exact ten retained Night/Particle/Sorting roots; planning does not qualify rendering."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_plan_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
ids={'29200835','29200688','29200086','29200025','29200182','29200178','29200087','29200026','29200044','29200045'}
old="selected=[r for r in audit['records'] if {s.get('class') for s in r.get('original_attached_scripts',[])} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})];assert len(selected)==8"
new="scope=read(D/'范围与进度.json');active={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};selected=[r for r in audit['records'] if r['id'] in "+repr(ids)+"];assert len(selected)==10 and {r['id'] for r in selected}<=active"
changes={old:new,"E/'脚本8'":"E/'Night保留10'","E/'下载输入/ss_back_script8'":"E/'下载输入/ss_back_night10'","assert len(plan['selected_ids'])==8":"assert len(plan['selected_ids'])==10","Original Android Particle/SimpleVisualEffect paths must be reconstructed from actual native methods before rendering, not empty compatibility stubs.":"Audit serialized Night Visibility null/type0 first. Reuse immutable VisibilityR1 only after exact field/assembly and asset-request gates. Additional original Particle/Sorting semantics remain strict. No world day/night recreation or invented stubs."}
for old,new in changes.items():
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
