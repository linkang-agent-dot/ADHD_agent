"""Exact approved native t=0 PNG, retaining partial-dynamic and diagnostic limits."""
import argparse,copy,csv,hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
from attach_ss_city_explicit_batch import refresh_stats
from attach_lw_half_explicit_subset import web_safe_integers
from verified_gallery_filter import A,C,read,write

LABEL='默认形态·部分动态未还原·原资源低分辨'
SOURCE_SHA='69dc3187fde8a4ffcbb345dbccc80031384d6bd9fd43a12f2d2de9a9336e9f0d'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');scope=read(e/'approved_scope.json');src=Path(scope['source_manifest_snapshot'])
    assert sha(src)==scope['source_manifest_snapshot_SHA']
    selected=read(src)['records'];assert len(selected)==1 and selected[0]['id']=='29201564';row=selected[0];key=row['key'];assert scope['approved_keys']==[key]
    op=C/'native_appearance_overlays.json';dp=A/'核心三类_has_dynamic_缓存扫描_20261119.json';old=op.read_bytes();old_dynamic=dp.read_bytes();overlay=json.loads(old);audit=json.loads(old_dynamic);base=next(v for v in read(A/'八款游戏皮肤索引.json')['records'] if v['key']==key);checks={str(src):sha(src)}
    def checked(info):
        p=Path(info['path']);assert p.is_file() and sha(p)==info['sha256'];checks[str(p)]=info['sha256']
        return {'path':str(p),'sha256':info['sha256'],'bytes':p.stat().st_size}
    def picture(info):
        out=checked(info)
        with Image.open(out['path']) as im:assert getattr(im,'n_frames',1)==1;out.update(width=im.width,height=im.height,frames=1,duration_ms=0)
        return out
    origin=row['source_manifest_origin'];assert origin['sha256']==SOURCE_SHA
    original_manifest=checked(origin);original_row=next(v for v in read(Path(origin['path']))['records'] if v['id']==row['id'])
    assert original_row=={k:v for k,v in row.items() if k!='source_manifest_origin'}
    assert not overlay.get(key,{}).get('original_world_proof',{}).get('leader_approved')
    cover=picture(row['cover']);full=picture(row['original_native_full_png']);frames=checked(row['original_frames']);video=checked(row['mp4']);source=checked({'path':row['source_path'],'sha256':row['source_sha256']})
    authority=Path(scope['authority']['leader_dispatch']);approval=checked({'path':str(authority),'sha256':sha(authority)})
    assert row['has_dynamic'] is True and row['media_format']=='PNG' and cover['width']==159 and cover['height']==168
    assert row['source_native_first_frame_index']==0 and row['source_time_seconds']==0 and row['no_static_full_interval_claim'] and row['source_diagnostic_record_remains_unqualified']
    assert row['all_first_frame_foreground_preserved'] and not row['pixel_resize'] and not row['pixel_recolor'] and row['original_shadows_preserved'] and not row['new_native_capture'] and not row['new_dynamic_restoration']
    with zipfile.ZipFile(frames['path']) as z:
        first=z.read('frames/frame_000000.png');raw_probe=z.read('probe.json');probe=json.loads(raw_probe)
    assert hashlib.sha256(first).hexdigest()==full['sha256']==row['source_first_png_SHA256']
    assert hashlib.sha256(raw_probe).hexdigest()==row['source_probe_sha256'] and not probe['missingScripts'] and not probe['loadErrors']
    assert probe['particles']==214 and probe['animators']==4 and probe['graphics']=='OpenGLES3' and probe['colorSpace']=='Gamma'
    with Path(base['source']).open(encoding='utf-8-sig',newline='') as f:conf=next(v for v in csv.DictReader(f) if v['InternalId']==row['id'])
    root=conf['Image']+'_kingdom';assert root==row['source_world_key']==probe['rootName']
    with Image.open(io.BytesIO(first)) as im,Image.open(cover['path']) as preview:
        crop=im.convert('RGBA').crop(tuple(row['crop_xyxy']));png=preview.convert('RGBA');assert crop.size==png.size
        assert all(p[:3]==q[:3] for p,q in zip(png.getdata(),crop.getdata()) if p[3]>0),'Original visible pixels must be preserved'
    probe_file=e/'inputs/original_probe.json';probe_file.write_bytes(raw_probe);checked({'path':str(probe_file),'sha256':row['source_probe_sha256']})
    diagnostic=checked({'path':row['source_diagnostic_manifest'],'sha256':row['source_diagnostic_manifest_sha256']})
    evidence=[{'component':'ParticleSystem / Animator','path':root,'particles':214,'animators':4,'source':source,'probe':{'path':str(probe_file),'sha256':row['source_probe_sha256']},'scope':'原根有动态；仅t=0默认形态PNG获批，完整动态/世界环境未还原'}]
    proof=web_safe_integers({'schema':'ss_explicit_default_frame_approval_v1','source_key':key,'configured_root':root,'source_manifest':original_manifest,'original_submission_record':original_row,'approval':approval,'leader_approved':True,'original_source':source,'original_frames':frames,'original_native_probe':{'path':str(probe_file),'sha256':row['source_probe_sha256']},'diagnostic_manifest':diagnostic,'original_diagnostic_qualified':False,'native_frame_index':0,'native_time_seconds':0,'partial_dynamic_unrestored':True,'accepted_native_display_interval':False,'source_flags_modified':False,'game_client_recording':False,'world_runtime_equivalence_asserted':False,'scope':LABEL})
    out=copy.deepcopy(overlay.get(key,{}));out.update(source_level='原资源原生默认形态静图',native_resource_key=root,reference_only=False,original_world_proof=proof,dynamic_review={'has_dynamic':'是','dynamic_evidence':evidence,'version':base['version']},static_preview_review={'schema':'approved_native_default_frame_v1','approved':True,'has_dynamic_preserved':True,'partial_dynamic_unrestored':True,'native_frame_index':0,'native_time_seconds':0,'approved_preview_sha256':cover['sha256'],'approval_manifest_sha256':SOURCE_SHA,'scope_label':LABEL},preview_image={**cover,'label':LABEL,'display_note':LABEL,'binding_role':'original_world_native_default_frame','binding':root,'source_model':root,'description':LABEL+'；仅原生t=0默认帧，非完整动态还原。','quality_warning':''})
    out['additional_preview_media']=copy.deepcopy(out.get('additional_preview_media',[]))+[{'id':'ss-default-frame-full-'+row['id'],**full,'mime':'image/png','label':'原生t=0完整帧·来源凭据','scope':LABEL,'source_evidence':proof},{'id':'ss-default-frame-diagnostic-'+row['id'],**video,'mime':'video/mp4','label':'原诊断MP4·完整动态未通过，仅作来源证据','scope':'原长区间黑块问题未解决；不计合格动态，不作封面。','reference_only':True,'source_evidence':proof}]
    overlay[key]=web_safe_integers(out);scan=next(v for v in audit['records'] if v['key']==key);scan.update(has_dynamic='是',dynamic_evidence=evidence,negative_evidence=[],dynamic_audit={'source':source,'asset_path':root,'scope':LABEL,'approval_scope':str(e/'approved_scope.json')})
    assert op.read_bytes()==old and dp.read_bytes()==old_dynamic
    if a.apply:
        assert not (e/'overlay_before.json').exists();(e/'overlay_before.json').write_bytes(old);(e/'dynamic_audit_before.json').write_bytes(old_dynamic);write(op,overlay);write(dp,refresh_stats(audit))
    packet={'result':'PASS','applied':a.apply,'approved_dispatch_count':1,'attached_subset':1,'approved_remaining_after_batch':0,'keys':[key],'actions':[{'key':key,'name':base['name'],'root':root,'cover':cover,'detail':full,'video':video,'quality_warning':'','role':'default_frame_static','source_level':out['source_level']}],'source_SHA':checks,'new_A_B_C':[0,0,0],'new_A_B_C_D':[0,0,0,0],'new_verified_static_appearances':1,'production_new_assets':0,'replacement_keys':[]}
    write(e/('attachment.json' if a.apply else 'attachment-plan.json'),packet);print(json.dumps({'result':'PASS','applied':a.apply,'static_admissions':1,'source_files':len(checks)}))

if __name__=='__main__':main()
