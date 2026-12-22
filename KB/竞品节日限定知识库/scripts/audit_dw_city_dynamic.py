"""Read original DW split world prefab roots for positive dynamic evidence, without Unity."""
import csv,hashlib,json,sys
from collections import Counter
from datetime import datetime
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from collect_eight_game_assets import get,CACHE,ROOT
BASE=CACHE/'dark_war_survival/march_motion/original_index'
meta=json.loads((BASE/'bundles_meta.json').read_text(encoding='utf-8'))
containers=json.loads((BASE/'containers.json').read_text(encoding='utf-8'))
records=[r for r in json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records'] if r['game']=='Dark War' and r['kind']=='主城外观']
table=Path(records[0]['source'])
with table.open(encoding='utf-8-sig',newline='') as f:tables={r['id']:r for r in csv.DictReader(f)}
listing=get('dark_war_survival','entries','city_audit/original_bundle_entries.json',path='raw/bundles/install_time_pack')
urls={r['name']:r['url'] for r in listing['items'] if not r['dir']}
rows=[];loaded={}
for r in records:
    t=tables[r['skin_id']];model=t['model_world']
    row={'key':r['key'],'id':r['skin_id'],'name':r['name'],'game':'Dark War','version':r['version'],
         'configuration':t,'has_dynamic':'未确定','dynamic_evidence':[],'roots':[]}
    if not model:
        row['gap']='默认避难所走等级建筑资源，未由空model判静态。';rows.append(row);continue
    allowed={model.lower(),model.lower()+'-split',model.lower()+'-split-2d'}
    targets=[(k,v) for k,v in containers.items() if k.lower().endswith('.prefab') and Path(k).stem.lower() in allowed]
    for asset,ref in targets:
        b=ref['bundle'];assert 0<meta[b]['size']<4_000_000
        if b not in loaded:
            p=get('dark_war_survival','download','city_audit/source/'+Path(b).name,parse=False,url=urls[Path(b).name])
            raw=p.read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
            objects={o.path_id:o for o in env.objects};gos={};transforms={}
            for o in env.objects:
                if o.type.name in ['GameObject','Transform','RectTransform']:
                    (gos if o.type.name=='GameObject' else transforms)[o.path_id]=o.read_typetree()
            loaded[b]=(objects,gos,transforms,{'path':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
        objects,gos,transforms,source=loaded[b]
        bygo={t['m_GameObject']['m_PathID']:i for i,t in transforms.items()}
        if ref['pathId'] not in bygo:continue
        queue=[(bygo[ref['pathId']],'')];seen=set();counts=Counter();unresolved=[]
        while queue:
            tid,parent=queue.pop()
            if tid in seen:continue
            seen.add(tid);tr=transforms[tid];go=gos[tr['m_GameObject']['m_PathID']];path=(parent+'/'+go['m_Name']).lstrip('/')
            for c in go.get('m_Component',[]):
                ptr=c.get('component',c);pid=ptr['m_PathID']
                if ptr['m_FileID'] or pid not in objects:unresolved.append({'path':path,'pointer':ptr});continue
                kind=objects[pid].type.name;counts[kind]+=1
                if kind in ['ParticleSystem','Animator','Animation','PlayableDirector']:
                    row['dynamic_evidence'].append({'component':kind,'path':path,'path_id':str(pid),'prefab':asset,'source':source,'active_self':bool(go['m_IsActive'])})
            for ptr in tr.get('m_Children',[]):
                if ptr['m_FileID'] or ptr['m_PathID'] not in transforms:unresolved.append({'path':path,'child':ptr})
                else:queue.append((ptr['m_PathID'],path))
        row['roots'].append({'asset':asset,'root_path_id':str(ref['pathId']),'components':dict(counts),'source':source,'unresolved_references':unresolved})
    if row['dynamic_evidence']:row['has_dynamic']='是'
    row['gap']='原世界split根已证动态，待组合依赖并出完整周期GIF。' if row['has_dynamic']=='是' else '未查齐原根或外部材质/依赖，不由零命中推静态。'
    rows.append(row);print(json.dumps({'id':row['id'],'has_dynamic':row['has_dynamic'],'evidence':len(row['dynamic_evidence'])},ensure_ascii=False),flush=True)
OUT=ROOT/'美术资产/主城皮肤_批次_20261119/DarkWar';OUT.mkdir(parents=True,exist_ok=True)
data={'at':datetime.now().astimezone().isoformat(),'scope':'精确配置model_world → 原world/split/split-2d根；正证据判是，未完整负证据不判静态。非线上生效证明。',
      'records':rows,'stats':dict(Counter(r['has_dynamic'] for r in rows)),'source_bundle_count':len(loaded),'shared_gallery_modified':False}
(OUT/'batch.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT),'stats':data['stats'],'source_bundles':len(loaded)},ensure_ascii=False))
