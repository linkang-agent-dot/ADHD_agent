"""Stage original-speed six-second camera excerpts; original full intervals remain separate details."""
import copy,hashlib,json,os,shutil
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
ids=['29201178','29201189','29201190','29201052'];validate_ids(ids);source=E/'原生输入/ss_bulk_004_v4';frozen=E/'原生输入/ss_pixel1472_v5_1015';identity=read(source/'input.json');graphpath=Path(identity['original_PPtr_closure']);assert sha(graphpath)==identity['original_PPtr_closure_sha256'];graph=read(graphpath);rows=[r for r in graph['records'] if r['id'] in ids];assert len(rows)==4 and all(r['all_original_PPtrs_resolved'] and not r['unsupported_MonoBehaviour'] for r in rows)
D=E/'原生输入/ss_retake4_cover6_v5_1325';assert not D.exists();D.mkdir();(D/'requests').mkdir();(D/'original-bundles').mkdir();bids={bid for r in rows for bid in r['logical_bundle_ids']}
for bid in bids:os.link(source/'original-bundles'/(str(bid)+'.unity3d'),D/'original-bundles'/(str(bid)+'.unity3d'))
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py']:os.link(frozen/name,D/name)
shutil.copytree(frozen/'runtime-source',D/'runtime-source');base=read(frozen/'input.json');assert sha(D/'SsOriginalCapture.apk')=='03b1bf5797056a3314705535f621387dbd7845f9abd056ee7451a5d7c01a7a3c'
root={r['id']:r for r in read(A/'manifest.json')['records']};runs=[]
for sid in ids:
 full=copy.deepcopy(root[sid]) if sid in root else read(E/'导出作业/20261120-033405-9eb80d/out/29201052/record.json')
 if sid=='29201052':
  for key in ['cover','detail','mp4','original_frames']:full[key]['path']=str(E/'导出作业/20261120-033405-9eb80d/out'/full[key]['path'])
 for label in ['diagnostic','cycle']:
  cfg=read(source/'requests'/(sid+'-'+label+'.json'));original_seconds=cfg['seconds'];cfg.update(seconds=6,pixelFit=True,padding=1.12,evidencePurpose='separate_cover_6s_original_speed_excerpt_not_full_interval',original_full_interval_seconds=full['native_interval_seconds'],full_details_source={k:full[k] for k in ['detail','mp4','original_frames']});write(D/'requests'/(sid+'-'+label+'.json'),cfg)
 runs.append({'id':sid,'seconds':6,'purpose':'cover_only_6s_original_speed_excerpt_not_full_interval','original_full_interval_seconds':full['native_interval_seconds'],'source_original_request_seconds':original_seconds,'full_details_source':{k:full[k] for k in ['detail','mp4','original_frames']},'original_full_capture_record':full,'original_bundle_count':next(r['bundle_count'] for r in rows if r['id']==sid),'strict_all_emitters_loop_claim':False})
newgraph=copy.deepcopy(graph);newgraph.update(records=rows,union_bundle_ids=sorted(bids),union_bundle_count=len(bids));gp=D/'original_object_closure.json';write(gp,newgraph);base.update(revision=D.name,original_PPtr_closure=str(gp),original_PPtr_closure_sha256=sha(gp),parent_full_source_input=str(source),parent_full_source_input_sha256=sha(source/'input.json'),authority='leader09:32 exact4 body-small retake; separate6s source-speed close cover, full original details retained; no approved ID reencoded',cover_only_not_full_cycle=True);write(D/'input.json',base);write(D/'batch.json',{'runs':runs,'scope_note':'Only four unapproved existing-native IDs, camera retake only. Six-second capture is not original full interval.'})
size=sum(p.stat().st_size for p in D.rglob('*') if p.is_file());report={'ids':ids,'input':str(D),'APK_SHA256':sha(D/'SsOriginalCapture.apk'),'logical_bundles':len(bids),'input_file_bytes':size,'input_file_MiB':round(size/2**20,2),'request_seconds_per_id':6,'full_details_preserved':True,'new_A_B_C':[0,0,0],'native_job':None,'cover_note_required':'封面另次6秒原速近景节选；完整原区间宽景详情保留'};write(A/'退回重取景4_0932_计划.json',report);print(json.dumps(report,ensure_ascii=False))
