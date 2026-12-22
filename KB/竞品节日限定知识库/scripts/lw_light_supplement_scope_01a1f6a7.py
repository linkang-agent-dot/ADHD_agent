"""Persist human three-timepoint cover screening additions; a risk candidate is not a proof of wrong original color."""
import json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'LW角色发黑_01a1f6a7/冲刺_1356';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
groups={
1:['16063','16127','16072'],
2:['16115','16143','16091','16141','16077','16094'],
3:['16007','10019','16152','16153'],
4:['16158','16165','16169','16174','16178','16181','16182','16191'],
5:['16194','16199','16200','16203','16207','16208','16212','16217','16221'],
6:['16227','16230','16231','16232','16235'],
7:['16252','16255','16258','16265','16271','16284'],
8:['16285','16286','16287','16289','16295','16296','16299','16309','16313','16036','16037'],
9:['16049','16064','16087','16039'],10:[]}
index=read(E/'其他182原封面抽看/index.json');byid={r['id']:r for r in index['records']};ids=[sid for group in groups.values() for sid in group];assert len(ids)==len(set(ids));assert set(ids)<=set(byid)
records=[];scope={r['id']:r for r in read(E/'approved_scope.json')['records']};supported={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent','SignalReceiver'}
for sheet,group in groups.items():
 for sid in group:
  row=byid[sid];assert row['sheet']==sheet;old=scope[sid]['approved_record'];req=Path(old['cover']['path']).parent.parent/'原证据'/sid/'capture_request.json';block=[];cfg=None
  if req.is_file():
   cfg=read(req)
   if cfg.get('expectedDirectors')!=1:block.append('non-single original Timeline')
   if set(cfg.get('originalScripts',[]))-supported:block.append('original script route:'+','.join(sorted(set(cfg['originalScripts'])-supported)))
  else:block.append('original request not at approved media evidence path; bind to accepted metadata before staging')
  records.append(dict(row,visual_review='Viewed original cover at1/6,1/2,5/6; body appears unusually dark relative to bright particles/base. Candidate only, original dark palette not ruled out.',request=str(req) if req.is_file() else None,request_sha256=sha(req) if req.is_file() else None,host_route_blockers=block,current_APK_compatible=not block,old_manifest=scope[sid]['manifest']))
m={'at':datetime.now().astimezone().isoformat(),'goal':'Catch black character bodies hidden by bright effects/base in global mean; preserve original art and require old/new review before replacement.','original_scope':280,'original_priority98_unchanged':True,'outside98_covers_reviewed':182,'cover_times_fraction':[1/6,1/2,5/6],'supplement_candidate_count':len(ids),'candidate_ids':ids,'remaining_no_obvious_issue_in_cover_only':182-len(ids),'full_cycle_or_client_color_validation':False,'records':records,'leader_verdict':'pending','formal_replacement':0}
p=D/'筛外182_视觉补列候选.json';p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'additional_candidates':len(ids),'ids':ids,'compatible':sum(r['current_APK_compatible'] for r in records),'deferred':[{'id':r['id'],'reason':r['host_route_blockers']} for r in records if r['host_route_blockers']],'proof':str(p)},ensure_ascii=False))
