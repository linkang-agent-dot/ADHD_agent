"""Inspect an exact original material, texture references and Shader properties without edits."""
import argparse,hashlib,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--material',required=True);args=ap.parse_args()
base=Path('D:/gamelab_cache/last_war/city_dlc_20261119');mapping=json.loads((base/'city_root_dlc_map.json').read_text(encoding='utf-8'));record=next(r for r in mapping['records'] if r['id']==args.id);index=mapping['bundle_index'];todo=[b['id'] for b in record['bundles']];seen=set()
while todo:
    bid=todo.pop()
    if bid in seen:continue
    seen.add(bid);todo.extend(index[str(bid)]['dependencies'])
files=[base/'original_cdn'/index[str(bid)]['name'] for bid in seen];assert all(p.is_file() for p in files)
env=UnityPy.load(*[str(p) for p in files]);assets={o.assets_file.name.casefold():o.assets_file for o in env.objects}
def resolve(origin,ptr):
    if not ptr['m_PathID']:return None
    af=origin.assets_file
    if ptr['m_FileID']:af=assets[af.externals[ptr['m_FileID']-1].path.replace('\\','/').split('/')[-1].casefold()]
    return af.objects[ptr['m_PathID']]
matches=[o for o in env.objects if o.type.name=='Material' and o.read_typetree()['m_Name']==args.material];assert len(matches)==1,len(matches)
mat=matches[0];tree=mat.read_typetree();shader=resolve(mat,tree['m_Shader']);st=shader.read_typetree();out=base/'night/original_material_audits'/args.id/args.material;out.mkdir(parents=True,exist_ok=False);textures=[]
for key,value in tree['m_SavedProperties']['m_TexEnvs']:
    texture=resolve(mat,value['m_Texture'])
    if texture is None:textures.append({'property':key,'source_null':True});continue
    data=texture.read();target=out/(key+'.png');data.image.save(target)
    textures.append({'property':key,'name':data.m_Name,'type':texture.type.name,'path_id':str(texture.path_id),'path':str(target),'png_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'source_scale':value['m_Scale'],'source_offset':value['m_Offset']})
value={'id':args.id,'material':tree,'material_path_id':str(mat.path_id),'material_asset_file':mat.assets_file.name,'shader_name':st.get('m_ParsedForm',{}).get('m_Name'),'shader_properties':st.get('m_ParsedForm',{}).get('m_PropInfo'),'textures':textures,'source_files':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
(out/'source.json').write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'output':str(out/'source.json'),'textures':textures,'colors':tree['m_SavedProperties']['m_Colors'],'floats':tree['m_SavedProperties']['m_Floats']},ensure_ascii=False))
