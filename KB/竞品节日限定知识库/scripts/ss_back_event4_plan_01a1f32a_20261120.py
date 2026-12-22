"""Plan exact retained Mecanim/GameEvent4 roots; excludes source type1/missing-binder cases."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_plan_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
ids={'29201038','29201247','29201455','29201658'}
old="selected=[r for r in audit['records'] if {s.get('class') for s in r.get('original_attached_scripts',[])} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})];assert len(selected)==8"
new="scope=read(D/'范围与进度.json');active={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};selected=[r for r in audit['records'] if r['id'] in "+repr(ids)+"];assert len(selected)==4 and {r['id'] for r in selected}<=active"
changes={old:new,"E/'脚本8'":"E/'GameEvent4'","E/'下载输入/ss_back_script8'":"E/'下载输入/ss_back_event4'","assert len(plan['selected_ids'])==8":"assert len(plan['selected_ids'])==4","Original Android Particle/SimpleVisualEffect paths must be reconstructed from actual native methods before rendering, not empty compatibility stubs.":"Original source GameEventReceiver type0/Mecanim and original FXQuality lifecycle require source branch/clip-event audit before any capture. No dummy receiver, omitted events, manual Play or invented game skill."}
for old,new in changes.items():
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
