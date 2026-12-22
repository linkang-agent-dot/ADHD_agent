"""Bind an explicit leader approval to exact frozen media; approval never creates an A event."""
import argparse,json,hashlib,copy,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_Nova重试_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--expected-sha',required=True);ap.add_argument('--ids',required=True);ap.add_argument('--small',default='');ap.add_argument('--dispatch-time',required=True);ap.add_argument('--output',required=True);a=ap.parse_args();ids=a.ids.split(',');small=set(a.small.split(',')) if a.small else set();source=a.source.resolve();D=A/a.output;assert source.is_relative_to(A) and source.is_file() and sha(source)==a.expected_sha and not D.exists();assert D.parent==A and len(ids)==len(set(ids))==10 and small<=set(ids)
m=read(source);assert set(m['ids'])==set(ids) and m['configuration_count']==10 and not m['ready_for_gallery'];byid={r['id']:r for r in m['records']};assert set(byid)==set(ids);at=datetime.now().astimezone().isoformat();first=A/'leader已批_批01_0827/manifest.json';firstsha=sha(first);firstm=read(first);assert firstm['ready_for_gallery'];oldroot=read(A/'manifest.json');oldrootsha=sha(A/'manifest.json');statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile);events_before=copy.deepcopy(state['qualified_events']);merged11=A/'剩余11_合并报审_0922/manifest.json';merged11sha=sha(merged11)
keys=['cover','details','original_render_frames_mp4','original_frames'];records=[]
for sid in ids:
 r=copy.deepcopy(byid[sid]);assert r['qualified'] and r['max_exact_magenta_pixels']==0 and r['max_foreground_edge_pixels']==0
 for key in keys:
  p=Path(r[key]['path']);assert p.is_file() and sha(p)==r[key]['sha256'];assert p.stat().st_size==r[key]['bytes']
 assert r['cover']['bytes']<=3*2**20 and r['cover']['duration_ms']<=6000;combined=hashlib.sha256(''.join(r[k]['sha256'] for k in keys).encode()).hexdigest();assert combined==r['combined_media_sha256']
 r.update(leader_verdict='通过',ready_for_gallery=True,leader_approval_time=a.dispatch_time,leader_approval_received_at=at,approval_source_manifest=str(source),approval_source_manifest_sha256=a.expected_sha,leader_acceptance_receipt=str(D/'验收回执.json'))
 if sid in small:r['warnings']=list(dict.fromkeys(r.get('warnings',[])+['主体偏小·待重取景']))
 records.append(r);print('MEDIA_SHA_BOUND '+sid,flush=True)
