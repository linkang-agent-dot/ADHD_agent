"""Trace native tire trails and particle host dependencies; never invent a world trajectory."""
import json,hashlib,zipfile
from pathlib import Path
from lz_march_native_20261119 import CACHE,OUT,APK,Source,write
def main():
 d=json.loads((CACHE/'inventory.json').read_text(encoding='utf-8'));s=Source();rootcab=next(k for k,v in s.index.items() if v==d['apk_member']);materials={};rows=[]
 for r in d['records']:
  if r['s4_deferred']:continue
  ts={t['path']:t for t in r['transforms']};trails=[]
  for co in r['components']:
   if co['type']!='TrailRenderer' or not co['active_in_hierarchy'] or not co['data']['m_Enabled']:continue
   t=co['data'];refs=[]
   for ptr in t['m_Materials']:
    mc,mo=s.resolve(rootcab,ptr);key=mc+'_'+str(mo.path_id);refs.append(key)
    if key not in materials:
     mt=mo.read_typetree();sc,so=s.resolve(mc,mt['m_Shader']);st=so.read_typetree();texs={}
     for name,te in mt['m_SavedProperties']['m_TexEnvs']:
      if not te['m_Texture']['m_PathID']:continue
      tc,to=s.resolve(mc,te['m_Texture']);p=CACHE/'effects_source/textures'/(tc+'_'+str(to.path_id)+'.png');p.parent.mkdir(parents=True,exist_ok=True)
      if not p.is_file():to.read().image.save(p)
      texs[name]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_id':str(to.path_id),'transform':te}
     materials[key]={'material':mt,'textures':texs,'shader_name':st.get('m_ParsedForm',{}).get('m_Name'),'shader_id':str(so.path_id),'shader_cab':sc}
   trail={'path':co['path'],'id':co['id'],'source':t,'materials':refs,'transform_chain':[ts['/'.join(co['path'].split('/')[:i])]['data'] for i in range(1,len(co['path'].split('/'))+1)]}
   trails.append(trail)
  if trails:rows.append({'id':r['id'],'name':r['name'],'model':r['model'],'trails':trails})
 extra=[]
 with zipfile.ZipFile(APK) as z:
  for n in z.namelist():
   if any(k in n.lower() for k in ['lua','script','hotfix','datatable']):extra.append({'member':n,'bytes':z.getinfo(n).file_size})
 payload={'rows':rows,'materials':materials,'source_files':s.files,'code_candidate_members':extra,'status':'Original source exists; TrailRenderer generates geometry from runtime world-space history. Exact host speed/path required before supplemental render; a static original run root alone has no trail geometry.'}
 write(CACHE/'effects_source/trails.json',payload)
 print(json.dumps({'models':len(rows),'materials':[{k:m[k] for k in ['shader_name','material','textures']} for m in materials.values()],'code_members':extra[:30]},ensure_ascii=False)[:10000])
 r=next(r for r in d['records'] if r['id']=='50016');ps=[c for c in r['components'] if c['type']=='ParticleSystem' and c['active_in_hierarchy'] and c['data'].get('EmissionModule',{}).get('enabled')]
 print('FIRST_PS',json.dumps(ps[:1],ensure_ascii=False)[:8500])
if __name__=='__main__':main()
