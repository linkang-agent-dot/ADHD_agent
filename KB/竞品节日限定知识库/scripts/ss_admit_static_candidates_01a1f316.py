"""Apply explicit static-delivery admission; preserve source pixels and pending approval."""
import argparse,copy,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from ss_scope_guard_01a1f316_20261120 import validate_ids

R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
STATE=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')

ap=argparse.ArgumentParser()
ap.add_argument('--source',required=True);ap.add_argument('--output',required=True);ap.add_argument('--authority',required=True)
args=ap.parse_args();source=Path(args.source);out=Path(args.output)
assert out.drive.upper()=='D:' and not (out/'执行核对.json').exists()
assert shutil.disk_usage('D:/').free>=5*2**30
src=read(source);ids=[str(x['id']) for x in src['records']]
assert len(ids)==len(set(ids)) and len(ids)>=10
validate_ids(ids)
scope=read(A/'本窗当前_范围与进度.json');prior_ids=set(scope['leader_pending_ids'])
assert not set(ids)&prior_ids,'Already self-qualified/pending: never recount'
state=read(STATE);existing_keys={e['key'].lower() for e in state['qualified_events']}
assert not any('state_of_survival-skin-'+sid in existing_keys for sid in ids)
pointer=read(A/'当前待审索引.json');prior_manifest=Path(pointer['manifest'])
assert sha(prior_manifest)==pointer['sha256']
prior=read(prior_manifest);assert {x['id'] for x in prior['records']}==prior_ids
assert set(ids)|prior_ids==set(scope['ids']),'Admission must cover exactly the current remaining own scope'
for row in src['records']:
    assert row['body_self_review_passed'] and row['dynamic_qualified'] is False
    for k in ['cover','original_first_frame']:
        f=Path(row[k]['path']);assert f.is_file() and sha(f)==row[k]['sha256'] and f.stat().st_size==row[k]['bytes']

out.mkdir(parents=True,exist_ok=True)
for f in [A/'本窗当前_范围与进度.json',A/'当前待审索引.json',A/'当前剩余.json',A/'静态默认形态16_待准入_当前.json',A/'manifest.json',STATE]:
    (out/('previous_'+f.name)).write_bytes(f.read_bytes())