formal=copy.deepcopy(m);formal.update(at=at,ids=ids,records=records,leader_dispatch_time=a.dispatch_time,leader_verdict='通过',leader_accepted_count=10,leader_pending_count=0,ready_for_gallery=True,new_A_B_C=[0,0,0],newly_leader_approved_count=10,original_batch_production_A_B_C=m.get('new_A_B_C'),source_frozen_manifest=str(source),source_frozen_manifest_sha256=a.expected_sha,leader_original_verdict='批02精确10通过；16070主体偏小待重取景；16088原双Director救回。',approval_only_no_new_render=True)
receipt={'at_recorded':at,'dispatch_time':a.dispatch_time,'ids':ids,'source_manifest':str(source),'source_manifest_sha256':a.expected_sha,'approved_combined_media_sha256':{r['id']:r['combined_media_sha256'] for r in records},'warnings_added':{sid:['主体偏小·待重取景'] for sid in small},'no_approval_inheritance_to_new_media':True,'new_A_B_C':[0,0,0],'source_report_or_media_modified':False,'website_modified':False};D.mkdir();(D/'逐款JSON').mkdir()
(D/'manifest.json').write_text(json.dumps(formal,ensure_ascii=False,indent=2),encoding='utf-8');(D/'验收回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
for r in records:(D/'逐款JSON'/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
for p in source.parent.iterdir():
 if p.is_file() and p.suffix.lower()=='.png':shutil.copyfile(p,D/p.name)
(D/'README.md').write_text('# Nova批02：leader已批10\n\n精确ID：'+','.join(ids)+'。批准时间'+a.dispatch_time+'，回执补达后按原冻结媒体SHA落盘。16070保“主体偏小·待重取景”，16088保原空根Director/原自动子Timeline说明。\n\n仅本manifest所绑定版本ready=true；不改旧报审/媒体、不把批准再计新增A、不继承到后续V28重录。16079不在本批，仍是原色点G5待判。\n',encoding='utf-8')
aggregate=A/'leader已批_汇总';assert not aggregate.exists();aggregate.mkdir();allrecords=copy.deepcopy(firstm['records'])+records;assert len({r['id'] for r in allrecords})==20
for r in allrecords:
 if r['id'] in ['16035','16218','16070']:r['warnings']=list(dict.fromkeys(r.get('warnings',[])+['主体偏小·待重取景']))
 assert r['ready_for_gallery'] and r['leader_verdict']=='通过'
allm={'at':at,'game':'Last War','ids':[r['id'] for r in allrecords],'records':allrecords,'configuration_count':20,'appearance_count':20,'leader_accepted_count':20,'ready_for_gallery':True,'new_A_B_C':[0,0,0],'approval_sources':[{'manifest':str(first),'sha256':firstsha},{'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json')}],'unapproved_16079_excluded':True,'website_modified':False};(aggregate/'manifest.json').write_text(json.dumps(allm,ensure_ascii=False,indent=2),encoding='utf-8');(aggregate/'README.md').write_text('# Nova重试：当前已批20\n\n[现行已批manifest](manifest.json)，按原媒体组合SHA绑定。首批08:27、批02 08:34，两批各10；16035/16218/16070保主体偏小标签。16088保原双Director拓扑。16079独立G5待判，不在本汇总，不计通过。后续V28或其他新版本须重新报审。批准新增A/B/C=0/0/0，未改网页。\n',encoding='utf-8')
assert sha(A/'manifest.json')==oldrootsha;existing={r['id']:r for r in oldroot['records']}
for r in records:assert existing[r['id']]['combined_media_sha256']==r['combined_media_sha256'];existing[r['id']]=r
oldroot.update(at=at,records=list(existing.values()),leader_accepted_count=sum(r.get('leader_verdict')=='通过' and r.get('ready_for_gallery') for r in existing.values()),leader_pending_count=sum(r.get('qualified') and r.get('leader_verdict')!='通过' for r in existing.values()),pending_G5_count=1,ready_for_gallery=False,status='20_approved_1_G5_pending',approved_manifest=str(aggregate/'manifest.json'),approved_manifest_sha256=sha(aggregate/'manifest.json'),new_A_B_C=[0,0,0],latest_update_kind='leader approval only; no new media');assert oldroot['leader_accepted_count']==20; (A/'manifest.json').write_text(json.dumps(oldroot,ensure_ascii=False,indent=2),encoding='utf-8')
state.update(Nova_leader_approved_ids=allm['ids'],Nova_approval_recorded_at=at,Nova_approved_manifest=str(aggregate/'manifest.json'));assert state['qualified_events']==events_before;statefile.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');assert read(statefile)['qualified_events']==events_before
p=A/'README.md';s=p.read_text(encoding='utf-8-sig');s='# 当前leader批准：两批20；余16079待判\n\n08:34批02补达已落[正式回执](leader已批_批02_0834/manifest.json)，本批精确'+','.join(ids)+'。16070保主体偏小待重取景。与08:27首10合并为[现行已批20](leader已批_汇总/manifest.json)。批准新增A/B/C=0/0/0；原报审、原媒体及剩余11历史合并表冻结不改。16079仍待G5判定，不计通过。下文为批准补达前历史状态，以本节为准。\n\n---\n\n'+s;p.write_text(s,encoding='utf-8')
p=R/'scripts/ss_current_handover_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig');old='Nova首10于08:27已批，余10+16079 G5已合并剩余11_合并报审_0922，待leader。';assert s.count(old)==1;s=s.replace(old,'Nova于08:27/08:34两批累计20已批，现行取LW_Nova重试_01a1f316/leader已批_汇总/manifest.json；16079仍独立G5待判。剩余11_合并报审_0922为批准补达前冻结历史，未改写。');p.write_text(s,encoding='utf-8')
p=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');lines=p.read_text(encoding='utf-8-sig').splitlines()
for i,s in enumerate(lines):
 if s.startswith('- [LW原Nova21重试'):lines[i]='- [LW原Nova21重试及批准11-20](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/LW_Nova重试_01a1f316/README.md)：08:27/08:34各精确10累计20已批，正式汇总ready=true仅绑定原媒体版本；16035/16218/16070保主体偏小标签，16088原双Director已批。16079原1点RGB旗标仍G5待判，未涂点/未计合格；批准不重复计A，新V28版本不继承。'
p.write_text('\n'.join(lines)+'\n',encoding='utf-8');p=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');lines=p.read_text(encoding='utf-8-sig').splitlines();matched=[]
for i,s in enumerate(lines):
 if s.startswith('- **LW Nova重试首10原链已批**'):
  matched.append(i);lines[i]='- **LW Nova重试两批20原链已批** → leader11-20 08:27/08:34各精确10，现行IDs/组合媒体SHA见汇总；16035/16218/16070保主体偏小待重取景。V23原Nova程序集Counter、原APK Apply Shader字节、原UV/apply逐保存帧和64像素原生背景校准，精确依赖闭合后复用；原Counter无同节点Renderer保原判断不伪造。16047保原17s Default；16088以冻结V25保原空根Director+原自动子Timeline双拓扑，不删导演/不补clip，已批但不泛套其他根。高光6s≤3MiB、完整区间详情，短凤凰补看GIF峰值。16079原RGB单点仅G5待判，不涂点/不计合格。批准另出精确ID+4媒体SHA回执，冻结报审不改，新V28等版本不继承，批准不重复计A。入口=C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/LW_Nova重试_01a1f316/leader已批_汇总/README.md。（2026-11-20）'
assert len(matched)==1;p.write_text('\n'.join(lines)+'\n',encoding='utf-8');assert sha(source)==a.expected_sha and sha(first)==firstsha and sha(merged11)==merged11sha
print(json.dumps({'approved_batch_manifest':str(D/'manifest.json'),'approved_batch_sha256':sha(D/'manifest.json'),'approved_total':20,'current_approved_manifest':str(aggregate/'manifest.json'),'unresolved':['16079'],'new_A_B_C':[0,0,0],'events_unchanged':True,'frozen_reports_unchanged':True},ensure_ascii=False))
