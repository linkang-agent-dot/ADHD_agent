"""Offline positive-evidence audit. Missing dependencies never mean a static prefab."""
import hashlib,json,sys,zipfile
from collections import Counter,defaultdict
from datetime import datetime
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from core_appearance_scope import GAMES,CORE_CATEGORIES,category
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ART=ROOT/'美术资产'
index_path=ART/'八款游戏皮肤索引.json'
records=[r for r in json.loads(index_path.read_text(encoding='utf-8'))['records'] if category(r)]
by_key={r['key']:r for r in records}
existing_path=ART/'核心三类_has_dynamic_缓存扫描_20261119.json'
existing=json.loads(existing_path.read_text(encoding='utf-8')) if existing_path.is_file() else {}
evidence=defaultdict(list);audits={};sources=[]
DYNAMIC={'ParticleSystem','Animator','Animation','PlayableDirector'}

def register_source(path,raw,member=None):
    item={'path':str(path),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
    if member:item['zip_member']=member
    sources.append(item)
    return item

def scan_prefab_bundle(raw,rows,source):
    env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
    objects={o.path_id:o for o in env.objects}
    gos={};transforms={}
    for ident,o in objects.items():
        if o.type.name in ['GameObject','Transform','RectTransform']:
            t=o.read_typetree()
            (gos if o.type.name=='GameObject' else transforms)[ident]=t
    by_go={t['m_GameObject']['m_PathID']:ident for ident,t in transforms.items()}
    by_name=defaultdict(list)
    for ident,t in gos.items():by_name[t['m_Name']].append(ident)
    for record in rows:
        model=(record.get('resource_keys') or {}).get('model_world') or record.get('native_resource_key') or (record.get('resource_keys') or {}).get('model')
        roots=by_name.get(model,[])
        if len(roots)!=1:
            audits[record['key']]={'status':'root_not_unique_or_missing','model':model,'matches':len(roots),'source':source}
            continue
        root=roots[0];queue=[(by_go[root],'')];seen=set();found=[];unresolved=[];counts=Counter()
        while queue:
            tid,parent=queue.pop()
            if tid in seen:continue
            seen.add(tid);t=transforms[tid];go=gos[t['m_GameObject']['m_PathID']]
            path=(parent+'/'+go['m_Name']).lstrip('/')
            for component in go.get('m_Component',[]):
                ptr=component.get('component',component);pid=ptr['m_PathID']
                if ptr.get('m_FileID') or pid not in objects:
                    unresolved.append({'path':path,'pointer':ptr});continue
                kind=objects[pid].type.name
                if kind in DYNAMIC:
                    counts[kind]+=1
                    if counts[kind]<=4:
                        found.append({'component':kind,'path':path,'path_id':str(pid),'active_self':bool(go.get('m_IsActive')),'root_path_id':str(root),'source':source})
            for ptr in t.get('m_Children',[]):
                if not ptr.get('m_FileID') and ptr['m_PathID'] in transforms:queue.append((ptr['m_PathID'],path))
                else:unresolved.append({'path':path,'pointer':ptr})
        evidence[record['key']].extend(found)
        audits[record['key']]={'status':'positive_components' if found else 'no_positive_component_in_local_tree','model':model,'root_path_id':str(root),'dynamic_component_counts':dict(counts),'evidence_limit':'Up to 4 exact paths per component type; counts are full root counts.','unresolved_references':unresolved,'dependencies_complete':False,'shader_uv_spine_gpu_complete':False,'source':source}

la_path=ART/'LA_主城动态组件证据_20261119.json'
la=json.loads(la_path.read_text(encoding='utf-8'))
for row in la['rows']:
    p=Path(row['local_source'])
    assert p.is_file(),p
    raw=p.read_bytes();source=register_source(p,raw)
    assert source['sha256']==row['source_sha256'],p
    for ref in row['records']:
        if ref['key'] not in by_key:continue
        evidence[ref['key']].extend({**e,'source':source} for e in row['dynamic_evidence'])
        audits[ref['key']]={'status':'positive_components' if row['dynamic_evidence'] else 'no_positive_component_in_local_tree','root_path_id':row['root_path_id'],'version':row['version'],'component_counts':row['component_counts'],'dependencies_complete':False,'scope':row['scope'],'source_audit':str(la_path),'source':source}

dwmeta=json.loads((CACHE/'march_prefab_original_components.json').read_text(encoding='utf-8'))
dwpath=Path(dwmeta['local_bundle']);assert dwpath.is_file()
dwraw=dwpath.read_bytes()
scan_prefab_bundle(dwraw,[r for r in records if r['game']=='Dark War' and category(r)=='march_skin'],register_source(dwpath,dwraw))

apk=Path(r'D:\gamelab_cache\_awm\20261117\lastz_smoke\input\split_install_time_pack.apk')
assert apk.is_file(),apk
with zipfile.ZipFile(apk) as archive:
    names=[n for n in archive.namelist() if n.endswith('/main_prefabs_march_447397be24889f6007c3295bd6d93165.bundle')]
    assert len(names)==1,names
    assert archive.getinfo(names[0]).file_size<4_000_000
    raw=archive.read(names[0])
scan_prefab_bundle(raw,[r for r in records if r['game']=='Last Z' and category(r)=='march_skin'],register_source(apk,raw,names[0]))

for r in records:
    proof=r.get('native_sequence_proof')
    if r['game']=='P&S' and proof:
        p=Path(proof)
        if p.is_file():
            source=register_source(p,p.read_bytes())
            evidence[r['key']].append({'component':'WorldMapBaseSprite / 原Sprite序列帧','path':'MarchModel.id1/worldformation=army → CommonLineItem → bubing_walk_2_0..7','binding':r['preview_image']['binding'],'source':source,'scope':'Only this verified default infantry formation; not every march skin or composition.'})

result=[]
for r in records:
    key=r['key'];positive=bool(evidence[key])
    result.append({'key':key,'game':r['game'],'category':category(r),'name':r['name'],'version':r.get('version'),'source_table':r.get('source'),'source_rows':r.get('source_rows',[]),'resource_keys':r.get('resource_keys',{}),'has_dynamic':'是' if positive else '未确定','dynamic_evidence':evidence[key],'dynamic_audit':audits.get(key,{'status':'original_prefab_not_scanned','dependencies_complete':False}),'required_presentation':'默认行军单位移动GIF' if category(r)=='march_fx' else '原行进GIF' if category(r)=='march_skin' else '有动态用原资源GIF；无动态须完整负证据后审静图','gap':None if positive else '缺少可确证的原world动态正证据或依赖未完整核实；不推断为静态。'})
# This cached-component scan is not a replacement for later code/dependency audits.
# Preserve resolved source reviews when this narrower pass cannot decide.
previous={r['key']:r for r in existing.get('records',[])}
for i,row in enumerate(result):
    old=previous.get(row['key'])
    if old and old.get('has_dynamic') in ['是','否'] and row['has_dynamic']=='未确定':
        assert old['version']==row['version'] and old['resource_keys']==row['resource_keys']
        result[i]=old
stats=[]
for game in GAMES:
    for c in CORE_CATEGORIES:
        rows=[r for r in result if r['game']==game and r['category']==c['id']]
        stats.append({'game':game,'category':c['id'],'label':c['label'],'total':len(rows),'has_dynamic_yes':sum(r['has_dynamic']=='是' for r in rows),'has_dynamic_no':sum(r['has_dynamic']=='否' for r in rows),'unresolved':sum(r['has_dynamic']=='未确定' for r in rows)})
out=ART/'核心三类_has_dynamic_缓存扫描_20261119.json'
payload={'updated_at':datetime.now().astimezone().isoformat(),'scope':['主城皮肤','行军皮肤','行军特效'],'status':'partial_original_source_audit_all_core_rows_indexed','limits':'All core rows indexed, not all original prefabs/dependencies available or scanned. Positive components suffice for yes; no static conclusions. No downloads, renders, device use or website modification.','source_index':str(index_path),'source_index_sha256':hashlib.sha256(index_path.read_bytes()).hexdigest(),'sources':sources,'stats':stats,'records':result,'website_fields_pending':True}
out.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
md=['# 核心三类动态判定：当前缓存扫描','',payload['limits'],'','已逐条建立索引；有动态为原组件/原序列正证据，未确定不等于静态。B类无论has_dynamic状态都须原行进GIF，C类须默认单位移动展示。','', '| 游戏 | 类型 | 有动态/总数 | 已证无动态 | 未确定 |','|---|---|---:|---:|---:|']
md += [f"| {s['game']} | {s['label']} | {s['has_dynamic_yes']}/{s['total']} | {s['has_dynamic_no']} | {s['unresolved']} |" for s in stats]
md += ['',f'[逐条has_dynamic、dynamic_evidence与来源]({out.name})。','', '本轮只写KB小JSON/MD；未将统计冒充全量prefab扫描，也未改已验网页。字段接库在后续资源批完成后统一构建与线上验收；当前D盘低于5GiB，新渲染和取源下载继续停止。']
out.with_suffix('.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print(json.dumps({'output':str(out),'total':len(result),'yes':sum(r['has_dynamic']=='是' for r in result),'no':sum(r['has_dynamic']=='否' for r in result),'unresolved':sum(r['has_dynamic']=='未确定' for r in result),'stats':stats},ensure_ascii=False))
