"""Exact static PPtr closure plus nearby Night sprite lookup from cached original bundles only."""
import collections,functools,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
audit=read(E/'来源证据/Night20_原序列化字段.json');pools=[U/'官方DLC_0554/原逻辑依赖已解包.json',U/'批量303/全部原逻辑源.json',B/'原根补取/原逻辑补取.json',B/'脚本8/原逻辑依赖已解包.json']
supplement=E/'静态引用补源/原逻辑补源.json'
if supplement.is_file():pools.append(supplement)
bycab={};byid={}
for p in pools:
    for r in read(p)['records']:
        if not Path(r['path']).is_file():continue
        byid.setdefault(r['catalog']['id'],r)
        nodes=r.get('nodes')
        if nodes is None:
            env=UnityPy.load(r['path']);nodes=[{'name':n} for n in {str(o.assets_file.name) for o in env.objects}]
        for n in nodes:
            name=n['name'].lower()
            if name.startswith('cab-') and not name.endswith(('.ress','.resource')):bycab.setdefault(name,r)
@functools.lru_cache(maxsize=12)
def load(cab):
    r=bycab[cab];env=UnityPy.load(r['path']);fs={str(o.assets_file.name).lower():o.assets_file for o in env.objects};return env,fs[cab]
def ptrs(t):
    if isinstance(t,dict):
        if 'm_FileID' in t and 'm_PathID' in t:yield t
        else:
            for v in t.values():yield from ptrs(v)
    elif isinstance(t,(list,tuple)):
        for v in t:yield from ptrs(v)
records=[];union=set();alltargets={s['original_tree']['SpriteName'] for r in audit['records'] for s in r['scripts'] if s['original_tree']['SpriteName']}
for root in audit['records']:
    env=UnityPy.load(root['source_path']);ab=next(o for o in env.objects if o.type.name=='AssetBundle');cab=str(ab.assets_file.name).lower();assert cab in bycab
    assert sha(Path(bycab[cab]['path']))==root['sha256']
    bindings=[v for k,v in ab.read_typetree()['m_Container'] if k==root['resource_key']];assert len(bindings)==1 and bindings[0]['asset']['m_FileID']==0
    todo=[(cab,bindings[0]['asset']['m_PathID'])];seen=set();bids=set();missing=[];counts=collections.Counter();clips=[];builtin=[]
    while todo:
        cname,pid=todo.pop()
        if (cname,pid) in seen:continue
        seen.add((cname,pid))
        if cname not in bycab:missing.append({'cab':cname,'path_id':str(pid),'reason':'CAB not in four verified cache lists'});continue
        _,af=load(cname)
        if pid not in af.objects:missing.append({'cab':cname,'path_id':str(pid),'reason':'PathID absent'});continue
        obj=af.objects[pid];bids.add(bycab[cname]['catalog']['id']);counts[obj.type.name]+=1;t=obj.read_typetree()
        if obj.type.name=='AnimationClip':clips.append({'cab':cname,'path_id':str(pid),'name':t.get('m_Name'),'muscle':{k:v for k,v in t.get('m_MuscleClip',{}).items() if k in ('m_StartTime','m_StopTime')},'settings':t.get('m_AnimationClipSettings')})
        for ref in ptrs(t):
            if not ref['m_PathID']:continue
            target=cname
            if ref['m_FileID']:
                target=af.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower()
                if target in ('unity default resources','unity_builtin_extra'):builtin.append(target);continue
            todo.append((target,ref['m_PathID']))
    union.update(bids);record={'id':root['id'],'resource_key':root['resource_key'],'objects':len(seen),'counts':dict(counts),'logical_bundle_ids':sorted(bids),'bytes':sum(Path(byid[b]['path']).stat().st_size for b in bids),'missing':missing,'clips':clips,'builtin_refs':sorted(set(builtin)),'all_static_PPtrs_resolved':not missing};records.append(record)
    print(json.dumps({'id':root['id'],'objects':len(seen),'bundles':len(bids),'MiB':round(record['bytes']/2**20,2),'missing':len(missing)},ensure_ascii=False),flush=True)
nearby=[];inspected=set()
for bid in sorted(union):
    row=byid[bid];env=UnityPy.load(row['path'])
    for obj in env.objects:
        if obj.type.name not in ('AssetBundle','Sprite'):continue
        t=obj.read_typetree()
        names=[k for k,v in t['m_Container']] if obj.type.name=='AssetBundle' else [t['m_Name']]
        for n in names:
            if n in alltargets or 'sp_'+n in alltargets or (n.startswith('sp_') and n[3:] in alltargets):nearby.append({'bundle_id':bid,'path':row['path'],'class':obj.type.name,'path_id':str(obj.path_id),'name':n})
    inspected.add(bid)
result={'records':records,'all20_static_PPtrs_resolved':all(r['all_static_PPtrs_resolved'] for r in records),'union_count':len(union),'union_bytes':sum(Path(byid[b]['path']).stat().st_size for b in union),'bundles':[{'id':b,'name':byid[b]['catalog']['name'],'path':byid[b]['path'],'sha256':sha(Path(byid[b]['path']))} for b in sorted(union)],'night_names_count':len(alltargets),'nearby_matching_sprites_or_containers':nearby,'source_assets_mutated':False,'dynamic_SpriteName_loader_restored':False,'native_jobs':[],'qualified_count':0}
out=E/'来源证据/Night20_原对象引用闭包.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'out':str(out),'all20_static_PPtrs_resolved':result['all20_static_PPtrs_resolved'],'union_count':len(union),'MiB':round(result['union_bytes']/2**20,2),'nearby_matches':len(nearby)},ensure_ascii=False))
