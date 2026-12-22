"""Replace only explicitly approved covers, retaining all prior full media and provenance."""
import argparse,copy,json
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');O=C/'native_appearance_overlays.json'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
    global O
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');ap.add_argument('--overlay-file',type=Path,default=O);a=ap.parse_args();O=a.overlay_file;e=a.evidence_dir;scope=read(e/'approved_scope.json');part=read(e/'keys.json');assert part['scope_SHA']==sha(e/'approved_scope.json');source=Path(scope['source_manifest_snapshot']);assert sha(source)==scope['source_manifest_snapshot_SHA'];master=read(source);keys=set(scope['approved_keys']);rows=[r for r in master['records'] if r['key'] in keys];assert len(rows)==len(keys)==part['expected_count'] and set(part['keys'])==keys
    raw=O.read_bytes();over=json.loads(raw);checks={str(source):sha(source)};actions=[]
    def file(info,gif=False):
        p=Path(info['path']);h=sha(p);assert h==info['sha256'];checks[str(p)]=h;v={'path':str(p),'sha256':h,'bytes':p.stat().st_size}
        if gif:
            with Image.open(p) as im:
                ms=0
                for i in range(im.n_frames):im.seek(i);ms+=im.info.get('duration',0)
                v.update(width=im.width,height=im.height,frames=im.n_frames,duration_ms=ms)
            if info.get('duration_ms') is not None:assert ms==info['duration_ms']
        return v
    for row in rows:
        key=row['key'];out=copy.deepcopy(over[key]);assert out['native_resource_key']==row['configured_root'] and row['qualified'] and row['has_dynamic']=='是'
        old_picture=copy.deepcopy(out['preview_image']);old=file(old_picture,True);cover=file(row['cover'],True);original_source=file(row['original_source']);assert cover['duration_ms']==6000 and cover['bytes']<=3*2**20 and row['cover']['speed']==1
        prior=copy.deepcopy(out['additional_preview_media']);full_id='lw-half-full-'+row['id'];video_id='lw-half-video-'+row['id'];full=next(v for v in prior if v['id']==full_id);video=next(v for v in prior if v['id']==video_id);detail=file(full,True);video_file=file(video)
        same_render=full['sha256']==row['details']['sha256'] and video['sha256']==row['original_render_frames_mp4']['sha256'];note='原资源高光6秒节选；既有全长GIF和原视频保持原版本。'+('封面与既有长版来自不同渲染批次，均绑定同一原root，来源分别保留。' if not same_render else '')
        approval=Path(scope['authority']['leader_dispatch']);checks[str(approval)]=sha(approval)
        proof={'schema':'approved_cover_only_revision_v1','source_key':key,'configured_root':row['configured_root'],'source_prefab':original_source,'source_root_path_id':str(row['source_root_path_id']),'source_manifest':{'path':str(source),'sha256':sha(source)},'approval':{'path':str(approval),'sha256':sha(approval)},'source_job':row['source_job'],'camera':row['camera'],'render_source':row['render_source'],'excerpt_start_seconds':row['cover_excerpt_start_seconds'],'duration_seconds':6,'same_render_as_retained_full':same_render,'cover_source_full_reference':row['details'],'cover_source_video_reference':row['original_render_frames_mp4'],'retained_full_sha256':full['sha256'],'retained_video_sha256':video['sha256'],'prior_cover_sha256':old['sha256'],'scope':note}
        warning=old_picture.get('quality_warning','')
        if scope.get('cover_warning_policy')=='explicit':
            warning='主体偏小·待重取景' if row['id'] in scope['quality_warning_ids'] else ''
            proof['warning_revision']={'prior':old_picture.get('quality_warning',''),'current':warning,'authority':scope['authority_label']}
        label=row['cover_label'].replace('主体偏小·待重取景','').strip(' ·')+(' · '+warning if warning else '')
        description=old_picture.get('description','')
        if not warning and scope.get('cover_warning_policy')=='explicit':description=description.replace('主体偏小·待重取景','');note+=' 本次封面偏小标签依本次批准解除；旧来源备注只对应历史版本。'
        out['preview_image']={**old_picture,**{k:cover[k] for k in ['path','sha256','width','height','frames']},'label':label,'description':description+' '+note,'quality_warning':warning}
        out['cover_replacement_proof']=proof
        out['approved_cover_excerpt']={**out.get('approved_cover_excerpt',{}),'approved':True,'authority':scope['authority_label'],'wholecycle':False,'complete_original_cycle_approved':False,'speed_multiplier':1.0,'duration_seconds':6,'source_kind':'original_resource_excerpt','start_seconds':row['cover_excerpt_start_seconds'],'full_emitter_interval_detail_seconds':detail['duration_ms']/1000,'full_interval_label':'既有全长展示区间'}
        history_id='lw-cover-history-'+row['id']+'-'+old['sha256'][:12];history={'id':history_id,**old,'mime':'image/gif','label':'历史封面 · 高光替换前','scope':'原批准旧封面保留历史；全长与视频不变。','source_kind':'historical_approved_cover','source_evidence':{'original_world_proof':out['original_world_proof'],'prior_cover_excerpt':over[key].get('approved_cover_excerpt')}}
        assert not any(v['id']==history_id for v in prior);out['additional_preview_media']=prior+[history];assert out['additional_preview_media'][:len(prior)]==prior;assert out['original_world_proof']==over[key]['original_world_proof'];over[key]=out
        actions.append({'key':key,'name':row['name'],'root':row['configured_root'],'cover':cover,'detail':detail,'video':video_file,'cover_start_seconds':row['cover_excerpt_start_seconds'],'quality_warning':warning,'source_level':out['source_level'],'full_media_id':full_id,'full_interval_label':'既有全长展示区间','prior_cover':old,'history_media_id':history_id,'same_render_as_retained_full':same_render})
    assert O.read_bytes()==raw and sha(source)==scope['source_manifest_snapshot_SHA']
    if a.apply:
        backup=e/'overlay_before.json';assert not backup.exists();backup.write_bytes(raw);tmp=O.with_suffix('.json.next');tmp.write_text(json.dumps(over,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(O)
    packet={'result':'PASS','applied':a.apply,'mode':'cover_replacement','new_A_B_C':[0,0,0],'approved_dispatch_count':len(rows),'attached_subset':len(rows),'approved_remaining_after_batch':0,'keys':[v['key'] for v in actions],'actions':actions,'source_SHA':checks,'immutable_manifest':str(source),'all_prior_full_and_videos_retained':True};(e/('attachment.json' if a.apply else 'attachment-plan.json')).write_text(json.dumps(packet,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'result':'PASS','applied':a.apply,'cover_count':len(rows),'full_and_videos_unchanged':True,'different_cover_render_ids':[v['key'] for v in actions if not v['same_render_as_retained_full']]},ensure_ascii=False))
if __name__=='__main__':main()
