"""Leader-directed gallery aliases; original prefab names are not declared identical."""
import copy
from PIL import Image
from attach_lw_half_explicit_subset import web_safe_integers

def attach_alias(row,base,prior,canonical_key,canonical,scope,origin,audit,checked):
    key=row['key'];root=row['source_world_key'];sid=row['id'];conf=row['configuration_evidence']
    assert canonical['original_world_proof']['leader_approved'] and canonical_key!=key
    assert str(conf['InternalId'])==sid and conf['Image'] in base['image_keys'] and root==conf['Image']+'_kingdom'
    assert not prior.get('original_world_proof',{}).get('leader_approved')
    cover=checked(canonical['preview_image'])
    with Image.open(cover['path']) as im:
        duration=0
        for n in range(im.n_frames):im.seek(n);duration+=im.info.get('duration',0)
        cover.update(width=im.width,height=im.height,frames=im.n_frames,duration_ms=duration)
    image=copy.deepcopy(canonical['preview_image']);canonical_root=canonical['native_resource_key']
    review={'schema':'explicit_same_image_alias_v1','approved':True,'canonical_key':canonical_key,
        'canonical_approved':True,'canonical_resource_identity':canonical_root,
        'approved_preview_sha256':cover['sha256'],'source_prefab_equivalence_asserted':False,
        'original_resource_key':root,'scope':'按leader裁定合并展示与计数；原prefab/英雄肖像不宣称相同。'}
    proof={'schema':'leader_directed_same_image_alias_v1','source_key':key,'configured_root':root,
        'configuration_evidence':conf,'original_submission_manifest':origin,
        'original_submission_record':row,'approval':scope['authority'],'leader_approved':True,
        'source_flags_modified':False,'canonical_key':canonical_key,'canonical_resource_key':canonical_root,
        'canonical_preview_sha256':cover['sha256'],'alias_review':review,
        'own_capture_or_source_prefab_equivalence_asserted':False}
    image.update(binding=root,description=review['scope'],display_note='同图别名 · 共用 '+canonical_key.rsplit('-',1)[-1]+' 已批展示')
    out=copy.deepcopy(prior);out.update(source_level='已批同图别名·复用规范展示',native_resource_key=root,
        appearance_alias_of=canonical_key,appearance_alias_review=review,
        original_world_proof=web_safe_integers(proof),preview_image=image,
        dynamic_review={'has_dynamic':audit['has_dynamic'],'dynamic_evidence':copy.deepcopy(audit.get('dynamic_evidence',[])),'version':base['version']},
        additional_preview_media=copy.deepcopy(canonical.get('additional_preview_media',[])))
    # Original roots and variant media hashes remain in provenance; variants are not standalone approvals.
    full=next(v for v in canonical['additional_preview_media'] if v['id']=='ss-native-full-'+canonical_key.rsplit('-',1)[-1])
    video=next(v for v in canonical['additional_preview_media'] if v['id']=='ss-native-video-'+canonical_key.rsplit('-',1)[-1])
    action={'key':key,'name':base['name'],'root':root,'cover':{**cover,**{k:image[k] for k in ['width','height','frames']}},
        'detail':full,'video':video,'cover_start_seconds':0,'quality_warning':image.get('quality_warning',''),
        'source_level':out['source_level'],'full_media_id':full['id'],'is_revision':False,
        'is_same_image_alias':True,'canonical_key':canonical_key,'display_note':image['display_note']}
    return web_safe_integers(out),action
