"""Fetch exact official D-FX bundles and audit original world subtrees, without altering shared caches."""
import argparse, hashlib, json, subprocess, sys, warnings, zlib
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
B=Path('D:/gamelab_cache/last_war/city_dlc_20261119')
E.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda b:hashlib.sha256(b).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['roots','closure','audit']);ap.add_argument('--default',action='store_true');a=ap.parse_args()
scope=read(OUT/'scope.json');rows=[r for r in scope['records'] if r['game']=='Last War' and r.get('root_bundles')]
cache=E/'original_cdn';cache.mkdir(exist_ok=True)
if a.mode!='audit':
    selected={b['name']:b for r in rows for b in r['root_bundles' if a.mode=='roots' else 'closure']}
    def fetch(b):
        local=[cache/b['name'],E/'root_fetch_result/out'/b['name'],B/'original_cdn'/b['name'],B/'half_01a1f316/original_cdn'/b['name']]
        for p in local:
            if p.is_file() and p.stat().st_size==b['size']:
                raw=p.read_bytes()
                if zlib.crc32(raw)==b['crc'] and raw.startswith(b'UnityFS'):
                    return dict(name=b['name'],path=str(p),accepted=True,sha256=sha(raw),bytes=len(raw),reuse=True)
        target=cache/b['name'];receipt=target.with_suffix('.receipt.json')
        if target.exists():
            return dict(name=b['name'],path=str(target),accepted=False,error='Existing invalid source retained; inspect before retry')
        url='https://lastwar-cdn.akamaized.net/hotupdate/com.fun.lastwar.gp/Android/'+b['name']
        run=subprocess.run(['curl.exe','-sS','--fail-with-body','-L','--connect-timeout','10','--max-time','35','--max-filesize',str(b['size']+1024),'-o',str(target),'-w','%{http_code}',url],capture_output=True,encoding='utf-8',errors='replace')
        raw=target.read_bytes() if target.exists() else b''
        result=dict(name=b['name'],url=url,path=str(target),http=run.stdout,exit=run.returncode,bytes=len(raw),expected_bytes=b['size'],expected_crc=b['crc'],crc=zlib.crc32(raw),sha256=sha(raw),accepted=run.returncode==0 and len(raw)==b['size'] and zlib.crc32(raw)==b['crc'] and raw.startswith(b'UnityFS'),error=run.stderr)
        receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');return result
    with ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(fetch,selected.values()))
    (OUT/(a.mode+'_source_receipts.json')).write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(mode=a.mode,total=len(results),accepted=sum(r['accepted'] for r in results),new_bytes=sum(r['bytes'] for r in results if not r.get('reuse')),failures=[r for r in results if not r['accepted']]),ensure_ascii=False));sys.exit()
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
receipts=read(OUT/'roots_source_receipts.json');assert all(r['accepted'] for r in receipts)
if a.default:
    candidate=read(OUT/'default_city_candidate.json')
    row=dict(skin_id='default-fallback-10100035',name='原客户端默认回退主城候选',official_world_paths=[candidate['path']],root_bundles=candidate['root_bundles'])
    rows=[row];sources=read(OUT/'default_cache_inventory.json')['existing']
    sources += [dict(r,path=str(E/'default_fetch_result/out'/r['name'])) for r in read(E/'default_fetch_result/out/receipt.json') if r['accepted']]
    receipts=[dict(s,accepted=True) for s in sources if s['name'] in {b['name'] for b in candidate['root_bundles']}]
    assert len(receipts)==len(candidate['root_bundles'])
envs={r['name']:UnityPy.load(Path(r['path']).read_bytes()) for r in receipts}
result=[]
for row in rows:
    env=envs[row['root_bundles'][0]['name']]
    ab=next(o for o in env.objects if o.type.name=='AssetBundle');container=ab.read_typetree()['m_Container'];objects=ab.assets_file.objects
    matches=[v['asset'] for k,v in container if k.lower()==row['official_world_paths'][0] and objects[v['asset']['m_PathID']].type.name=='GameObject'];assert len(matches)==1
    root_id=matches[0]['m_PathID'];gos={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='GameObject'};trs={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'}
    tid=next(pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==root_id);paths={};todo=[(tid,[])]
    while todo:
        t_id,path=todo.pop();t=trs[t_id];paths[t['m_GameObject']['m_PathID']]=path;todo.extend((c['m_PathID'],path+[i]) for i,c in enumerate(t['m_Children']))
    components=[];counts=Counter();scripts=[]
    for gid,path in paths.items():
        for cp in gos[gid]['m_Component']:
            o=objects[cp.get('component',cp)['m_PathID']];counts[o.type.name]+=1
            if o.type.name in ['Transform','MeshRenderer','MeshFilter']:continue
            t=o.read_typetree();entry=dict(type=o.type.name,path=path,name=gos[gid]['m_Name'],path_id=str(o.path_id))
            if o.type.name=='MonoBehaviour':
                ptr=t['m_Script'];s=objects[ptr['m_PathID']].read_typetree() if not ptr['m_FileID'] else {'external':ptr};entry['script']=s;scripts.append(s.get('m_ClassName',str(s)));entry['fields']=t
            elif o.type.name=='ParticleSystem':entry['period_fields']={k:t.get(k) for k in ['lengthInSec','looping','playOnAwake','InitialModule','EmissionModule','SubModule']}
            elif o.type.name in ['PlayableDirector','Animation','Animator']:entry['fields']=t
            components.append(entry)
    result.append(dict(id=row['skin_id'],name=row['name'],root_path=row['official_world_paths'][0],root_path_id=str(root_id),root_transform=trs[tid],nodes=len(paths),counts=dict(counts),scripts=scripts,components=components))
(OUT/('LW默认宿主审计.json' if a.default else 'LW原根审计.json')).write_text(json.dumps(dict(records=result),ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print(json.dumps([dict(id=r['id'],nodes=r['nodes'],counts=r['counts'],scripts=r['scripts']) for r in result],ensure_ascii=False,indent=2))
