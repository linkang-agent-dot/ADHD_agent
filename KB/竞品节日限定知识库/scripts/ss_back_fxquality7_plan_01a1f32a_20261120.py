"""Plan retained pureFXQuality7 from exact official world keys; no media qualification."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_plan_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
ids={'29200920','29200921','29201317','29201373','29201456','29201544','29201549'}
old="selected=[r for r in audit['records'] if {s.get('class') for s in r.get('original_attached_scripts',[])} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})];assert len(selected)==8"
new="scope=read(D/'范围与进度.json');active={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};selected=[r for r in audit['records'] if r['id'] in "+repr(ids)+"];assert len(selected)==7 and {r['id'] for r in selected}<=active"
changes={old:new,"E/'脚本8'":"E/'FXQuality7'","E/'下载输入/ss_back_script8'":"E/'下载输入/ss_back_fxquality7'","assert len(plan['selected_ids'])==8":"assert len(plan['selected_ids'])==7","Original Android Particle/SimpleVisualEffect paths must be reconstructed from actual native methods before rendering, not empty compatibility stubs.":"Original FXQuality lifecycle and authored LOD arrays must be restored from native ARM64. No game quality/module default is invented; neutral resource host manager lifecycle must be explicit and measured."}
for old,new in changes.items():
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