authority=out/'静图准入口径_用户转交.md';authority.write_text(args.authority+'\n',encoding='utf-8')
at=datetime.now().astimezone().isoformat();records=[]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
sheet=Image.new('RGB',(1360,360*((len(ids)+3)//4)),(244,244,244));draw=ImageDraw.Draw(sheet)
for i,item in enumerate(src['records']):
    row=copy.deepcopy(item);sid=str(row['id']);dest=out/sid;dest.mkdir(exist_ok=True)
    for k,n in [('cover','cover_static.png'),('original_first_frame','original_first.png')]:
        original=Path(row[k]['path']);target=dest/n;shutil.copyfile(original,target)
        assert sha(target)==row[k]['sha256'];row[k]['path']=str(target)
    combined=hashlib.sha256(json.dumps({k:row[k]['sha256'] for k in ['cover','original_first_frame']},sort_keys=True).encode('utf-8')).hexdigest()
    row.update(category='A主城',media_kind='static_native_preview',qualified=True,static_qualified=True,dynamic_qualified=False,ready_for_gallery=False,leader_verdict='pending',label='原资源默认形态静图·动态未证',admission_decision_pending=False,visual_approval_pending=True,admission_authority=str(authority),admission_authority_sha256=sha(authority),combined_media_sha256=combined,new_A_B_C=[1,0,0],new_dynamic_A_B_C=[0,0,0],requested_admission='静图准入口径已明确；等待本清单精确ID及图片视觉验收',source_static_candidate_manifest=str(source),source_static_candidate_manifest_sha256=sha(source))
    write(dest/'manifest.json',row);records.append(row)
    col=i%4;rr=i//4;draw.text((col*340+5,rr*360+4),sid+' '+row.get('name',''),font=font,fill=(0,0,0))
    with Image.open(row['cover']['path']) as im:
        im=im.convert('RGB');im.thumbnail((320,320));sheet.paste(im,(col*340+(340-im.width)//2,rr*360+28+(320-im.height)//2))
contact=out/'静图16_ID名称接触表.png';sheet.save(contact)
manifest=out/'manifest.json'
write(manifest,{'at':at,'ids':ids,'records':records,'configuration_count':len(ids),'qualified_count':len(ids),'static_qualified_count':len(ids),'dynamic_qualified_count':0,'leader_pending_count':len(ids),'leader_accepted_count':0,'ready_for_gallery':False,'static_admission_authorized':True,'visual_approval_pending':True,'source_manifest':str(source),'source_manifest_sha256':sha(source),'authority':str(authority),'authority_sha256':sha(authority),'contact_sheet':str(contact),'contact_sheet_sha256':sha(contact),'new_A_B_C':[len(ids),0,0],'new_dynamic_A_B_C':[0,0,0],'new_static_images':len(ids),'new_AWM_jobs':0,'new_native_renders':0,'native_pixels_repainted':False,'visual_review_basis':'Existing byte-identical original static previews contact was actually viewed; body complete, clean neutral background; not full game-client world equivalence'})
merged=out/'当前待批53_索引.json';all_ids=sorted(prior_ids|set(ids))
write(merged,{'at':at,'ids':all_ids,'records':prior['records']+records,'configuration_count':len(all_ids),'qualified_count':len(all_ids),'leader_pending_count':len(all_ids),'submitted_pending_count':len(all_ids),'own_unapproved_count':len(all_ids),'dynamic_candidate_count':len(prior_ids),'static_candidate_count':len(ids),'ready_for_gallery':False,'review_packets':[{'kind':'dynamic','path':str(prior_manifest),'sha256':sha(prior_manifest),'count':len(prior_ids)},{'kind':'static','path':str(manifest),'sha256':sha(manifest),'count':len(ids)}],'new_A_B_C':[len(ids),0,0],'new_dynamic_A_B_C':[0,0,0]})
scope.update(at=at,self_verified_ids=all_ids,self_verified_count=len(all_ids),leader_pending_ids=all_ids,leader_pending_count=len(all_ids),remaining_count=0,dynamic_pending_count=len(prior_ids),static_pending_count=len(ids),technical_helper_count=10)
write(A/'本窗当前_范围与进度.json',scope)
pointer.update(at=at,manifest=str(merged),sha256=sha(merged),count=len(all_ids),submitted_pending_count=len(all_ids),remaining_count=0,dynamic_pending_count=len(prior_ids),static_pending_count=len(ids),own_unapproved_count=len(all_ids),technical_helper_count=10)
write(A/'当前待审索引.json',pointer)
remaining=out/'当前剩余0.json';write(remaining,{'at':at,'ids':[],'records':[],'remaining_count':0,'counts':{},'own_unapproved_count':len(all_ids),'own_leader_pending_count':len(all_ids),'global_completed_count':scope['global_completed_count'],'reason':'Remaining 16 explicitly admitted as qualified static images, pending visual approval; not dynamic completion','previous_static_manifest':str(source),'new_dynamic_A_B_C':[0,0,0]})
rp=read(A/'当前剩余.json');rp.update(at=at,manifest=str(remaining),sha256=sha(remaining),remaining=0,own_pending_review=len(all_ids),counts={},static_pending_count=len(ids),technical_helper_count=10);write(A/'当前剩余.json',rp)
sp=read(A/'静态默认形态16_待准入_当前.json');sp.update(at=at,manifest=str(manifest),sha256=sha(manifest),contact_sheet=str(contact),dynamic_qualified_count=0,static_qualified_count=len(ids),admission_decision_pending=False,approval_pending=True,new_A_B_C=[len(ids),0,0]);write(A/'静态默认形态16_待准入_当前.json',sp)
root=read(A/'manifest.json');byid={str(x['id']):x for x in records};root['records']=[byid.pop(str(x['id']),x) for x in root['records']]+list(byid.values());root.update(at=at,own_unapproved_count=len(all_ids),own_unapproved_self_verified_count=len(all_ids),own_unapproved_remaining_count=0,own_assigned_leader_pending_count=len(all_ids),SS_static_pending_count=len(ids),static_review_manifest=str(manifest),static_review_manifest_sha256=sha(manifest));write(A/'manifest.json',root)
for row in records:
    state['qualified_events'].append({'at':at,'category':'A','key':'state_of_survival-skin-'+row['id'],'media_kind':'static_native_preview','static_image':True,'dynamic_qualified':False,'source_manifest':str(manifest),'source_manifest_sha256':sha(manifest),'combined_media_sha256':row['combined_media_sha256'],'first_time_qualification':True,'qualification_reason':'Explicit leader20:36 static admission; unchanged original preview passes body review, pending leader visual acceptance','new_native_render':False})
state.update(checkpoint_at=at,SS_own_assigned_self_verified_ids=all_ids,SS_own_leader_pending_count=len(all_ids),SS_own_unapproved_count=len(all_ids),SS_review_manifest=str(merged),SS_review_manifest_sha256=sha(merged),SS_remaining_manifest=str(remaining),phase=f'SS本窗{len(all_ids)}自验待leader={len(prior_ids)}动态+{len(ids)}静图；范围内未出0，静图不计动态图新增')
state['sprint'].update(own_scope=len(all_ids),pending_leader=len(all_ids),production_remaining=0,static_preview_count=len(ids),static_preview_delivery=str(manifest),technical_helper_count=10,technical_unresolved=10,first_time_qualified_this_step=len(ids),requalified_this_step=0,native_renders_this_step=0,ready_delivery=str(out/'README.md'),eta=f'本窗产出已齐：{len(prior_ids)}动态图候选+{len(ids)}合格静图均待精确验收；389封面替换另单，技术余项不重开')
write(STATE,state)
proof={'at':at,'static_qualified_ids':ids,'new_static_images':len(ids),'new_dynamic_images':0,'leader_accepted_count':0,'own_pending':len(all_ids),'own_remaining_production':0,'native_jobs':0,'qualified_event_count':len(state['qualified_events']),'manifest':str(manifest),'manifest_sha256':sha(manifest)}
write(out/'执行核对.json',proof)
assert len({e['key'].lower() for e in state['qualified_events']})==len(state['qualified_events'])
print(json.dumps(proof,ensure_ascii=False))
