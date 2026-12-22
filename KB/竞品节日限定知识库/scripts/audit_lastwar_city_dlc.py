"""Audit actual DLC prefab hierarchies; positive dynamics only, never guess static."""
import argparse,hashlib,json,sys,time,warnings
from pathlib import Path
from collections import Counter
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1'
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=10);ap.add_argument('--offset',type=int,default=0);a=ap.parse_args()
mapping=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'))
out=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定';out.mkdir(exist_ok=True)
start=time.monotonic();rows=[];loaded={}
for r in mapping['records'][a.offset:a.offset+a.limit]:
    assert len(r['manifest_paths'])==len(r['bundles'])==1
    b=r['bundles'][0];p=BASE/'original_cdn'/b['name'];source_receipt=p.with_suffix('.bundle.receipt.json')
    if not source_receipt.exists() or not json.loads(source_receipt.read_text(encoding='utf-8')).get('accepted'):continue
    if b['name'] not in loaded:
        loaded.clear()
        raw=p.read_bytes();env=UnityPy.load(raw)
        loaded[b['name']]=(env,{'path':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'receipt':str(source_receipt),'parser_version_fallback':'2019.4.41f1 from original player; original bytes untouched'})
    env,source=loaded[b['name']]
    asset_bundle=next(o for o in env.objects if o.type.name=='AssetBundle')
    container=asset_bundle.read_typetree()['m_Container']
    entry=next(v for k,v in container if k.lower()==r['manifest_paths'][0])['asset']
    assert entry['m_FileID']==0,'Root is external; do not search other directories'
    objects=asset_bundle.assets_file.objects;root=objects[entry['m_PathID']]
    gos={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='GameObject'}
    trs={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='Transform'}
    go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in trs.items()}
    stack=[(go_to_tr[root.path_id],'')];seen=set();counts=Counter();dynamic=[];unresolved=[]
    while stack:
        tid,parent=stack.pop()
        if tid in seen:continue
        seen.add(tid);tr=trs[tid];go=gos[tr['m_GameObject']['m_PathID']];path=(parent+'/'+go['m_Name']).lstrip('/')
        for co in go['m_Component']:
            ptr=co.get('component',co);pid=ptr['m_PathID']
            if ptr['m_FileID'] or pid not in objects:unresolved.append({'path':path,'reference':ptr});continue
            o=objects[pid];counts[o.type.name]+=1
            if o.type.name in ['ParticleSystem','Animator','Animation','PlayableDirector']:
                dynamic.append({'component':o.type.name,'path_id':str(pid),'path':path,'source':source})
        for ptr in tr['m_Children']:
            if ptr['m_FileID'] or ptr['m_PathID'] not in trs:unresolved.append({'path':path,'reference':ptr})
            else:stack.append((ptr['m_PathID'],path))
    record={k:r[k] for k in ['id','key','name','field','configured_root','manifest_paths']}
    record.update(game='Last War',has_dynamic='是' if dynamic else '未确定',dynamic_evidence=dynamic,
        component_counts=dict(counts),root_path_id=str(root.path_id),source=source,unresolved_references=unresolved,
        gap='原world根已证动态，尚未完成完整周期GIF；依赖按需获取。' if dynamic else '无常见组件正证据，需继续原MonoBehaviour与材质Shader审查；不能判静态。',
        qualified=False,media_complete=False)
    (out/f"{r['id']}.json").write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');rows.append(record)
summary={'offset':a.offset,'requested':a.limit,'audited':len(rows),'seconds':time.monotonic()-start,'stats':dict(Counter(r['has_dynamic'] for r in rows)),'records':rows,'shared_gallery_modified':False}
(out/f'batch_{a.offset}_{a.limit}.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k!='records'}|{'items':[{'id':r['id'],'name':r['name'],'verdict':r['has_dynamic'],'components':r['component_counts']} for r in rows]},ensure_ascii=False))
