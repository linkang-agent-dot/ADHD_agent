"""Prepare exact particle inventory, source shader and texture dependencies for 50016."""
import json,hashlib
from pathlib import Path
from collections import Counter
from lz_march_native_20261119 import CACHE,OUT,Source,write
def main():
 inv=json.loads((CACHE/'inventory.json').read_text(encoding='utf-8'));r=next(r for r in inv['records'] if r['id']=='50016');s=Source();rootcab=next(k for k,v in s.index.items() if v==inv['apk_member']);renderers={c['path']:c for c in r['components'] if c['type']=='ParticleSystemRenderer'};parts=[];materials={}
 for c in r['components']:
  if c['type']!='ParticleSystem' or not c['active_in_hierarchy'] or not c['data']['EmissionModule']['enabled']:continue
  renderer=renderers[c['path']]
  if not renderer['data']['m_Enabled']:continue
  refs=[]
  for ptr in renderer['data']['m_Materials']:
   mc,mo=s.resolve(rootcab,ptr);key=mc+'_'+str(mo.path_id);refs.append(key)
   if key in materials:continue
   mt=mo.read_typetree();sc,so=s.resolve(mc,mt['m_Shader']);st=so.read_typetree();textures={}
   for name,te in mt['m_SavedProperties']['m_TexEnvs']:
    if not te['m_Texture']['m_PathID']:continue
    tc,to=s.resolve(mc,te['m_Texture']);p=CACHE/'effects_source/particles/textures'/(tc+'_'+str(to.path_id)+'.png');p.parent.mkdir(parents=True,exist_ok=True)
    if not p.is_file():to.read().image.save(p)
    textures[name]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_id':str(to.path_id),'transform':te}
   materials[key]={'material':mt,'textures':textures,'shader_name':st.get('m_ParsedForm',{}).get('m_Name'),'shader_cab':sc,'shader_id':str(so.path_id)}
  t=c['data'];modules=[k for k,v in t.items() if isinstance(v,dict) and v.get('enabled')]
  parts.append({'path':c['path'],'source_id':c['id'],'source':t,'renderer':renderer,'materials':refs,'enabled_modules':modules,'shape_enabled':t['ShapeModule']['enabled'],'start_size_mode':t['InitialModule']['startSize']['minMaxState'],'lifetime_mode':t['InitialModule']['startLifetime']['minMaxState'],'speed_mode':t['InitialModule']['startSpeed']['minMaxState'],'color_mode':t['InitialModule']['startColor']['minMaxState'],'length_seconds':t['lengthInSec'],'loop':t['looping'],'emission_bursts':t['EmissionModule']['m_BurstCount']})
 payload={'id':'50016','count':len(parts),'parts':parts,'materials':materials,'source_files':s.files,'native_runtime_required':'Original PS module evaluation, billboard/mesh mode, random seeds and original GLES shader variants remain distinct from skeletal clip. Source completeness is not render completeness.'};write(CACHE/'effects_source/particles/50016.json',payload)
 print(json.dumps({'count':len(parts),'shader_names':dict(Counter(m['shader_name'] for m in materials.values())),'render_modes':dict(Counter(p['renderer']['data']['m_RenderMode'] for p in parts)),'materials':len(materials),'textures':sum(len(m['textures']) for m in materials.values()),'parts':[{k:p[k] for k in ['path','enabled_modules','shape_enabled','start_size_mode','lifetime_mode','speed_mode','color_mode','length_seconds','loop','emission_bursts']} for p in parts]},ensure_ascii=False)[:11000])
if __name__=='__main__':main()
