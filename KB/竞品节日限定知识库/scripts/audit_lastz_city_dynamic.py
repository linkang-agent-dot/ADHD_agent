"""Audit exact Last Z city world roots in the already cached Android APK.
Positive components prove motion; absence never proves static. No gallery mutation.
"""
import csv, hashlib, json, re, sys, zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'美术资产/主城皮肤_批次_20261119/LastZ'
OUT.mkdir(parents=True,exist_ok=True)
index=ROOT/'美术资产/八款游戏皮肤索引.json'
records=[r for r in json.loads(index.read_text(encoding='utf-8'))['records'] if r['game']=='Last Z' and r['kind']=='主城外观']
table=Path(records[0]['source'])
with table.open(encoding='utf-8-sig',newline='') as f:tables={r['id']:r for r in csv.DictReader(f)}
apk=Path(r'D:\gamelab_cache\_awm\20261117\lastz_smoke\input\split_install_time_pack.apk')
rows=[]
with zipfile.ZipFile(apk) as archive:
    members=archive.infolist()
    for r in records:
        t=tables[r['skin_id']];model=t.get('model_world')
        result={'key':r['key'],'id':r['skin_id'],'name':r['name'],'game':r['game'],'version':r['version'],
                'source_table':str(table),'configuration':t,'has_dynamic':'未确定','dynamic_evidence':[]}
        if not model:
            result['gap']='默认城走等级建筑资源，未由空model判静态。';rows.append(result);continue
        matches=[m for m in members if re.fullmatch('assets/assetbundles/main_prefabs_building_'+re.escape(model.lower())+'_[0-9a-f]{32}\\.bundle',m.filename.lower())]
        if len(matches)!=1:
            result['gap']='当前APK未唯一命中原world包，不能由缺资源判静态。'
            result['bundle_candidates']=[m.filename for m in matches];rows.append(result);continue
        m=matches[0];assert m.file_size<4_000_000
        raw=archive.read(m.filename)
        env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
        objects={o.path_id:o for o in env.objects}
        gos={};transforms={}
        for o in env.objects:
            if o.type.name in ['GameObject','Transform','RectTransform']:
                (gos if o.type.name=='GameObject' else transforms)[o.path_id]=o.read_typetree()
        roots=[]
        for obj in env.objects:
            if obj.type.name!='AssetBundle':continue
            for asset_path,ref in obj.read_typetree()['m_Container']:
                ptr=ref['asset']
                if Path(asset_path).stem.lower()==model.lower() and ptr['m_FileID']==0 and ptr['m_PathID'] in gos:
                    roots.append(ptr['m_PathID'])
        result['source_bundle']={'apk':str(apk),'member':m.filename,'member_bytes':len(raw),'member_sha256':hashlib.sha256(raw).hexdigest()}
        if len(roots)!=1:
            result['gap']='world根未唯一命中';rows.append(result);continue
        bygo={t['m_GameObject']['m_PathID']:i for i,t in transforms.items()}
        queue=[(bygo[roots[0]],'')];seen=set();counts=Counter();unresolved=[]
        while queue:
            tid,parent=queue.pop()
            if tid in seen:continue
            seen.add(tid);tr=transforms[tid];go=gos[tr['m_GameObject']['m_PathID']];path=(parent+'/'+go['m_Name']).lstrip('/')
            for c in go.get('m_Component',[]):
                ptr=c.get('component',c);pid=ptr['m_PathID']
                if ptr['m_FileID'] or pid not in objects:
                    unresolved.append({'path':path,'ptr':ptr});continue
                kind=objects[pid].type.name;counts[kind]+=1
                if kind in ['ParticleSystem','Animator','Animation','PlayableDirector']:
                    result['dynamic_evidence'].append({'component':kind,'path':path,'path_id':str(pid),'active_self':bool(go['m_IsActive'])})
            for ptr in tr.get('m_Children',[]):
                if ptr['m_FileID'] or ptr['m_PathID'] not in transforms:unresolved.append({'path':path,'child':ptr})
                else:queue.append((ptr['m_PathID'],path))
        result.update(root_path_id=str(roots[0]),component_counts=dict(counts),unresolved_references=unresolved)
        if result['dynamic_evidence']:result['has_dynamic']='是'
        result['gap']='待完整原周期GIF；无新增渲染、无真机采集。' if result['has_dynamic']=='是' else '未查齐材质/外部依赖，不从零组件推静态。'
        rows.append(result)
payload={'at':datetime.now().astimezone().isoformat(),'scope':'仅已缓存APK的精确world根正证据；配置版与APK拆包版未逐文件绑定，不能据此宣称现行线上表现。',
         'records':rows,'stats':dict(Counter(r['has_dynamic'] for r in rows)),'shared_gallery_modified':False}
(OUT/'batch.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT),'stats':payload['stats'],'rows':[{'id':r['id'],'name':r['name'],'has_dynamic':r['has_dynamic'],'components':len(r['dynamic_evidence'])} for r in rows]},ensure_ascii=False))
