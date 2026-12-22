"""Bind missing4 to their published saved PNG/clock metadata; disambiguate16027 by exact saved native PNG bytes."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timedelta,timezone
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/余5旧帧精确消歧');assert not D.exists();D.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
E=Path('E:/CompetitorRender');scope={r['id']:r for r in read(E/'LWLight_01a1f6a7_20261120/approved_scope.json')['records']};ws=read(E/'SSBack_01a1f32a_20261120/旧LW工作区只读索引_1912.json');rows=[]
for sid in ['16036','16037','16050','16087']:
 r=scope[sid]['approved_record'];local=Path(r['original_evidence_directory']);assert local.is_dir();job=r['source_job'];clock=(local/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines();count=len([x for x in clock if x.strip()]);start=datetime.strptime(job[:15],'%Y%m%d-%H%M%S').replace(tzinfo=timezone.utc)
 possible=[{'name':w['name'],'home':w['home'],'lastUsed':w['lastUsed']} for w in ws if w.get('home')=='mac13' and w.get('name','').lower().startswith('lw') and w.get('lastUsed') and start<=datetime.fromisoformat(w['lastUsed'].replace('Z','+00:00'))<=start+timedelta(minutes=30)]
 samples=[{'index':i,'sha256':sha(local/name)} for i,name in [(0,'首帧.png'),(count//2,'中帧.png'),(count-1,'末帧.png')]]
 rows.append({'id':sid,'metadata_job_candidates':[{'source_job':job,'receipt_sha256':None,'cycle_metadata_SHA256':{n:sha(local/n) for n in ['done.json','probe.json','frames.jsonl']},'frame_count':count,'source_job_explicitly_bound':True,'workspace_candidates':possible,'saved_PNG_samples':samples}],'legacy_deleted_ZIP':r['original_frames'],'local_evidence':str(local)})
original=read(Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/余19原workspace续查/plan.json'));row=next(r for r in original['rows'] if r['id']=='16027');p=Path(scope['16027']['manifest']).parent/'原证据/16027/中帧.png';assert p.is_file()
for c in row['metadata_job_candidates']:c['accepted_saved_PNG_SHA256']=sha(p)
rows.append(row);(D/'plan.json').write_text(json.dumps({'rows':rows,'accepted_saved_PNG_binding':True,'E_written':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'plan':str(D/'plan.json'),'ids':[r['id'] for r in rows],'workspace_candidates':[sum(len(c['workspace_candidates']) for c in r['metadata_job_candidates']) for r in rows]},ensure_ascii=False))
