"""Bound the remaining LA static-candidate gap using original material fields, no editor."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
ROOT=Path(__file__).resolve().parent.parent
P=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
audit=json.loads((ROOT/'美术资产/LA_主城动态组件证据_20261119.json').read_text(encoding='utf-8'))
row=next(r for r in audit['rows'] if 'build_pifu_nvxing_world.prefab' in r['asset_path'])
source=Path(row['local_source']);raw=source.read_bytes()
env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS') else raw)
material=next(o for o in env.objects if o.type.name=='Material')
data=material.read_typetree();externals=[x.path.rsplit('/',1)[-1].lower() for x in material.assets_file.externals]
shader_cab=externals[data['m_Shader']['m_FileID']-1]
meta=json.loads((P/'original_index/bundles_meta.json').read_text(encoding='utf-8'))
shader_bundle=next(b for b,v in meta.items() if shader_cab in [c.lower() for c in v['cabs']])
shader_path=P/'restore_pack/bundles'/shader_bundle
shader_summary={'cab':shader_cab,'bundle':shader_bundle,'path_id':str(data['m_Shader']['m_PathID']),'local_source':str(shader_path),'cached':shader_path.is_file()}
if shader_path.is_file():
    b=shader_path.read_bytes();se=UnityPy.load(b[8:] if b.startswith(b'UnityRawUnityFS') else b)
    so=next(o for o in se.objects if o.path_id==data['m_Shader']['m_PathID'] and o.assets_file.name.rsplit('/',1)[-1].lower()==shader_cab)
    tree=so.read_typetree();shader_summary.update(name=tree.get('m_ParsedForm',{}).get('m_Name'),platforms=tree.get('platforms'),source_sha256=hashlib.sha256(b).hexdigest())
floats=dict(data['m_SavedProperties']['m_Floats']);textures=dict(data['m_SavedProperties']['m_TexEnvs'])
result={'skin_id':'1001','name':'女性专属','has_dynamic':'未确定','world_root':row['asset_path'],'component_counts':row['component_counts'],'material':data,'shader':shader_summary,'source':str(source),'source_sha256':hashlib.sha256(raw).hexdigest(),'observations':{'root_common_dynamic_component_count':0,'animation_texture_pointer':textures['_tex_ani']['m_Texture'],'saved_wind_wave_flag':floats['_WIND_WAVE'],'saved_wet_flag':floats['_WET'],'saved_snow_flag':floats['_SNOW']},'scope':'本根仅Transform/MeshFilter/MeshRenderer，材质_tex_ani为空、风/水波等开关为0；这些是静态候选证据。尚未完整核原Shader各变体和运行时PropertyBlock，不据isAnimated=false或零命中直接判为无动态。未启动Unity、未新渲染或制GIF。'}
out=ROOT/'美术资产/LA_女性专属_材质动态待定_20261119.json'
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'shader':shader_summary,'has_dynamic':result['has_dynamic']},ensure_ascii=False))
