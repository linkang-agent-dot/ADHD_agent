"""Submit one readable replacement cover, retaining exact old full-interval details and closed30 exclusion."""
import copy,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw
from ss_scope_guard_01a1f316_20261120 import validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
sid='29201178';validate_ids([sid]);source=E/'原生输入/ss_retake4_cover6_v5_1325';O=E/'导出作业/20261120-052606-4de3ec/out';N=E/'原生作业/20261120-052203-f770d1';notes=read(A/'批量逐组自验.json')['RET4'];assert notes['accepted_ids']==[sid] and len(notes['held_ids'])==3
for job,kind in [('20261120-052203-f770d1','原生作业'),('20261120-052606-4de3ec','导出作业')]:
 p=E/kind/job;assert read(p/'job_status.json')['state']=='passed' and read(p/'source_verify.json')['matches']
receipt=read(N/'out/receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after']
short=next(r for r in read(O/'manifest.json')['records'] if r['id']==sid);assert short['max_exact_magenta_pixels']==short['max_foreground_edge_pixels']==0 and short['max_motion_pixels']>0
cover=copy.deepcopy(short['cover']);cover['path']=str(O/cover['path']);assert sha(Path(cover['path']))==cover['sha256'] and cover['bytes']<=3*2**20 and cover['duration_ms']==6000
run=next(r for r in read(source/'batch.json')['runs'] if r['id']==sid);old=run['original_full_capture_record'];rec=copy.deepcopy(old)
for key in ['detail','mp4','original_frames']:assert sha(Path(old[key]['path']))==old[key]['sha256']
oldcfg=read(Path(old['source_native_input'])/'requests'/(sid+'-cycle.json'));newcfg=read(source/'requests'/(sid+'-cycle.json'));assert oldcfg['rootPath']==newcfg['rootPath'] and oldcfg['cameraEuler']==newcfg['cameraEuler'] and oldcfg['bundles']==newcfg['bundles'] and newcfg['seconds']==6
at=datetime.now().astimezone().isoformat();D=A/'回补报审_1178近景封面_1335';assert not D.exists();D.mkdir()
rec.update(cover=cover,qualified=True,self_visual_review='passed_replacement_cover_with_original_full_details',self_review_at=notes['reviewed_at'],self_review_note=notes['note'],leader_verdict='pending',ready_for_gallery=False,cover_label='另次6秒原速近景节选',cover_note='封面为新V5原生6秒近景；详情保留原19秒全区间宽景，不宣称全周期尺度已修好。',cover_source_native_job='20261120-052203-f770d1',cover_source_encode_job='20261120-052606-4de3ec',cover_source_native_input=str(source),cover_capture_request_sha256=sha(source/'requests'/(sid+'-cycle.json')),cover_native_frame_count=72,cover_start_native_frame=short['cover_start_native_frame'],cover_selection=short['cover_selection'],cover_host_provenance=read(source/'input.json'),full_details_original_record=old,replaces_rejected_combined_media_sha256=old['combined_media_sha256'],pending_finish_owner='01a1f316',delegated_to=None)
rec['warnings']=list(dict.fromkeys(old.get('warnings',[])+notes['warnings'][sid]));rec['combined_media_sha256']=hashlib.sha256(''.join(rec[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest()
write(D/'逐款JSON'/f'{sid}.json',rec);manifest={'at':at,'ids':[sid],'records':[rec],'configuration_count':1,'self_reviewed_count':1,'leader_pending_count':1,'ready_for_gallery':False,'new_A_B_C':[0,0,0],'kind':'Replacement cover only, original complete detail media unchanged. Not new skin or approved-version mutation.','source_native_job':'20261120-052203-f770d1','source_encode_job':'20261120-052606-4de3ec','held_other_ids':['29201189','29201190','29201052'],'global_approved30_excluded':True,'source_GIF_contact_sheet':str(O/'cover_decoded_contact.png'),'source_native_contact_sheet':str(O/'native_contact.png')};write(D/'manifest.json',manifest)
sheet=Image.new('RGB',(800,340),(85,97,111));draw=ImageDraw.Draw(sheet)
for x,info,title in [(0,old['cover'],'old rejected cover'),(400,cover,'new native 6s cover')]:
 im=Image.open(info['path']).convert('RGB');im.thumbnail((380,300));sheet.paste(im,(x+(400-im.width)//2,30+(300-im.height)//2));draw.text((x+10,8),title+' '+str(info['size']),fill='white')
sheet.save(D/'1178旧新封面对比.png')
for stem in ['cover_decoded_contact','native_contact']:
 with Image.open(O/(stem+'.png')) as im:im.crop((0,0,im.width,270 if stem=='cover_decoded_contact' else 225)).save(D/(stem+'_1178.png'))
(D/'README.md').write_text('# 只报回补1178：新近景封面＋旧完整详情\n\n精确ID仅29201178，已实际看新原生五点与最终GIF四点，主体完整可辨；封面6秒≤3MiB。新封面原速、原Shader/PS/Animator、原bundle不变，复用原V5像素取景。原19秒全区间详情GIF/MP4/PNG SHA逐字节保留，新封面来自独立6秒原生录制，明确节选，不宣称全周期尺度修好。\n\n这是原被退回ID的封面回补，ready=false待leader，不计新增皮肤/A/B/C，不包含已批30个ID。1189/1190/1052也已同批重试，但实际GIF仍主体偏小，继续阻塞，不拿作业passed或偏小标签放行。原冻结旧报审和媒体保留，网页未改。新旧对比与接触表同目录。\n',encoding='utf-8')
root=read(A/'manifest.json');records={r['id']:r for r in root['records']};records[sid]=rec;root.update(at=at,records=list(records.values()));write(A/'manifest.json',root)
pointer=read(A/'当前剩余.json');snapshot=read(Path(pointer['manifest']));remaining=[r for r in snapshot['records'] if r['id']!=sid];assert len(remaining)==129;S=A/'当前剩余_1178近景回补';assert not S.exists();S.mkdir()
for r in remaining:write(S/'逐款JSON'/(r['id']+'.json'),r)
snapshot.update(at=at,self_verified_count=24,own_leader_pending_count=24,remaining_count=129,ids=[r['id'] for r in remaining],records=remaining);write(S/'manifest.json',snapshot);write(A/'当前剩余.json',dict(pointer,at=at,manifest=str(S/'manifest.json'),sha256=sha(S/'manifest.json'),remaining=129,own_pending_review=24))
pending=[r for r in records.values() if r['id'] in set(read(A/'最终口径_0921.json')['own_ids']) and r.get('qualified')];assert len(pending)==24;index=A/'待审索引_1178回补后24款/manifest.json';write(index,{'at':at,'ids':[r['id'] for r in pending],'records':pending,'leader_pending_count':24,'ready_for_gallery':False,'new_A_B_C':[0,0,0]});write(A/'当前待审索引.json',{'manifest':str(index),'count':24,'approved30_excluded':True})
reg=read(A/'批量原生作业.json');reg['jobs']['RET4'].update(released=True,native_status='passed',encode_status='passed',tool_uninstalled=True,viewer_present_after=False,visual_pass_ids=[sid],visual_held_ids=manifest['held_other_ids']);write(A/'批量原生作业.json',reg)
statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile);assert len(state['qualified_events'])==250;state.update(checkpoint_at=at,SS_own_assigned_self_verified_ids=[r['id'] for r in pending],SS_own_leader_pending_count=24,SS_retake1178_manifest=str(D/'manifest.json'),phase='1178近景封面已自验回补待leader，完整19秒详情保留；1189/1190/1052同批重试仍偏小阻塞。前157 VN2两根052609-e8a79e在录；已批30关闭，新增0。');write(statefile,state)
print(json.dumps({'manifest':str(D/'manifest.json'),'SHA256':sha(D/'manifest.json'),'id':sid,'cover_MiB':round(cover['bytes']/2**20,3),'cover_ms':cover['duration_ms'],'full_details_unchanged':True,'own_pending':24,'remaining':129,'held':manifest['held_other_ids'],'new_A_B_C':[0,0,0]},ensure_ascii=False))
