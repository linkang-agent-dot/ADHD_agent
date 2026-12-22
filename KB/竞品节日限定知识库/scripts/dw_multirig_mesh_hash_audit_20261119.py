"""Cross-check exported skin joints against original Mesh bone hashes, no rendering or source edits."""
import re,struct,zipfile,zlib
from pathlib import Path
from dw_multirig_batch_20261119 import CACHE,DIR,OUT,REPORT,read,write,load
report=read(REPORT);cabmap=read(DIR/'original_index/cab_to_bundle.json');apk=zipfile.ZipFile(r'D:\gamelab_cache\_awm\20261117\darkwar_smoke\input\install_time_pack.apk');members={Path(n).name:n for n in apk.namelist() if not n.endswith('/')};loaded={}
def resolve(ref):
    cab=ref['cab']
    if cab not in loaded:
        name=Path(cabmap[cab]).name;paths=[DIR/'raw_source'/name,OUT/'source'/name,Path(r'D:\gamelab_cache\dw_native_20261117\bundles')/name];p=next((p for p in paths if p.is_file()),None)
        env=load(p.read_bytes() if p else apk.read(members[name]));loaded[cab]=(env,{o.path_id:o for o in env.objects})
    return loaded[cab][1][int(ref['path_id'])].read_typetree()
def base(name):return re.sub(r'\.\d{3}(?:_Rig)?$','',name.removesuffix('_Rig'))
out=[]
for record in read(OUT/'prepared.json')['records']:
    model=record['model'];source=report['records'][model]['source'];rest=read(OUT/'models'/model/'original_walk_samples.json')['rest'];tos={zlib.crc32(p.encode())&0xffffffff:p for p in rest};rows=[]
    for skin in record['skins']:
        candidate=[r for r in source['skinned_meshes'] if r['path'].rsplit('/',1)[-1]==base(skin['name'])]
        assert len(candidate)==1,(model,skin['name'],candidate)
        mesh_ref=candidate[0]['mesh'];mesh=resolve(mesh_ref);hashes=mesh.get('m_BoneNameHashes',[]);joints=skin['joint_map'];checks=[]
        for i,h in enumerate(hashes):
            actual=joints[i] if i<len(joints) else None;expected=tos.get(h);checks.append({'source_bone_index':i,'hash':str(h),'expected_path_from_source_hash':expected,'glb_joint':actual,'same_path':bool(actual and actual['original_path']==expected),'same_basename':bool(actual and expected and actual['name']==expected.rsplit('/',1)[-1])})
        expected_paths={r['expected_path_from_source_hash'] for r in checks};actual_paths={r['original_path'] for r in joints}
        rows.append({'skin':skin['index'],'skin_name':skin['name'],'source_renderer_path':candidate[0]['path'],'source_mesh_ref':mesh_ref,'source_hash_count':len(hashes),'glb_joint_count':len(joints),'missing_hash_paths':sum(r['expected_path_from_source_hash'] is None for r in checks),'same_order_path_matches':sum(r['same_path'] for r in checks),'same_order_name_matches':sum(r['same_basename'] for r in checks),'expected_missing_from_joint_map':sorted(expected_paths-actual_paths),'unexpected_joint_map_paths':sorted(actual_paths-expected_paths),'checks':checks})
    out.append({'model':model,'name':record['name'],'skins':rows});print(record['name'],[(r['skin'],r['expected_missing_from_joint_map'],r['unexpected_joint_map_paths']) for r in rows],flush=True)
apk.close();write(OUT/'mesh_bone_hash_audit.json',out)
