"""Fetch only individually bounded original world-emote bundles and inspect their actual dependencies."""
import argparse,hashlib,json,sys
import base64
from pathlib import Path
from collections import Counter
from collect_eight_game_assets import get,CACHE,ROOT
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
audit=json.loads((ROOT/'美术资产/LA_地图表情_原世界资源入口_20261119.json').read_text(encoding='utf-8'))
ap=argparse.ArgumentParser(__doc__);ap.add_argument('--all',action='store_true');args=ap.parse_args()
rows=[r for r in audit['rows'] if r['asset'].endswith('.prefab') and (Path(r['asset']).stem!='w_nanzhu' if args.all else r['asset'].endswith('/w_emo_xiliya_zan.prefab'))]
assert len(rows)==(7 if args.all else 1)
for r in rows:
    assert 0<r['size']<4*2**20
    directory='raw/bundles/'+Path(r['bundle']).parent.as_posix();digest=hashlib.sha256(directory.encode()).hexdigest()[:12]
    listing=get('last_asylum','entries','city_presentation/rawdir_'+digest+'.json',path=directory)
    entry=next(x for x in listing['items'] if x['name']==Path(r['bundle']).name)
    p=get('last_asylum','download','map_emote_original/raw_sources/'+entry['name'],parse=False,url=entry['url'])
    raw=p.read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
    info={'source':str(p),'prefab_asset':r['asset'],'prefab_root_id':r['path_id'],'sha256':hashlib.sha256(raw).hexdigest(),'objects':dict(Counter(o.type.name for o in env.objects)),'text_assets':[],'mono':[],'materials':[]}
    for o in env.objects:
        if o.type.name=='TextAsset':
            d=o.read();script=d.m_Script;info['text_assets'].append({'id':str(o.path_id),'name':d.m_Name,'data_type':type(script).__name__,'length':len(script)})
        elif o.type.name=='MonoBehaviour':
            try:t=o.read_typetree()
            except Exception as e:info['mono'].append({'id':str(o.path_id),'error':str(e)});continue
            row={'id':str(o.path_id),'name':t.get('m_Name'),'fields':list(t)}
            for k in ['skeletonDataAsset','atlasAssets','skeletonJSON','_animationName','loop','timeScale','scale','atlasFile','materials']:
                if k in t:row[k]=t[k]
            info['mono'].append(row)
        elif o.type.name=='Material':
            t=o.read_typetree();info['materials'].append({'name':t['m_Name'],'shader':t['m_Shader'],'keywords':t.get('m_ShaderKeywords'),'floats':t.get('m_SavedProperties',{}).get('m_Floats')})
    tag='zan' if Path(r['asset']).stem=='w_emo_xiliya_zan' else Path(r['asset']).stem
    out=CACHE/'last_asylum/map_emote_original'/(tag+'_dependency_inspection.json');out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    extract=out.parent/(tag+'_render_inputs');extract.mkdir(exist_ok=True);exported=[]
    for o in env.objects:
        if o.type.name=='TextAsset':
            d=o.read();content=d.m_Script.encode('utf-8','surrogateescape') if isinstance(d.m_Script,str) else d.m_Script
            assert content in o.get_raw_data(),'TextAsset byte roundtrip must match original serialized bytes'
            assert Path(d.m_Name).name==d.m_Name
            dest=extract/d.m_Name;dest.write_bytes(content);exported.append({'name':dest.name,'bytes':len(content),'sha256':hashlib.sha256(content).hexdigest(),'path_id':str(o.path_id)})
        elif o.type.name=='Texture2D':
            d=o.read();dest=extract/(d.m_Name+'.png');d.image.save(dest)
            exported.append({'name':dest.name,'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'path_id':str(o.path_id),'size':list(d.image.size)})
    info['exported']=exported;info['render_inputs']=str(extract);out.write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    name_by_id={r['id']:r['name'] for r in info['text_assets']}
    info['skeleton_file']=name_by_id[str(next(r for r in info['mono'] if 'skeletonJSON' in r)['skeletonJSON']['m_PathID'])]
    info['atlas_file']=name_by_id[str(next(r for r in info['mono'] if 'atlasFile' in r)['atlasFile']['m_PathID'])]
    out.write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    runtime=Path(r'D:\gamelab_cache\tools\spine_webgl_4.2.74/spine-webgl.js')
    package=json.loads(runtime.with_name('package-files.json').read_text(encoding='utf-8'));entry=next(f for f in package['files'] if f['path']=='/dist/iife/spine-webgl.js')
    assert 'sha256-'+base64.b64encode(hashlib.sha256(runtime.read_bytes()).digest()).decode()==entry['integrity']
    if not (extract/'spine-webgl.js').exists():(extract/'spine-webgl.js').hardlink_to(runtime)
    print(json.dumps({'prefab':Path(r['asset']).stem,'objects':info['objects'],'skeleton':info['skeleton_file'],'atlas':info['atlas_file'],'inputs':str(extract),'inspection':str(out)},ensure_ascii=False))
