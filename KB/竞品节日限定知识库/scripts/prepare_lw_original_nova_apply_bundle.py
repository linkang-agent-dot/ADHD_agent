"""Wrap unchanged original APK serialized bytes in a host-owned loading container."""
import copy,hashlib,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
from UnityPy.streams import EndianBinaryReader
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
base=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');out=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原APKShader')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda b:hashlib.sha256(b).hexdigest()
proof=read(out/'原Shader定位.json');raw=Path(proof['serialized_file']).read_bytes();assert sha(raw)==proof['serialized_file_sha256']
shader=next(s for s in proof['original_shaders'] if s['name']=='Hidden/Nova/Particles/ApplyDistortion')
mapping=read(base/'city_root_dlc_map.json');record=next(r for r in mapping['records'] if r['id']=='10007')
template=base/'original_cdn'/record['bundles'][0]['name'];env=UnityPy.load(template.read_bytes())
bundle=next(iter(env.files.values()));ab=next(o for o in env.objects if o.type.name=='AssetBundle');sf=ab.assets_file
global_name='CAB-'+sha(raw)[:32];wrapper_name='CAB-'+sha(b'LW-owned-Nova-loader-'+raw)[:32]
tree=ab.read_typetree();ptr={'m_FileID':1,'m_PathID':int(shader['path_id'])};entry={'preloadIndex':0,'preloadSize':1,'asset':ptr}
tree.update(m_Name='lw_original_nova_apply_host_container',m_AssetBundleName='lw_original_nova_apply_host_container',m_Dependencies=[],m_PreloadTable=[ptr],m_Container=[('original/hidden_nova_apply.shader',entry)],m_MainAsset=entry)
ab.save_typetree(tree);ab.type_id=0;sf.types=[ab.serialized_type];sf.objects={ab.path_id:ab};sf.script_types=[]
external=copy.copy(sf.externals[0]);external.path='archive:/'+global_name+'/'+global_name;external.guid=bytes(16);external.type=0
sf.externals=[external];sf.name=wrapper_name
original=EndianBinaryReader(raw);original.flags=sf.flags
bundle.files={wrapper_name:sf,global_name:original};bundle.version=7;bundle.version_player='2019.4.41f1';bundle.version_engine='2019.4.41f1'
target=out/'original_nova_apply_host_container.bundle';assert not target.exists();target.write_bytes(bundle.save('lz4'))
check=UnityPy.load(target.read_bytes());native=next(o for o in check.objects if o.type.name=='Shader' and o.path_id==int(shader['path_id']))
assert sha(native.get_raw_data())==shader['object_sha256']
loaded_bundle=next(iter(check.files.values()));embedded=loaded_bundle.files[global_name]
assert embedded.reader.bytes==raw,'Whole original serialized-file payload must remain byte-identical'
result={'path':str(target),'sha256':sha(target.read_bytes()),'bytes':target.stat().st_size,'asset_path':'original/hidden_nova_apply.shader','original_shader':shader,'original_serialized_file_sha256':sha(raw),'host_metadata_only':True,'shader_bytes_unchanged':True,'native_load_verified':False,'source_proof':str(out/'原Shader定位.json'),'template_container':str(template),'scope':'New AssetBundle loading metadata only. Embedded original APK serialized file and every Shader program unchanged; native loading still pending.'}
(out/'原Shader宿主容器.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
