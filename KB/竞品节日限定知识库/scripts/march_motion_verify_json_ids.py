"""Strictly reload delivery JSON and preserve Unity int64 identifiers as decimal strings."""
import hashlib,json
from pathlib import Path
from collect_eight_game_assets import CACHE,ROOT
BASE=CACHE/'dark_war_survival/march_motion/blender'
OUT=CACHE/'dark_war_survival/march_motion/diagnostic_gifs'
KB=ROOT/'美术资产/行军动作还原'
MODELS=['WorldTroopSkin_Dva02','WorldTroopSkin_Jingche']
LIMIT=(1<<53)-1
def strict(path):
    def reject(value):raise ValueError('Non-JSON numeric constant: '+value)
    return json.loads(path.read_text(encoding='utf-8'),parse_constant=reject)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def check(value,path='$'):
    if isinstance(value,dict):
        for key,item in value.items():check(item,path+'.'+key)
    elif isinstance(value,list):
        for i,item in enumerate(value):check(item,path+f'[{i}]')
    elif isinstance(value,(int,float)) and not isinstance(value,bool):
        assert abs(value)<=LIMIT,('Unsafe JS number in delivery JSON',path,value)
def main():
    files=[OUT/'diagnostic_motion_manifest.json',KB/'动作资源与验证.json']
    files.extend(BASE/m/name for m in MODELS for name in ['original_walk_samples.json','playback_evidence.json','pivot_fixed_visible_framing.json'])
    for file in files:check(strict(file))
    manifest=strict(KB/'动作资源与验证.json')
    # Preserve native Unity typetree dumps byte-for-byte. Their curve slopes may
    # contain Infinity; they are Python-readable source evidence, not web JSON.
    raw_prefab=json.loads((CACHE/'march_prefab_original_components.json').read_text(encoding='utf-8'))
    raw_motion=json.loads((CACHE/'march_original_motion_dependencies.json').read_text(encoding='utf-8'))
    results=[]
    for item in manifest['records']:
        prefab=next(r for r in raw_prefab['models'] if r['key']==item['key'])
        bundle=next(r for r in raw_motion if r['bundle']==item['source_clip_bundle'])
        clip=next(r for r in bundle['objects'] if r['type']=='AnimationClip' and r['data']['m_Name']==item['source_clip'])
        assert isinstance(item['source_clip_id'],str) and item['source_clip_id']==str(clip['id'])
        assert isinstance(item['source_prefab_root_path_id'],str) and item['source_prefab_root_path_id']==str(prefab['root_id'])
        assert item['source_prefab_bundle_sha256']==sha(Path(raw_prefab['local_bundle']))
        assert item['source_clip_bundle_sha256']==sha(Path(bundle['path']))
        assert item['gif_sha256']==sha(Path(item['gif_path']))
        results.append({'key':item['key'],'source_clip_id':item['source_clip_id'],'source_prefab_root_path_id':item['source_prefab_root_path_id'],'id_types':'decimal strings','exactly_matches_original_python_integer':True,'source_binary_hashes_match':True,'gif_hash_matches':True})
    report={'strict_json_reload':'PASS','unsafe_js_numeric_values':0,'checked_json_files':[str(p) for p in files],'records':results,'raw_source_format':'Immutable Unity typetree evidence may contain native Infinity; only normalized delivery JSON is browser-safe','raw_source_json_sha256':{str(p):sha(p) for p in [CACHE/'march_prefab_original_components.json',CACHE/'march_original_motion_dependencies.json']}}
    (KB/'JSON精度与一致性校验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps({'strict_json_reload':'PASS','files':len(files),'records':results},ensure_ascii=False))
if __name__=='__main__':main()
