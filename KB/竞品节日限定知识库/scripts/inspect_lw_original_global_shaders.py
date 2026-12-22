"""Locate original built-in Nova shader in the already cached game APK; no APK download."""
import hashlib,json,sys,warnings,zipfile
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
apk=Path(r'D:\gamelab_cache\_awm\20261117\last_war_smoke\input_live\com.fun.lastwar.gp.apk');assert apk.is_file()
out=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原APKShader');out.mkdir(exist_ok=True)
with zipfile.ZipFile(apk) as z:
    parts=sorted((i for i in z.infolist() if i.filename.startswith('assets/bin/Data/globalgamemanagers.assets.split')),key=lambda i:int(i.filename.rsplit('split',1)[1]))
    raw=b''.join(z.read(i.filename) for i in parts)
p=out/'globalgamemanagers.assets'
if p.exists():assert p.read_bytes()==raw
else:p.write_bytes(raw)
env=UnityPy.load(raw);rows=[]
for obj in env.objects:
    if obj.type.name!='Shader':continue
    tree=obj.read_typetree();name=tree.get('m_ParsedForm',{}).get('m_Name') or tree.get('m_Name')
    if 'Nova' not in name:continue
    rows.append({'name':name,'path_id':str(obj.path_id),'object_sha256':hashlib.sha256(obj.get_raw_data()).hexdigest(),'source_asset_file':obj.assets_file.name,'keys':list(tree),'dependencies':tree.get('dependencies'),'non_modifiable_textures':tree.get('m_NonModifiableTextures')})
proof={'apk':str(apk),'apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'parts':[i.filename for i in parts],'serialized_file':str(p),'serialized_file_sha256':hashlib.sha256(raw).hexdigest(),'original_shaders':rows,'scope':'Read-only extraction; original Shader object bytes, no shader recompile or replacement.'}
(out/'原Shader定位.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(proof,ensure_ascii=False))
