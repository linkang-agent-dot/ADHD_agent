"""Read original Sprite RGBA, renderer tint, materials and curve bindings; never changes source/rendering."""
import argparse,hashlib,json,sys,zlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
import numpy as np
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--path-contains',default='waixingren');a=ap.parse_args();E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'脚本8';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();logical={r['catalog']['id']:r for r in read(O/'原逻辑依赖已解包.json')['records']};graph=next(r for r in read(O/'十根原对象引用闭包.json')['records'] if r['id']==a.id);root=next(r for r in read(O/'取源计划.json')['selected_roots'] if r['id']==a.id);rows=[logical[i] for i in graph['logical_bundle_ids']];env=UnityPy.Environment();env.load_files([r['path'] for r in rows]);source=logical[root['bundle']['id']];cab=next(n['name'] for n in source['nodes'] if n['flags']&4);af=env.get_cab(cab);assert af is not None;objs=af.objects;trs={i:o.read_typetree() for i,o in objs.items() if o.type.name=='Transform'};bundle=next(o for o in objs.values() if o.type.name=='AssetBundle').read_typetree();go=next(v['asset']['m_PathID'] for k,v in bundle['m_Container'] if k==root['resource_key']);rt=next(i for i,t in trs.items() if t['m_GameObject']['m_PathID']==go);paths={}
def walk(i,path):
 t=trs[i];gid=t['m_GameObject']['m_PathID'];name=objs[gid].read_typetree()['m_Name'];p=path+'/'+name if path else name;paths[gid]=p
 for c in t['m_Children']:assert c['m_FileID']==0;walk(c['m_PathID'],p)
walk(rt,'')
def resolve(obj,ptr):
 if not ptr['m_PathID']:return None
 f=obj.assets_file
 if ptr['m_FileID']:f=env.get_cab(f.externals[ptr['m_FileID']-1].path)
 assert f is not None;return f.objects[ptr['m_PathID']]
out=E/'原Sprite颜色诊断'/a.id;out.mkdir(parents=True,exist_ok=True);records=[];materials={}
for obj in objs.values():
 if obj.type.name!='SpriteRenderer':continue
 t=obj.read_typetree();path=paths.get(t['m_GameObject']['m_PathID'],'')
 if a.path_contains not in path:continue
 sprite=resolve(obj,t['m_Sprite']);r={'renderer_path_id':str(obj.path_id),'path':path,'original_renderer_color':t.get('m_Color'),'original_sprite_ref':t['m_Sprite'],'original_enabled':t.get('m_Enabled'),'original_sorting_layer':t.get('m_SortingLayer'),'original_mask_interaction':t.get('m_MaskInteraction')}
 if sprite:
  st=sprite.read_typetree();r.update(sprite_name=st.get('m_Name'),sprite_cab=str(sprite.assets_file.name),sprite_path_id=str(sprite.path_id));image=sprite.read().image.convert('RGBA');pixels=np.asarray(image);mask=pixels[:,:,3]>32;rgb=pixels[:,:,:3][mask];p=out/(str(obj.path_id)+'_'+st['m_Name']+'.png');image.save(p);r.update(original_sprite_image=str(p),image_sha256=sha(p),image_dimensions=list(image.size),opaque_pixels=int(mask.sum()),opaque_near_black_ratio=float(np.all(rgb<8,axis=1).mean()) if len(rgb) else None,opaque_rgb_mean=rgb.mean(axis=0).tolist() if len(rgb) else None)
 for ptr in t['m_Materials']:
  m=resolve(obj,ptr)
  if not m:continue
  key=str(m.assets_file.name)+':'+str(m.path_id)
  if key not in materials:
   mt=m.read_typetree();shader=resolve(m,mt['m_Shader']);materials[key]={'name':mt['m_Name'],'tree':mt,'shader_name':shader.read_typetree().get('m_ParsedForm',{}).get('m_Name') if shader else None}
 records.append(r)
clips=[]
for c in graph['original_clips']:
 f=env.get_cab(c['cab']);obj=f.objects[int(c['path_id'])];t=obj.read_typetree();p=out/(str(obj.path_id)+'_clip.json');p.write_text(json.dumps(t,ensure_ascii=False,indent=2),encoding='utf-8');bindings=t.get('m_ClipBindingConstant',{}).get('genericBindings',[]);clips.append({'name':t['m_Name'],'tree':str(p),'tree_sha256':sha(p),'sprite_renderer_bindings':[b for b in bindings if b.get('typeID')==212],'float_curves':t.get('m_FloatCurves',[]),'original_events':t.get('m_Events',[])})
result={'id':a.id,'source_root':source['path'],'source_root_sha256':sha(Path(source['path'])),'records':records,'materials':materials,'clips':clips,'source_assets_changed':False,'original_render_output_qualification_changed':False};p=out/'原Sprite与颜色_证据.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proof':str(p),'sprites':[{k:r.get(k) for k in ['path','original_renderer_color','sprite_name','original_sprite_image','opaque_near_black_ratio','opaque_rgb_mean']} for r in records],'materials':[{'name':r['name'],'shader':r['shader_name']} for r in materials.values()]},ensure_ascii=False)[:6000])
