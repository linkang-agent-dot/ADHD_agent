"""Per-city reference audit for WOS/SS; explicit gaps never become static verdicts."""
import csv,hashlib,json
from functools import lru_cache
from datetime import datetime
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
records=json.loads((ART/'八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
@lru_cache(maxsize=None)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(p,key):
    with p.open(encoding='utf-8-sig',newline='') as f:return {r[key]:r for r in csv.DictReader(f)}
for game,project in [('WOS','wos'),('SS','State_of_Survival')]:
    group=[r for r in records if r['game']==game and r['kind']=='主城外观']
    source=Path(group[0]['source']);ts=table(source,'id' if game=='WOS' else 'InternalId')
    rows=[]
    if game=='WOS':
        skinres=Path(r'D:\gamelab_cache\art_inventory_20261117\wos_134_tables\skin_resources.csv')
        sr=table(skinres,'id');index=CACHE/project/'city_audit/assets_1.34.19.json'
        assets=json.loads(index.read_text(encoding='utf-8'))
        bundle_listing=CACHE/project/'city_audit/raw_bundles_entries.json'
        available={r['name']:r['url'] for r in json.loads(bundle_listing.read_text(encoding='utf-8'))['items'] if not r['dir']}
        sample=CACHE/project/'city_audit/source/scene_world_building_castle_dress_1_475b6deedf4183b63ecc14cd25894ee7.unity3d'
        sample_raw=sample.read_bytes();assert len(sample_raw)==60 and sample_raw.startswith(b'UnityFS')
        probe={'sample_source':str(sample),'sample_sha256':digest(sample),'actual_bytes':60,
               'logical_key':'scene_world_building_castle_dress_1.unity3d',
               'expected_index_entry':assets['scene_world_building_castle_dress_1.unity3d'],
               'conclusion':'代表原世界bundle为60字节空壳，与新版原件条目大小不符；不证明其他未取bundle也为空壳。'}
        for r in group:
            if not r.get('skin_id'):
                rows.append({'key':r['key'],'id':None,'name':r['name'],'game':game,'version':r['version'],
                    'has_dynamic':'未确定','source_lookup_complete':True,'original_prefab_scanned':False,
                    'record_origin':'公开参考条目，未绑定包内配置ID','public_reference_url':r.get('reference_url'),
                    'source_rows':r.get('source_rows',[]),
                    'gap':'公开参考外观尚未绑定skin_config.id/原包世界根，不能将宣传图动静或近似名称推为原资源动态判定。',
                    'next_step':'先把本名称/图对应到skin_config+skin_resources精确ID和版本，再审原prefab或真机同款。'})
                continue
            t=ts[r['skin_id']];res=sr.get(r['skin_id']);refs=[]
            if res:
                for field in ['module_id','module_id_l','module_id_m','module_id_ru','skin_scene_imge1','skin_scene_effect']:
                    val=res.get(field)
                    if val and val not in ['0','[]']:
                        for prefix in ['scene_world_building_','actor_dress_']:
                            logical=prefix+val.lower()+'.unity3d'
                            entry=assets.get(logical)
                            refs.append({'field':field,'value':val,'logical_asset':logical,'index_match':entry,
                                         'raw_url':available.get(Path(entry['path']).name) if entry else None})
            row={'key':r['key'],'id':r['skin_id'],'name':r['name'],'game':game,'version':r['version'],
                 'has_dynamic':'未确定','source_lookup_complete':True,'original_prefab_scanned':False,
                 'source_table':str(source),'source_table_sha256':digest(source),'configuration':t,
                 'skin_resources_source':str(skinres),'skin_resources_sha256':digest(skinres),'skin_resources_row':res,
                 'source_index':str(index),'source_index_sha256':digest(index),'exact_reference_lookups':refs,
                 'representative_source_probe':probe,
                 'gap':'默认城镇资源依熔炉/建筑等级，配置无独立世界根，需原等级显示链。' if not refs else
                        '世界资源名已逐字段匹配新版asset清单，但尚未取得可验证有效的原prefab/依赖；代表根为空壳，不能以文件名skin/anim或HasAttackAnim猜是或否。',
                 'next_step':'取得该logical_asset对应的有效原bundle或正常原客户端展示；不下载新APK、不碰MuMu/共享Unity。'}
            rows.append(row)
    else:
        index=CACHE/project/'missing_media_boundary/source_containers.json'
        c=json.loads(index.read_text(encoding='utf-8'));stems=defaultdict(list)
        for k,v in c.items():stems[Path(k).stem.lower()].append({'asset':k,**v})
        for r in group:
            t=ts[r['skin_id']];refs=[]
            for field in ['Id','Image','Model_3d','PreviewModel','ConnectArtName']:
                value=t.get(field)
                if value:refs.append({'field':field,'value':value,'exact_container_matches':stems.get(Path(value).stem.lower(),[])})
            row={'key':r['key'],'id':r['skin_id'],'name':r['name'],'game':game,'version':r['version'],
                 'has_dynamic':'未确定','source_lookup_complete':True,'original_prefab_scanned':False,
                 'source_table':str(source),'source_table_sha256':digest(source),'configuration':t,
                 'source_index':str(index),'source_index_sha256':digest(index),'exact_reference_lookups':refs,
                 'gap':'本款Model_3d/PreviewModel未配置，Id/Image等精确资源名未闭合世界显示根；不能从Model_3d为空或资源未命中推静态。',
                 'next_step':'补原客户端castle_outlook/stronghold dress显示代码及其资源映射，查明世界Prefab或序列/Spine根后再判；目录零模型不能作负证据。'}
            rows.append(row)
    OUT=ART/'主城皮肤_批次_20261119'/('WOS' if game=='WOS' else 'SS');OUT.mkdir(parents=True,exist_ok=True)
    payload={'at':datetime.now().astimezone().isoformat(),'scope':'逐款配置引用与现有原源索引缺口核查；未把索引匹配当prefab组件审查。',
             'records':rows,'stats':dict(Counter(r['has_dynamic'] for r in rows)),'shared_gallery_modified':False}
    (OUT/'batch.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'game':game,'rows':len(rows),'stats':payload['stats'],'output':str(OUT)},ensure_ascii=False))
