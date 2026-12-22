"""Read original1336 body material and both exact referenced Shader programs; no material edits."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_material_probe_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
old="O=E/'脚本8'";assert s.count(old)==1;s=s.replace(old,"O=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/1336外部脚本')")
old="out=E/'原材质诊断'/(a.id+'.json')";assert s.count(old)==1;s=s.replace(old,"out=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/Matcap原源诊断')/(a.id+'_'+a.node+'.json')")
old='  mats.append(info)';assert s.count(old)==1
new='''  if m:
   from UnityPy.export.ShaderConverter import export_shader
   import hashlib,re
   dest=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/Matcap原源诊断');dest.mkdir(exist_ok=True)
   info['original_saved_properties']=t.get('m_SavedProperties');info['original_shader_properties']=st.get('m_ParsedForm',{}).get('m_PropInfo')
   if s:
    target=dest/(re.sub('[^A-Za-z0-9_-]','_',info['shader_name'])+'.shader')
    if not target.exists():target.write_text(export_shader(s.read()),encoding='utf-8')
    info['shader_export']=str(target);info['shader_export_sha256']=hashlib.sha256(target.read_bytes()).hexdigest();info['shader_original_bundle']=bycab[str(s.assets_file.name).lower()]['path']
  mats.append(info)'''
s=s.replace(old,new);exec(compile(s,str(p),'exec'))
