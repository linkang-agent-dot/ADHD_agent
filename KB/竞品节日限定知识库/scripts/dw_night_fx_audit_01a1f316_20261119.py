"""Inspect original independent meshes and actual particle emission inputs."""
import json
from pathlib import Path
from dw_single_rig_batch_20261119 import OUT,CACHE,ROOT,read_json,load_bundle
D=Path(r'D:\gamelab_cache\dw_night_01a1f316_20261119');D.mkdir(exist_ok=True)
routes=read_json(OUT/'four_transform/fx_cpu_20261119/source_routes.json')['rows'];summary=[]
for r in routes:
 nodes=[]
 for n in r['routes']:
  mats=[]
  for m in n.get('materials',[]):
   props=m['data']['m_SavedProperties'];floats=dict(props['m_Floats'])
   mats.append({'name':m['data']['m_Name'],'shader':m.get('shader',{}).get('name'),'keywords':m['data']['m_ValidKeywords'],'textures':[{'name':t.get('name'),'property':t.get('property'),'gap':t.get('gap')} for t in m.get('texture_sources',[])],'relevant_floats':{k:v for k,v in floats.items() if any(t.lower() in k.lower() for t in ['blend','alpha','speed','custom','UV'])}})
  nodes.append({'name':n['name'],'path':n['path'],'vertices':len(n.get('mesh',{}).get('vertices',[])),'ancestor_PS':[a['name'] for a in n['ancestor_chain'] if any(c['type']=='ParticleSystem' for c in a['components'])],'ancestor_animations':[c for a in n['ancestor_chain'] for c in a['components'] if c['type']=='Animation'],'materials':mats})
 summary.append({'model':r['model'],'nodes':nodes})
inv=read_json(OUT/'inventory.json');parts=[]
for r in inv['rows']:
 ps=[]
 for c in r['motion_components']:
  if c['type']!='ParticleSystem':continue
  t=c['data'];i=t['InitialModule'];em=t['EmissionModule']
  ps.append({'name':c['game_object'],'id':c['id'],'playOnAwake':t.get('playOnAwake'),'emission_enabled':em['enabled'],'rate':em['rateOverTime'],'distance_rate':em['rateOverDistance'],'bursts':em.get('m_Bursts'),'start_lifetime':i['startLifetime'],'start_size':i['startSize'],'start_color':i['startColor'],'enabled_modules':[k for k,v in t.items() if isinstance(v,dict) and v.get('enabled')]})
 if ps:parts.append({'model':r['model'],'name':r['name'],'particles':ps})
result={'mesh_routes':summary,'particle_inputs':parts,'scope':'Source inputs only; no negative/static conclusion from module flags alone'}
(D/'fx_mesh_and_emission_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'mesh_routes':summary,'particle_brief':[{'model':r['model'],'nodes':[{'name':p['name'],'play':p['playOnAwake'],'emit':p['emission_enabled'],'rate_mode':p['rate']['minMaxState'],'rate':p['rate']['scalar'],'bursts':len(p['bursts'] or []),'modules':p['enabled_modules']} for p in r['particles']]} for r in parts if r['model']=='WorldTroopSkin_Huochetou'],'out':str(D/'fx_mesh_and_emission_audit.json')},ensure_ascii=False)[:9500])
