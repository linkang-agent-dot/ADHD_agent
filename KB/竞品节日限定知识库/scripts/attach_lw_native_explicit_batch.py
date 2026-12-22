"""Adapt native animation/Timeline/particle manifests using an explicit approval scope."""
import argparse,copy,json
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
from attach_lw_half_explicit_subset import web_safe_integers
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');O=C/'native_appearance_overlays.json'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir;scope=read(e/'approved_scope.json');part=read(e/'keys.json');cfg=read(e/'batch.json')
    assert part['scope_SHA']==sha(e/'approved_scope.json');source=Path(scope['source_manifest_snapshot']);assert sha(source)==scope['source_manifest_snapshot_SHA'];m=read(source);rows=[r for r in m['records'] if r['key'] in part['keys']];assert len(rows)==len(part['keys'])==part['expected_count'] and set(part['keys'])==set(scope['approved_keys'])
    original=O.read_bytes();over=json.loads(original);idx={r['key']:r for r in read(A/'八款游戏皮肤索引.json')['records']};checked={str(source):sha(source),scope['authority']['leader_dispatch']:sha(Path(scope['authority']['leader_dispatch']))}
    def file(info,gif=False):
        p=Path(info['path']);h=sha(p);assert h==info['sha256'];checked[str(p)]=h;v={'path':str(p),'sha256':h,'bytes':p.stat().st_size}
        if gif:
            with Image.open(p) as im:
                duration=0
                for i in range(im.n_frames):im.seek(i);duration+=im.info.get('duration',0)
                v.update(frames=im.n_frames,width=im.width,height=im.height,duration_ms=duration)
            assert duration==info['duration_ms']
        return v
    actions=[]
    for row in rows:
        if row['id'] in cfg.get('source_pending_admission_ids',[]):
            from lw_rgb_flag_admission import project
            row=project(row,e,file,cfg,scope)
        if cfg.get('attach_adapter')=='nova_retry':
            from lw_nova_retry_source import normalize
            row=normalize(row,e,file)
        key=row['key'];base=idx[key];assert row['qualified'] and row['has_dynamic']=='是' and row['configured_root'] in base['resource_keys'].values() and row['has_dynamic_evidence']
        cover=file(row['cover'],True);detail=file(row['details'],True);video=file(row['original_render_frames_mp4']);prefab=file(row['original_source']);assert 0<cover['duration_ms']<=6000 and cover['bytes']<=3*2**20 and row['cover']['speed']==1
        for ev in row['has_dynamic_evidence']:
            if ev.get('source') and ev['source'].get('sha256'):file(ev['source'])
        warning='主体偏小·待重取景' if row['id'] in scope['quality_warning_ids'] else '';description='原DLC world、原Shader、原动画/Timeline与原生粒子，中性预览宿主；原URP全场景/后处理未重建，非原客户端实拍。持续发射器保持原值，不宣称随机粒子严格LCM回相。'+warning
        manual=None
        assert bool(row.get('manual_original_state_display'))==(row['id'] in cfg.get('manual_state_ids',[]))
        if row.get('manual_original_state_display'):
            from lw_manual_state_proof import collect
            manual=web_safe_integers(collect(row,e,file));description+=' '+manual['display_label']+'；原片段：'+manual['selected_state']+'。'
        special={};as_is=None
        from lw_special_source_audits import snapshot,collect_null_slots
        assert bool(row.get('source_unassigned_material_as_is_approved'))==(row['id'] in cfg.get('as_is_material_ids',[]))
        if row.get('original_managed_timeline_proof'):
            special['managed_timeline']=web_safe_integers(snapshot(row['original_managed_timeline_proof'],row,e,file,'original_managed_timeline'))
            description+=' 原管理器与时钟按原数据保留。'
        if row.get('source_unassigned_material_as_is_approved'):
            as_is=web_safe_integers(collect_null_slots(row,e,file,scope['authority_label']));special['null_material_as_is']=as_is;description+=' '+as_is['display_label']+'。'
        proof={'schema':'original_world_native_display_v3','source_key':key,'configured_root':row['configured_root'],'root_id':str(row['source_world_root_path_id']),'source_prefab':prefab,'source_manifest':{'path':str(source),'sha256':sha(source),'original_path':cfg['source_manifest']},'approval':{'path':scope['authority']['leader_dispatch'],'sha256':checked[scope['authority']['leader_dispatch']],'scope_file':str(e/'approved_scope.json')},'leader_approved':True,'accepted_native_display_interval':True,'cycle_basis':row['cycle_basis'],'camera':row['camera'],'dynamic_evidence':row['has_dynamic_evidence'],'scope':description,'source_visual_warning':row.get('visual_warning',''),'strict_random_pixel_phase_return_asserted':False}
        if manual:proof['manual_original_state_proof']=manual
        if special:proof['original_source_audits']=special
        if row.get('nova_retry_source_proof'):proof['nova_retry_source_proof']=web_safe_integers(row['nova_retry_source_proof'])
        if row.get('rgb_flag_admission_proof'):
            proof['rgb_flag_admission_proof']=web_safe_integers(row['rgb_flag_admission_proof'])
            proof['nova_retry_source_proof']['source_manifest_flags']=web_safe_integers(row['rgb_flag_admission_proof']['original_source_flags'])
        for field in ['original_pixel_count_flag','pixel_flag_review']:
            if field in row:proof[field]=web_safe_integers(copy.deepcopy(row[field]))
        if row.get('frozen_runtime'):
            runtime=row['frozen_runtime'];file(runtime);raw=Path(runtime['path']).read_bytes();dest=e/'inputs'/('frozen_runtime_'+runtime['sha256']+'.json')
            if dest.exists():assert dest.read_bytes()==raw
            else:dest.write_bytes(raw)
            file({'path':str(dest),'sha256':runtime['sha256']});proof['frozen_runtime']={**runtime,'snapshot':str(dest)}
        if row.get('approved_origin_manifest'):
            origin=row['approved_origin_manifest'];file(origin);file({'path':origin['snapshot'],'sha256':origin['sha256']});proof['approved_origin_manifest']=copy.deepcopy(origin)
        out=copy.deepcopy(over.get(key,{}));out.setdefault('native_display_prior_cover',copy.deepcopy(out.get('preview_image') or base.get('preview_image')));level='原主城动画与粒子还原 GIF';label='原片段手动展示完整区间' if manual else '原动画与特效完整展示区间';start=row.get('cover_excerpt_start_seconds')
        out.update(source_level=level,native_resource_key=row['configured_root'],original_world_proof=proof,preview_image={'path':cover['path'],'sha256':cover['sha256'],'width':cover['width'],'height':cover['height'],'frames':cover['frames'],'label':row['cover_label']+(' · '+warning if warning else ''),'source_model':row['configured_root'],'binding_role':'original_world_native_animation','binding':row['configured_root'],'description':description,'quality_warning':warning},dynamic_review={'has_dynamic':'是','version':base['version'],'asset_path':row['configured_root'],'dynamic_evidence':row['has_dynamic_evidence'],'scope':description,'source_sha256':prefab['sha256']})
        if manual:out['preview_image']['display_note']=manual['display_label']
        if as_is:out['preview_image']['display_note']=as_is['display_label']
        if cover['duration_ms']<detail['duration_ms']:out['approved_cover_excerpt']={'approved':True,'authority':scope['authority_label'],'wholecycle':False,'complete_original_cycle_approved':False,'speed_multiplier':1.0,'duration_seconds':cover['duration_ms']/1000,'source_kind':'original_resource_excerpt','full_emitter_interval_detail_seconds':detail['duration_ms']/1000,'full_interval_label':label,'start_seconds':start}
        else:out.pop('approved_cover_excerpt',None)
        items=copy.deepcopy(out.get('additional_preview_media',[]));full_id='lw-native-display-full-'+row['id']
        for media_id,media,mime,media_label in [(full_id,detail,'image/gif',label+' · '+str(detail['duration_ms']/1000)+'秒'),('lw-native-display-video-'+row['id'],video,'video/mp4','原资源渲染帧 MP4（非原客户端实拍）')]:
            entry={'id':media_id,**media,'mime':mime,'label':media_label,'scope':description,'source_kind':row['render_source'],'source_evidence':proof,'cover_excerpt':{'usage':'detail_only','accepted_native_interval':True,'strict_random_phase_return':False}};prior=next((v for v in items if v['id']==media_id),None)
            if prior:assert prior==entry
            else:items.append(entry)
        out['additional_preview_media']=items;over[key]=out;actions.append({'key':key,'name':row['name'],'root':row['configured_root'],'cover':cover,'detail':detail,'video':video,'cover_start_seconds':start,'quality_warning':warning,'source_level':level,'full_media_id':full_id,'full_interval_label':label})
    # A source manifest can contain unapproved candidates; scope/key hashes,
    # not the entire source count, determine the authorized subset.
    source_appearances=m.get('appearance_count',len({v['configured_root'] for v in m['records']}))
    assert len({v['root'] for v in actions})==len(rows)<=source_appearances and O.read_bytes()==original
    if a.apply:
        backup=e/'overlay_before.json';assert not backup.exists();backup.write_bytes(original);tmp=O.with_suffix('.json.next');tmp.write_text(json.dumps(over,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(O)
    packet={'result':'PASS','applied':a.apply,'approved_dispatch_count':len(rows),'attached_subset':len(rows),'approved_remaining_after_batch':0,'scope_resolved':True,'scope_file':str(e/'approved_scope.json'),'keys':[v['key'] for v in actions],'actions':actions,'source_SHA':checked,'immutable_manifest':str(source)};(e/('attachment.json' if a.apply else 'attachment-plan.json')).write_text(json.dumps(packet,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'result':'PASS','applied':a.apply,'configurations':len(rows),'appearances':len(rows),'source_files':len(checked)}))
if __name__=='__main__':main()
