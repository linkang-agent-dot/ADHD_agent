"""Read-only resolve original renderer/material/texture pointers; no shader or resource changes."""
import sys,json,hashlib
from pathlib import Path
from datetime import datetime
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
import numpy as np
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
logical=read(E/'批量303/前段Visibility10/全部原逻辑源.json')['records'];cabmap={n['name'].lower():r for r in logical for n in r.get('nodes',[]) if n['name'].lower().startswith('cab-')}
files={};loaded=[];missing=[];textures={}
def load(path):
 env=UnityPy.load(str(path));loaded.append(env)
 for o in env.objects:files[o.assets_file.name.lower()]=o.assets_file
 return env
def resolve(sf,ptr):
 if not ptr['m_PathID']:return None
 if ptr['m_FileID']:
  name=sf.externals[ptr['m_FileID']-1].path.rsplit('/',1)[-1].lower()
  if name not in files:
   r=cabmap.get(name)
   if not r:missing.append({'CAB':name,'path_id':str(ptr['m_PathID'])});return None
   p=Path(r['path']);assert p.is_file() and sha(p)==r['sha256'];load(p)
  sf=files[name]
 return sf.objects.get(ptr['m_PathID'])
def pairs(value):return value.items() if isinstance(value,dict) else value
def texprobe(obj):
 key=(obj.assets_file.name,str(obj.path_id))
 if key in textures:return textures[key]
 t=obj.read();r={'type':obj.type.name,'name':getattr(t,'m_Name',''),'path_id':str(obj.path_id),'CAB':obj.assets_file.name}
 if obj.type.name=='Texture2D':
  try:
   im=np.asarray(t.image.convert('RGBA'));pink=(im[:,:,0]==255)&(im[:,:,1]==0)&(im[:,:,2]==255);r.update(size=[int(im.shape[1]),int(im.shape[0])],exact_magenta_RGB=int(pink.sum()),exact_magenta_visible_alpha=int((pink&(im[:,:,3]>0)).sum()))
  except Exception as e:r['image_decode_error']=str(e)
 textures[key]=r;return r
scope=read(D/'原始交接证据快照.json');rows=[]
for r in scope['records']:
 if r['id'] not in ['29200526','29200597','29201669','29200494','29200713','29200940']:continue
 p=Path(r['source_file']);assert sha(p)==r['source_sha256'];env=load(p);materials={};colors=[];nulls=[]
 for o in env.objects:
  if o.type.name not in ['SpriteRenderer','MeshRenderer','SkinnedMeshRenderer','ParticleSystemRenderer']:continue
  t=o.read_typetree()
  if 'm_Color' in t:colors.append({'renderer':str(o.path_id),'color':t['m_Color']})
  for slot,ptr in enumerate(t.get('m_Materials',[])):
   if not ptr['m_PathID']:nulls.append({'renderer':str(o.path_id),'type':o.type.name,'slot':slot});continue
   mat=resolve(o.assets_file,ptr)
   if mat is None:continue
   key=(mat.assets_file.name,str(mat.path_id))
   if key in materials:continue
   mt=mat.read_typetree();shader=resolve(mat.assets_file,mt['m_Shader']);st=shader.read_typetree() if shader else {};props=mt.get('m_SavedProperties',{});tex=[]
   for name,value in pairs(props.get('m_TexEnvs',[])):
    tp=value['m_Texture'];obj=resolve(mat.assets_file,tp)
    if obj:tex.append({'property':name,**texprobe(obj)})
   materials[key]={'name':mt['m_Name'],'CAB':mat.assets_file.name,'path_id':str(mat.path_id),'shader_PPtr':mt['m_Shader'],'shader_name':st.get('m_ParsedForm',{}).get('m_Name',st.get('m_Name')),'colors':list(pairs(props.get('m_Colors',[]))),'textures':tex}
 rows.append({'id':r['id'],'source':str(p),'source_sha256':r['source_sha256'],'source_null_slots':nulls,'renderer_colors':colors,'materials':list(materials.values())})
out=D/'只读准备/原材质_外部CAB与原像素.json';out.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'read_only_original_sources_unchanged':True,'records':rows,'unresolved_CABs':missing},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'evidence':str(out),'sha256':sha(out),'unresolved':len(missing),'summary':[{'id':r['id'],'materials':len(r['materials']),'null_slots':len(r['source_null_slots']),'shaders':sorted({str(m['shader_name']) for m in r['materials']}),'source_visible_magenta_textures':sum(t.get('exact_magenta_visible_alpha',0)>0 for m in r['materials'] for t in m['textures'])} for r in rows]},ensure_ascii=False))
