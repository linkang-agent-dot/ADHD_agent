"""Read-only exact catalog and cached dependency plan for claimed Visibility roots."""
import collections, hashlib, json
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7'
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120')
U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
O=U/'官方DLC_0554'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
claim=read(A/'范围与进度.json');audit=read(E/'来源证据/Night20_原序列化字段.json')
assert {r['id'] for r in audit['records']}<=set(claim['ids'])
assets=read(O/'asset_rows_GR.json');bundles=read(O/'bundle_rows_GR.json');deps=read(O/'bundle_dependencies_GR.json')
assert isinstance(assets,list) and isinstance(bundles,list) and isinstance(deps,dict)
byasset=collections.defaultdict(list)
for row in assets:byasset[row['name']].append(row)
bybundle={b['id']:b for b in bundles}
pools=[U/'官方DLC_0554/原逻辑依赖已解包.json',U/'批量303/全部原逻辑源.json',Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原根补取/原逻辑补取.json'),Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/脚本8/原逻辑依赖已解包.json')]
cached=collections.defaultdict(list);pool_proofs=[]
for p in pools:
    assert p.is_file(),p
    data=read(p);assert isinstance(data['records'],list)
    pool_proofs.append({'path':str(p),'sha256':sha(p)})
    for row in data['records']:
        if Path(row['path']).is_file():cached[row['catalog']['id']].append(row)
records=[];names=collections.Counter();union=set()
for root in audit['records']:
    scripts=root['scripts'];assert all(s['original_tree']['type']==0 for s in scripts)
    sprite_names=sorted({s['original_tree']['SpriteName'] for s in scripts if s['original_tree']['SpriteName']})
    matched=[{'requested_name':n,'index_matches':byasset[n]} for n in [root['resource_key'],*sprite_names]]
    todo=[r['bundle'] for m in matched for r in m['index_matches']];seen=set()
    while todo:
        bid=todo.pop()
        if bid in seen:continue
        assert bid in bybundle
        seen.add(bid);todo.extend(deps.get(bybundle[bid]['name'],[]))
    union.update(seen);names.update(s['original_tree']['type'] for s in scripts)
    records.append({'id':root['id'],'name':root['name'],'source_sha256':root['sha256'],'night_count':len(scripts),'night_types':dict(collections.Counter(s['original_tree']['type'] for s in scripts)),'empty_sprite_name_count':sum(not s['original_tree']['SpriteName'] for s in scripts),'sprite_name_count':len(sprite_names),'exact_asset_index_matches':matched,'missing_exact_sprite_names':[m['requested_name'] for m in matched if not m['index_matches']],'logical_bundle_ids':sorted(seen),'uncached_logical_ids':sorted(b for b in seen if b not in cached),'qualified':False,'ready':False})
report={'at':datetime.now().astimezone().isoformat(),'ids':[r['id'] for r in audit['records']],'source_assets_mutated':False,'source_pool_proofs':pool_proofs,'native_jobs':[],'qualified_count':0,'night_component_count':sum(names.values()),'night_type_counts':dict(names),'records':records,'union_logical_count':len(union),'union_logical_bytes':sum(bybundle[b]['size'] for b in union),'uncached_logical_ids':sorted(b for b in union if b not in cached),'download_not_started':True,'runtime_not_closed':['NightElement.IsRuntimeLoad assignment and scene lifecycle','PerformanceModule.IsLowLevelDevice decision','SpriteName → AssetManager.LoadAsset isSprite callback and UnLoadSprite','MapDayAndNightUtils → DayAndNightModule.IsDayTime → original Visibility Hide/Show']}
out=E/'来源证据/Night20_精确索引与缓存计划.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(A/'取源与运行时缺口.json').write_text(json.dumps({k:v for k,v in report.items() if k!='records'}|{'detailed_report':str(out),'detailed_report_sha256':sha(out),'per_root_missing_names':{r['id']:r['missing_exact_sprite_names'] for r in records}},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'night_components':report['night_component_count'],'types':report['night_type_counts'],'logical':len(union),'logical_MiB':round(report['union_logical_bytes']/2**20,3),'uncached':len(report['uncached_logical_ids']),'missing_names':sum(len(r['missing_exact_sprite_names']) for r in records),'per_root':[{'id':r['id'],'logical':len(r['logical_bundle_ids']),'uncached':len(r['uncached_logical_ids']),'missing_names':r['missing_exact_sprite_names'][:2]} for r in records],'report':str(out)},ensure_ascii=False,indent=2))
