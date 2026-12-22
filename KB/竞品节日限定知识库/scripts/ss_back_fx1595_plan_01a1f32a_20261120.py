"""Plan retained1595 mixed original FXQuality/Particle root only."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_plan_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
old="selected=[r for r in audit['records'] if {s.get('class') for s in r.get('original_attached_scripts',[])} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})];assert len(selected)==8"
new="scope=read(D/'范围与进度.json');active={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};selected=[r for r in audit['records'] if r['id']=='29201595'];assert len(selected)==1 and '29201595' in active"
changes={old:new,"E/'脚本8'":"E/'FX1595'","E/'下载输入/ss_back_script8'":"E/'下载输入/ss_back_fx1595'","assert len(plan['selected_ids'])==8":"assert len(plan['selected_ids'])==1","Original Android Particle/SimpleVisualEffect paths must be reconstructed from actual native methods before rendering, not empty compatibility stubs.":"Mixed original FXQuality and Particle wrappers, existing R11 original methods only; exact fields and native lifecycle still require runtime validation. No manual Play or source modification."}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
