"""Add original DLC type-tree loading metadata around an unchanged APK Shader object."""
import copy,hashlib,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
base=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');out=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原APKShader')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda b:hashlib.sha256(b).hexdigest()
proof=read(out/'原Shader定位.json');raw=Path(proof['serialized_file']).read_bytes();assert sha(raw)==proof['serialized_file_sha256']
shader=next(s for s in proof['original_shaders'] if s['name']=='Hidden/Nova/Particles/ApplyDistortion');original_env=UnityPy.load(raw)
original=next(o for o in original_env.objects if o.type.name=='Shader' and o.path_id==int(shader['path_id']));shader_raw=original.get_raw_data();assert sha(shader_raw)==shader['object_sha256'] and original.read_typetree()['m_Dependencies']==[]
mapping=read(base/'city_root_dlc_map.json');record=next(r for r in mapping['records'] if r['id']=='10007')
template=base/'original_cdn'/record['bundles'][0]['name'];env=UnityPy.load(template.read_bytes());bundle=next(iter(env.files.values()));ab=next(o for o in env.objects if o.type.name=='AssetBundle');sf=ab.assets_file
shader_bundle=next(b for b in mapping['bundle_index'].values() if b['name'].startswith('gameres_main_dir_shaders2019_'))
shader_env=UnityPy.load((base/'original_cdn'/shader_bundle['name']).read_bytes());typed=next(o for o in shader_env.objects if o.type.name=='Shader');assert typed.serialized_type.node is not None
wrapper_name='CAB-'+sha(b'LW-original-shader-type-tree-loader-R2-'+shader_raw)[:32]
tree=ab.read_typetree();ptr={'m_FileID':0,'m_PathID':int(shader['path_id'])};entry={'preloadIndex':0,'preloadSize':1,'asset':ptr}
tree.update(m_Name='lw_original_nova_apply_host_container',m_AssetBundleName='lw_original_nova_apply_host_container',m_Dependencies=[],m_PreloadTable=[ptr],m_Container=[('original/hidden_nova_apply.shader',entry)],m_MainAsset=entry)
ab.save_typetree(tree);ab.type_id=0
native=copy.copy(original);native.assets_file=sf;native.type_id=1;native.serialized_type=typed.serialized_type;native.data=shader_raw
assert ab.path_id!=native.path_id
sf.types=[ab.serialized_type,typed.serialized_type];sf.objects={ab.path_id:ab,native.path_id:native};sf.script_types=[];sf.externals=[];sf.name=wrapper_name;sf.unity_version='2019.4.41f1'
bundle.files={wrapper_name:sf};bundle.version=7;bundle.version_player='5.x.x';bundle.version_engine='2019.4.41f1'
target=out/'original_nova_apply_host_container_R2.bundle';assert not target.exists();target.write_bytes(bundle.save('lz4'))
check=UnityPy.load(target.read_bytes());saved=next(o for o in check.objects if o.type.name=='Shader');assert sha(saved.get_raw_data())==shader['object_sha256']
assert saved.read_typetree()['m_ParsedForm']['m_Name']==shader['name']
result={'path':str(target),'sha256':sha(target.read_bytes()),'bytes':target.stat().st_size,'asset_path':'original/hidden_nova_apply.shader','original_shader':shader,'original_serialized_file_sha256':sha(raw),'host_metadata_only':True,'shader_bytes_unchanged':True,'native_load_verified':False,'source_proof':str(out/'原Shader定位.json'),'type_tree_source_bundle':shader_bundle['name'],'type_tree_class':48,'whole_original_serialized_file_embedded':False,'supersedes_failed_container_proof':str(out/'原Shader宿主容器.json'),'scope':'Original Shader object bytes unchanged; original 2019 DLC type tree and host AssetBundle directory permit versioned loading. R1 stripped whole-file loader failed native engine-version check and is preserved.'}
(out/'原Shader宿主容器_R2.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
