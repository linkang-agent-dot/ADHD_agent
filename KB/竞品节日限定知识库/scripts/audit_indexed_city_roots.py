"""City source adapter for Last War/Top Force. Missing advanced roots never use loading placeholders.
Positive original components suffice; no negative/static inference from catalog absence.
"""
import argparse,csv,hashlib,json,sys
from collections import Counter,defaultdict
from pathlib import Path
from datetime import datetime
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from collect_eight_game_assets import get,CACHE,ROOT
ap=argparse.ArgumentParser();ap.add_argument('game',choices=['last_war','Top-Force']);args=ap.parse_args()
project=args.game;game={'last_war':'Last War','Top-Force':'Top Force'}[project]
base=CACHE/project/'city_audit'
containers_path=base/'containers.json';meta_path=base/'bundles_meta.json'
c=json.loads(containers_path.read_text(encoding='utf-8'));meta=json.loads(meta_path.read_text(encoding='utf-8'))
listing=json.loads((base/'source_entries.json').read_text(encoding='utf-8'))
urls={r['name']:r['url'] for r in listing['items'] if not r['dir']}
by_stem=defaultdict(list)
for k,v in c.items():
    if k.lower().endswith('.prefab'):by_stem[Path(k).stem.lower()].append((k,v))
records=[r for r in json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records'] if r['game']==game and r['kind']=='主城外观']
table=Path(records[0]['source'])
with table.open(encoding='utf-8-sig',newline='') as f:tables={r.get('id',r.get('ID')):r for r in csv.DictReader(f)}
loaded={};rows=[]
for r in records:
    t=tables[r['skin_id']]
    if project=='last_war':
        field=next((f for f in ['model_world_advanced','model_world_new','model_world'] if t[f]),None)
        selected=[(field,t[field])] if field else []
    else:selected=[(k,t[k]) for k in ['Model','ModelWorld'] if t[k] and t[k]!='0']
    row={'key':r['key'],'id':r['skin_id'],'name':r['name'],'game':game,'version':r['version'],
         'source_table':str(table),'configuration':t,'selected_original_roots':selected,
         'has_dynamic':'未确定','dynamic_evidence':[],'root_audits':[],'missing_roots':[]}
    placeholder=project=='last_war' and ('制作中' in r['name'] or '礼盒' in r['name'])
    for field,model in selected:
        targets=by_stem.get(Path(model).stem.lower(),[])
        if len(targets)!=1:
            row['missing_roots'].append({'field':field,'requested':model,'exact_matches':len(targets),
                 'container_index':str(containers_path),'index_sha256':hashlib.sha256(containers_path.read_bytes()).hexdigest()})
            continue
        asset,ref=targets[0];b=ref['bundle']
        if b not in loaded:
            assert 0<meta[b]['size']<4_000_000,(b,meta[b]['size'])
            p=get(project,'download','city_audit/source/'+Path(b).name,parse=False,url=urls[Path(b).name])
            raw=p.read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
            objects={o.path_id:o for o in env.objects};gos={};transforms={}
            for o in env.objects:
                if o.type.name in ['GameObject','Transform','RectTransform']:
                    (gos if o.type.name=='GameObject' else transforms)[o.path_id]=o.read_typetree()
            loaded[b]=(objects,gos,transforms,{'path':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
        objects,gos,transforms,source=loaded[b];bygo={tr['m_GameObject']['m_PathID']:i for i,tr in transforms.items()}
        if ref['pathId'] not in bygo:row['missing_roots'].append({'asset':asset,'reason':'indexed root object absent'});continue
        q=[(bygo[ref['pathId']],'')];seen=set();counts=Counter();unknown=[];found=[]
        while q:
            tid,parent=q.pop()
            if tid in seen:continue
            seen.add(tid);tr=transforms[tid];go=gos[tr['m_GameObject']['m_PathID']];path=(parent+'/'+go['m_Name']).lstrip('/')
            for co in go.get('m_Component',[]):
                ptr=co.get('component',co);pid=ptr['m_PathID']
                if ptr['m_FileID'] or pid not in objects:unknown.append({'path':path,'pointer':ptr});continue
                obj=objects[pid];kind=obj.type.name;counts[kind]+=1
                if kind in ['Animator','Animation','ParticleSystem','PlayableDirector']:
                    found.append({'component':kind,'path':path,'path_id':str(pid),'asset_path':asset,'source':source,'configuration_field':field})
            for ptr in tr.get('m_Children',[]):
                if ptr['m_FileID'] or ptr['m_PathID'] not in transforms:unknown.append({'path':path,'child':ptr})
                else:q.append((ptr['m_PathID'],path))
        row['root_audits'].append({'field':field,'asset_path':asset,'root_path_id':str(ref['pathId']),
                                  'component_counts':dict(counts),'source':source,'unresolved_references':unknown})
        row['dynamic_evidence'].extend(found)
    if row['dynamic_evidence'] and not placeholder:row['has_dynamic']='是'
    if placeholder:
        row['gap']='配置为制作中/预启礼盒；即使占位root含动画也不能当真实主城皮肤动态完成。'
    elif row['missing_roots']:
        row['gap']='精确实际root不在当前原容器索引；advanced字段存在时不回退chenbaopifu_loading占位根。需该款DLC/更新原包。'
    elif row['has_dynamic']=='是':
        row['gap']='已证动态，尚未出完整周期GIF；TopForce Model为原皮肤3D展示根，世界ModelWorldHigh资源映射另待核，不冒称世界链已齐。' if project=='Top-Force' else '已证原world动态，待完整周期GIF。'
    else:row['gap']='根中没有常见动态组件正证据，MonoBehaviour/材质Shader/外部依赖仍待审，不判静态。'
    rows.append(row)
OUT=ROOT/'美术资产/主城皮肤_批次_20261119'/('LastWar' if project=='last_war' else 'TopForce');OUT.mkdir(parents=True,exist_ok=True)
d={'at':datetime.now().astimezone().isoformat(),'source_table_sha256':hashlib.sha256(table.read_bytes()).hexdigest(),
   'containers':str(containers_path),'containers_sha256':hashlib.sha256(containers_path.read_bytes()).hexdigest(),
   'records':rows,'stats':dict(Counter(r['has_dynamic'] for r in rows)),'original_bundles':len(loaded),'shared_gallery_modified':False}
(OUT/'batch.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'game':game,'output':str(OUT),'stats':d['stats'],'original_bundles':len(loaded),
                  'positive':[(r['id'],r['name'],len(r['dynamic_evidence'])) for r in rows if r['has_dynamic']=='是']},ensure_ascii=False))
