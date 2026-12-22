"""Exact source-only closure for three light-data roots and one sound root."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_plan_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');old="selected=[r for r in audit['records'] if {s.get('class') for s in r.get('original_attached_scripts',[])} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})];assert len(selected)==8"
new="scope=read(D/'范围与进度.json');active={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};selected=[r for r in audit['records'] if r['id'] in {'29201233','29201327','29201328','29201386'}];assert len(selected)==4 and {r['id'] for r in selected}<=active"
changes={old:new,"E/'脚本8'":"E/'灯与声音'","E/'下载输入/ss_back_script8'":"E/'下载输入/ss_back_light_sound'","assert len(plan['selected_ids'])==8":"assert len(plan['selected_ids'])==4","Original Android Particle/SimpleVisualEffect paths must be reconstructed from actual native methods before rendering, not empty compatibility stubs.":"Original light-data constructor/deserialization and sound event lifecycle must be reconstructed; source-only preparation, no empty shim, no source state change or qualification claim."}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
