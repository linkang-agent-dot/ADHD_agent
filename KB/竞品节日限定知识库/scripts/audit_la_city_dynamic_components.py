"""Inspect exact original world prefab hierarchies without launching any Unity editor."""
import hashlib,json,shutil,sys
from collections import Counter
from pathlib import Path
from collect_eight_game_assets import CACHE,ROOT,get
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
P=CACHE/'last_asylum/city_presentation'
containers=json.loads((P/'original_index/containers.json').read_text(encoding='utf-8'))
meta=json.loads((P/'original_index/bundles_meta.json').read_text(encoding='utf-8'))
index=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
rows=[]
for asset,ref in containers.items():
    if not (asset.endswith('_world.prefab') and 'build_pifu' in asset):continue
    bundle=ref['bundle'];path=P/'restore_pack/bundles'/bundle
    if not path.is_file():path=P/'raw_source'/Path(bundle).name
    if not path.is_file():
        assert shutil.disk_usage('D:\\').free>5*2**30
        assert 0<meta[bundle]['size']<4_000_000,'Only individually bounded small source bundles are allowed'
        directory='raw/bundles/'+Path(bundle).parent.as_posix()
        digest=hashlib.sha256(directory.encode()).hexdigest()[:12]
        listing=get('last_asylum','entries','city_presentation/rawdir_'+digest+'.json',path=directory)
        entry=next(x for x in listing['items'] if x['name']==Path(bundle).name)
        path=get('last_asylum','download','city_presentation/raw_source/'+entry['name'],parse=False,url=entry['url'])
    raw=path.read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
    objects={o.path_id:o for o in env.objects};gos={};transforms={};errors=[]
    for o in env.objects:
        if o.type.name not in ['GameObject','Transform','RectTransform']:continue
        try:t=o.read_typetree()
        except Exception as e:errors.append({'id':o.path_id,'type':o.type.name,'error':str(e)[:160]});continue
        (gos if o.type.name=='GameObject' else transforms)[o.path_id]=t
    by_go={t['m_GameObject']['m_PathID']:tid for tid,t in transforms.items()}
    queue=[(by_go[ref['pathId']],'')];seen=set();dynamic=[];counts=Counter();unresolved=[]
    while queue:
        tid,parent=queue.pop(0)
        if tid in seen:continue
        seen.add(tid);t=transforms[tid];go=gos[t['m_GameObject']['m_PathID']]
        hierarchy=(parent+'/'+go['m_Name']).lstrip('/')
        for c in go.get('m_Component',[]):
            ptr=c.get('component',c);cid=ptr['m_PathID']
            if ptr.get('m_FileID') or cid not in objects:unresolved.append({'path':hierarchy,'pointer':ptr});continue
            o=objects[cid];counts[o.type.name]+=1
            if o.type.name in ['ParticleSystem','Animator','Animation','PlayableDirector']:
                dynamic.append({'component':o.type.name,'path':hierarchy,'path_id':str(cid),'active_self':go.get('m_IsActive')})
        for ptr in t.get('m_Children',[]):
            if not ptr.get('m_FileID') and ptr['m_PathID'] in transforms:queue.append((ptr['m_PathID'],hierarchy))
            else:unresolved.append({'path':hierarchy,'child_pointer':ptr})
    stem=Path(asset).stem
    matches=[r for r in index if r.get('project')=='last_asylum' and r['kind']=='主城外观' and r.get('native_resource_key')==stem]
    row={'asset_path':asset,'root_path_id':str(ref['pathId']),'bundle':bundle,'local_source':str(path),'source_sha256':hashlib.sha256(raw).hexdigest(),'version':'1.0.108 / Unity 2022.3.62f1','records':[{'key':r['key'],'name':r['name']} for r in matches],'has_dynamic':'是' if dynamic else '未确定','dynamic_evidence':dynamic,'component_counts':dict(counts),'unresolved_references':unresolved,'parse_errors':errors,'scope':'仅本world根及本文件内子节点；未将整个bundle组件总数当成该根；未完整审材质UV/GPU/外部依赖，未命中不等于静态。','render_gap':'仅原四根已有完整周期GIF；其余扩根需要重编，当前禁止Unity，未生成替代动画。'}
    rows.append(row);print(json.dumps({'asset':stem,'records':row['records'],'has_dynamic':row['has_dynamic'],'dynamic_components':len(dynamic)},ensure_ascii=False),flush=True)
out=ROOT/'美术资产/LA_主城动态组件证据_20261119.json'
out.write_text(json.dumps({'scope':'只读UnityPy检查，未启动Unity；正证据标是，零命中保留未确定','rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'roots':len(rows)},ensure_ascii=False))
