"""Find intact supplemental requests in original owner's retained evidence; exact accepted PNG metadata binding only."""
import json,hashlib,zipfile,subprocess
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'LW角色发黑_01a1f6a7/冲刺_1356';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();scope={r['id']:r for r in read(E/'approved_scope.json')['records']};wanted={r['id'] for r in read(D/'筛外182_视觉补列候选.json')['records'] if r['request'] is None and Path(scope[r['id']]['approved_record']['original_frames']['path']).is_file()};root=A/'LW_后半_01a1f316';assert root.is_dir()
retained=Path('E:/CompetitorRender/LWHalf_01a1f316_20261120/交付');roots=[root]+([retained] if retained.is_dir() else []);paths=subprocess.run(['rg','--files','-g','capture_request.json',*[str(p) for p in roots]],capture_output=True,encoding='utf-8',errors='replace',check=True).stdout.splitlines();found={sid:[] for sid in wanted}
for name in paths:
 p=Path(name);cfg=read(p);sid=cfg.get('skinId')
 if sid in wanted:found[sid].append((p,cfg))
supported={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent','SignalReceiver'};records=[]
for sid in sorted(wanted):
 old=scope[sid]['approved_record'];archive=Path(old['original_frames']['path']);assert sha(archive)==old['original_frames']['sha256'];candidates=[]
 with zipfile.ZipFile(archive) as z:
  names={Path(n).name:n for n in z.namelist()};originals={n:z.read(names[n]) for n in ['probe.json','done.json','frames.jsonl']}
  for p,cfg in found[sid]:
   matches={n:any(q.is_file() and q.read_bytes()==raw for q in [p.parent/n,p.parent/'cycle'/n]) for n,raw in originals.items()};scripts=set(cfg.get('originalScripts',[]));candidates.append({'request':str(p),'request_sha256':sha(p),'exact_metadata_binding':all(matches.values()),'metadata_matches':matches,'supported_by_current_APK':cfg.get('expectedDirectors')==1 and scripts<=supported,'scripts':sorted(scripts),'source_path_original_unchanged':True})
 selected=[r for r in candidates if r['exact_metadata_binding'] and r['supported_by_current_APK']];unique={r['request_sha256']:r for r in selected};records.append({'id':sid,'old_PNG_SHA_verified':True,'candidates':candidates,'exactly_bound_compatible_unique_requests':len(unique),'selected':next(iter(unique.values())) if len(unique)==1 else None})
p=D/'补列9根原请求_旧PNG元数据绑定.json';p.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':records,'note':'Read original evidence only; no old media/request changed, no rerender used as legacy evidence.'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([{'id':r['id'],'candidates':len(r['candidates']),'exact_compatible_unique':r['exactly_bound_compatible_unique_requests'],'selected':r['selected']['request'] if r['selected'] else None} for r in records],ensure_ascii=False))
