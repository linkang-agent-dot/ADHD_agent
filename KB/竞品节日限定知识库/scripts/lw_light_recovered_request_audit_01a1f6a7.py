"""Bind peer-recovered original requests to actually accepted PNG archive metadata before reuse."""
import json,hashlib,zipfile
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'LW角色发黑_01a1f6a7/冲刺_1356';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();peer=A/'LW_后半_01a1f316/给6a7_原始请求13_1615.json';r=read(peer);scope={x['id']:x for x in read(Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/approved_scope.json'))['records']};supported={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent','SignalReceiver'};out=[]
for row in r['records']:
 sid=row['id'];old=scope[sid]['approved_record'];archive=Path(old['original_frames']['path']);assert sha(archive)==old['original_frames']['sha256'];candidates=[]
 with zipfile.ZipFile(archive) as z:
  names={Path(n).name:n for n in z.namelist()};originals={name:z.read(names[name]) for name in ['probe.json','done.json','frames.jsonl']};probe=json.loads(originals['probe.json'])
  for candidate in row['requests']:
   p=Path(candidate['request']);assert p.is_file() and sha(p)==candidate['sha256'];cfg=read(p);assert cfg['skinId']==sid;matches={};existing={}
   for name,raw in originals.items():
    siblings=[q for q in [p.parent/name,p.parent/'cycle'/name] if q.is_file()];existing[name]=[str(q) for q in siblings];matches[name]=any(q.read_bytes()==raw for q in siblings)
   scripts=set(cfg.get('originalScripts',[]));reason=[]
   if cfg.get('expectedDirectors')!=1:reason.append('original non-single Timeline')
   if scripts-supported:reason.append('unrestored original scripts:'+','.join(sorted(scripts-supported)))
   candidates.append({'request':str(p),'request_sha256':candidate['sha256'],'role':candidate['role'],'accepted_PNG_metadata_matches':matches,'evidence_files':existing,'exact_metadata_binding':all(matches.values()),'original_scripts':sorted(scripts),'width':cfg.get('width',cfg.get('resolution',768)),'height':cfg.get('height',cfg.get('resolution',768)),'host_route_blockers':reason,'supported_by_current_APK':not reason,'source_path_original_unchanged':True})
 selected=[x for x in candidates if x['exact_metadata_binding'] and x['supported_by_current_APK']];out.append({'id':sid,'old_approved_manifest':scope[sid]['manifest'],'old_PNG_SHA256_verified':True,'candidates':candidates,'exactly_bound_compatible_candidates':len(selected)})
dest=D/'13根原请求_旧PNG元数据绑定.json';dest.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'peer_source':str(peer),'peer_source_sha256':sha(peer),'records':out,'note':'Old AWM jobs now404, use immutable local accepted PNG SHA plus exact probe/done/frames siblings. No original request or media edited.'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([{'id':r['id'],'matches':[{'role':x['role'],'binding':x['accepted_PNG_metadata_matches'],'compatible':x['supported_by_current_APK'],'scripts':x['original_scripts'],'size':[x['width'],x['height']]} for x in r['candidates']]} for r in out],ensure_ascii=False))
