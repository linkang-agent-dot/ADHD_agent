"""Admit exact approved SS PNGs without turning uncertain dynamic evidence into a negative."""
import argparse,copy,csv,hashlib,json
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
from attach_lw_half_explicit_subset import web_safe_integers
from attach_ss_city_explicit_batch import prior_indexed_reference

R=Path(__file__).resolve().parent.parent;A=R/'美术资产'
C=Path('D:/gamelab_cache/skin_catalog_8games_20261117')
LABEL='静态外观（原资源未见动态）'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir
    cfg=read(e/'batch.json');scope=read(e/'approved_scope.json');part=read(e/'keys.json');assert part['scope_SHA']==sha(e/'approved_scope.json')
    source=Path(scope['source_manifest_snapshot']);assert sha(source)==scope['source_manifest_snapshot_SHA']
    records=read(source)['records'];assert {v['key'] for v in records}==set(scope['approved_keys'])
    op=C/'native_appearance_overlays.json';before=op.read_bytes();overlay=json.loads(before)
    audit_path=A/'核心三类_has_dynamic_缓存扫描_20261119.json';audit_sha=sha(audit_path);audit={v['key']:v for v in read(audit_path)['records']}
    index={v['key']:v for v in read(A/'八款游戏皮肤索引.json')['records']};checks={str(source):sha(source)};actions=[]
    def checked(path,digest):
        p=Path(path);assert p.is_file() and sha(p)==digest,p;checks[str(p)]=digest
        return {'path':str(p),'sha256':digest,'bytes':p.stat().st_size}
    def snap(path,digest,label):
        item=checked(path,digest);dest=e/'inputs'/(label+'_'+digest+'.json')
        if not dest.exists():dest.write_bytes(Path(path).read_bytes())
        assert sha(dest)==digest;return {**checked(dest,digest),'original_path':str(path)}
    def image(path,digest):
        item=checked(path,digest)
        with Image.open(path) as im:
            assert getattr(im,'n_frames',1)==1
            item.update(width=im.width,height=im.height,frames=1,duration_ms=0)
        return item
    authority=checked(scope['authority']['leader_dispatch'],sha(scope['authority']['leader_dispatch']))
    for projection in records:
        sid=projection['id'];key=projection['key'];row=projection['original_static_record'];base=index[key]
        assert base['project']=='State_of_Survival' and base['kind']=='主城外观'
        assert not overlay.get(key,{}).get('original_world_proof',{}).get('leader_approved')
        origin=projection['source_manifest_origin'];frozen=snap(origin['path'],origin['sha256'],'original_static_manifest')
        original=next(v for v in read(frozen['path'])['records'] if str(v['id'])==sid);assert original==row
        cover=image(row['preview'],row['preview_sha256']);full=image(row['original_first_frame'],row['original_first_frame_sha256'])
        assert row['native_pixels_repainted'] is False and row['observation_has_visible_motion'] is False and not row['full_client_permanent_static_claimed']
        observed=snap(row['source']['observation_manifest'],row['source']['observation_manifest_sha256'],'native_observation_manifest')
        observation=next(v for v in read(observed['path'])['records'] if str(v['id'])==sid)
        if 'all_observed_RGB_frames_equal' in observation:
            assert observation['captured'] and observation['all_observed_RGB_frames_equal'] and observation['max_RGB_changed_pixels']==0
            assert observation['original_source_pixels_modified'] is False and not observation['permanent_static_or_full_client_equivalence_claimed']
            observed_seconds=observation['observed_seconds']
        else:
            assert observation['native_input_matches'] and observation['distinct_RGB_frames']==1
            assert observation['frames_different_from_first']==observation['maximum_pixels_different_from_first']==0
            observed_seconds=observation['seconds']
        assert observation['frames']==row['source']['observed_frames'] and observed_seconds==row['source']['observed_seconds']
        probe=checked(observation['probe'],observation['probe_sha256']);pr=read(probe['path'])
        with Path(base['source']).open(encoding='utf-8-sig',newline='') as file:
            conf=next(v for v in csv.DictReader(file) if v['InternalId']==sid)
        config_source=checked(base['source'],sha(base['source']))
        assert conf['Image'] in base['image_keys'] and conf['Type']=='personal_unlock'
        root=pr['rootName'];assert root==conf['Image']+'_kingdom' and str(pr['skinId'])==sid
        assert pr['missingScripts']==0 and not pr['loadErrors']
        proof={'schema':'ss_explicit_observed_static_approval_v1','source_key':key,'configured_root':root,
            'source_manifest':{**frozen,'original_path':origin['original_path']},'original_submission_record':row,
            'configuration_evidence':conf,'configuration_source':config_source,
            'observation_manifest':observed,'original_observation_record':observation,'original_native_probe':probe,
            'approval':authority,'leader_approved':True,'source_flags_modified':False,'game_client_recording':False,
            'observed_seconds':row['source']['observed_seconds'],'observed_frames':row['source']['observed_frames'],
            'permanent_static_asserted':False,'full_client_equivalence_asserted':False,
            'scope':LABEL+'；短时原生观测未见变化，不断言永久静态；原动态扫描状态保持。'}
        scan=audit[key];out=copy.deepcopy(overlay.get(key,{}));out.setdefault('ss_prior_cover',copy.deepcopy(base.get('preview_image')))
        out.update(source_level='原资源原生静图',native_resource_key=root,reference_only=False,
            original_world_proof=web_safe_integers(proof),
            dynamic_review={'has_dynamic':scan['has_dynamic'],'dynamic_evidence':copy.deepcopy(scan.get('dynamic_evidence',[])),'version':base['version']},
            static_preview_review={'schema':'approved_native_observed_static_v1','approved':True,
                'dynamic_scan_value_preserved':True,'original_dynamic_scan_value':scan['has_dynamic'],
                'permanent_static_asserted':False,'approval_manifest_sha256':origin['sha256'],
                'approved_preview_sha256':cover['sha256'],'scope_label':LABEL},
            preview_image={**cover,'label':LABEL,'binding':root,'binding_role':'original_world_native_observed_static',
                'source_model':root,'description':proof['scope'],'display_note':LABEL,'quality_warning':''})
        items=copy.deepcopy(out.get('additional_preview_media',[]));ref=prior_indexed_reference(out,sid)
        if ref and not any(v['id']==ref['id'] for v in items):items.append(ref)
        full_id='ss-approved-static-first-'+sid
        items.append({'id':full_id,**full,'mime':'image/png','label':'完整原生首帧·观测凭据',
            'scope':proof['scope'],'source_kind':'original observed frame','source_evidence':web_safe_integers(proof)})
        out['additional_preview_media']=items;out.pop('approved_cover_excerpt',None);overlay[key]=web_safe_integers(out)
        actions.append({'key':key,'name':base['name'],'root':root,'role':'approved_observed_static','cover':cover,'detail':full,
            'video':None,'quality_warning':'','source_level':out['source_level'],'full_media_id':full_id})
    assert op.read_bytes()==before and sha(audit_path)==audit_sha
    if a.apply:
        assert not (e/'overlay_before.json').exists();(e/'overlay_before.json').write_bytes(before);write(op,overlay)
    packet={'result':'PASS','applied':a.apply,'keys':[v['key'] for v in actions],'actions':actions,
        'approved_dispatch_count':len(actions),'attached_subset':len(actions),'approved_remaining_after_batch':0,
        'source_SHA':checks,'new_A_B_C':[0,0,0],'new_A_B_C_D':[0,0,0,0],
        'new_verified_static_appearances':len(actions),'production_new_assets':0,'replacement_keys':[],
        'dynamic_cache_unchanged_SHA':audit_sha,'mode':'approved_observed_static'}
    write(e/('attachment.json' if a.apply else 'attachment-plan.json'),packet)
    print(json.dumps({'result':'PASS','applied':a.apply,'static_count':len(actions),'source_files':len(checks)},ensure_ascii=False))

if __name__=='__main__':main()
