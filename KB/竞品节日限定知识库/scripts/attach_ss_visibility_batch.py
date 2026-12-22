"""Admit an exact approved subset of restricted original-prefab Visibility captures.

Source qualification flags stay frozen; approval covers media, not world-runtime equivalence.
"""
import copy,hashlib,json,zipfile
from pathlib import Path
from PIL import Image
from attach_ss_city_explicit_batch import read,write,refresh_stats,ART,CACHE
from attach_lw_half_explicit_subset import web_safe_integers
from gallery_external_media import sha

def attach(args):
    e=args.evidence_dir;cfg=read(e/'batch.json');scope=read(e/'approved_scope.json');part=read(e/'keys.json')
    assert part['scope_SHA']==sha(e/'approved_scope.json') and set(part['keys'])==set(scope['approved_keys'])
    mp=Path(scope['source_manifest_snapshot']);assert sha(mp)==scope['source_manifest_snapshot_SHA'];master=read(mp)
    rows=[r for r in master['records'] if r['key'] in part['keys']];assert len(rows)==part['expected_count']
    assert {r['id'] for r in rows if '主体偏小·待重取景' in r['warnings']}==set(scope['quality_warning_ids'])
    op=CACHE/'native_appearance_overlays.json';ap=ART/'核心三类_has_dynamic_缓存扫描_20261119.json'
    old_o=op.read_bytes();old_a=ap.read_bytes();overlay=json.loads(old_o);audit=json.loads(old_a)
    index={r['key']:r for r in read(ART/'八款游戏皮肤索引.json')['records']};audits={r['key']:r for r in audit['records']}
    b=Path(cfg['visibility_source_base']).resolve();checks={str(mp):sha(mp)};actions=[]
    def checked(info):
        p=Path(info['path']);assert p.is_file() and sha(p)==info['sha256'],p
        checks[str(p)]=info['sha256'];return dict(path=str(p),sha256=info['sha256'],bytes=p.stat().st_size)
    def snapshot(path,label):
        p=Path(path);raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest();dest=e/'inputs'/(label+'_'+digest+'.json')
        if dest.exists():assert dest.read_bytes()==raw
        else:dest.write_bytes(raw)
        return checked(dict(path=str(dest),sha256=digest))
    def gif(info):
        out=checked(info)
        with Image.open(out['path']) as im:
            ms=0
            for i in range(im.n_frames):im.seek(i);ms+=im.info.get('duration',0)
            out.update(width=im.width,height=im.height,frames=im.n_frames,duration_ms=ms)
        assert ms==info['duration_ms'];return out
    r3=cfg.get('visibility_variant')=='remaining_R3'
    jobs={v['job']:v for name in cfg.get('visibility_jobs',['jobs.json','one_jobs.json']) for v in read(b/name)['jobs'].values()}
    for row in rows:
        key=row['key'];base=index[key];world=row['source_world_key'];conf=row['configuration_evidence']
        assert not overlay.get(key,{}).get('original_world_proof',{}).get('leader_approved'),'New-source revision needs explicit replacement implementation'
        assert row['qualified'] and base['project']=='State_of_Survival' and base['kind']=='主城外观'
        assert str(base['skin_id'])==str(conf['InternalId'])==row['id'] and conf['Image'] in base['image_keys'] and world==conf['Image']+'_kingdom'
        root=checked(dict(path=row['source_root'],sha256=row['source_root_sha256']))
        job=jobs[row['native_job'] if r3 else row['original_capture_job']];inp=Path(job['input']).resolve();assert inp.is_relative_to(b)
        chain=[];cursor=inp;seen=set()
        while True:
            assert cursor not in seen and cursor.is_relative_to(b);seen.add(cursor)
            ni=read(cursor/'input.json');chain.append(snapshot(cursor/'input.json','visibility_input'))
            if 'source_closure' in ni:break
            previous=Path(ni['source_previous_input']).resolve();assert sha(previous/'input.json')==ni['source_previous_input_sha256']
            assert ni['source_unchanged'];cursor=previous
        assert ni['source_original_bytes_unchanged']
        if not r3:assert ni['original_active_flags_unchanged']
        closure=snapshot(ni['source_closure'],'visibility_closure');assert closure['sha256']==ni['source_closure_sha256']
        cd=read(ni['source_closure']);cr=next(r for r in cd['records'] if r['id']==row['id'])
        assert cr['resource_key']==world and cr['all_static_PPtrs_resolved'] and not cr['missing'] and cd['source_assets_mutated'] is False
        semantic=snapshot(inp/'semantic-source.json','visibility_semantic');assert semantic['sha256']==read(inp/'input.json')['semantic_source_sha256']
        sem=read(inp/'semantic-source.json')
        if r3:
            assert sem['original_prefab_activation_unchanged'] and sem['original_auto_play_added'] is False and sem['night_runtime_auto_correct_added'] is False
            field=snapshot(cfg['visibility_field_audit'],'visibility_original_fields');audit_fields=read(cfg['visibility_field_audit']);assert audit_fields['source_assets_mutated'] is False
            fr=next(v for v in audit_fields['records'] if v['id']==row['id']);assert fr['source_sha256']==root['sha256'] and Path(fr['source_bundle']).resolve()==Path(root['path']).resolve()
            actual=set()
            for script in fr['scripts']:
                assert (script['namespace'],script['class'],script['assembly']) in {('','NightElement','Assembly-CSharp'),('NexgenDragon','RendererSortingLayerModifier','Assembly-CSharp-firstpass')}
                actual.add(script['assembly']+'::'+(script['namespace']+'.' if script['namespace'] else '')+script['class'])
                t=script['source_fields']
                if script['class']=='NightElement':
                    assert t['type'] in [0,2147483647] and all(t[n]['m_PathID']==0 for n in ['inAnim','inSprite','inLight']) and not t['inAmbientIntensity'] and not t['inBloom']
                else:assert t['m_SortingLayerName']
            assert actual==set(row['original_expected_scripts']) and row['source_original_enum_retained']
            host_path=Path(ni['frozen_host_manifest']);assert host_path.resolve().is_relative_to(b) and sha(host_path)==ni['frozen_host_manifest_sha256']
            hosts=[host_path.parent];assert sha(hosts[0]/'build/semantic-source.json')==semantic['sha256']
            assert read(host_path)['APK_sha256']==ni['sha256']==row['native_APK_sha256']
        else:
            field=snapshot(sem['source_fields_audit'],'visibility_original_fields');assert field['sha256']==sem['source_fields_audit_sha256']
            fr=next(r for r in read(sem['source_fields_audit'])['records'] if r['id']==row['id'])
            assert fr['resource_key']==world and fr['sha256']==root['sha256'] and fr['original_index_member_CRC_verified']
            for script in fr['scripts']:
                t=script['original_tree'];assert script['identity']['class']=='NightElement' and t['type']==0
                assert all(t[n]['m_PathID']==0 for n in ['inAnim','inSprite','inLight']) and not t['inAmbientIntensity'] and not t['inBloom']
            hosts=[p for p in [b/'冻结宿主_VisibilityR1',b/'冻结宿主_VisibilityR2'] if sha(p/'build/semantic-source.json')==semantic['sha256']]
        assert len(hosts)==1;host=snapshot(hosts[0]/'manifest.json','visibility_frozen_host');runtime=[]
        for f in read(hosts[0]/'manifest.json')['files']:runtime.append(checked(f))
        cover=gif(row['cover']);detail=gif(row['detail']);video=checked(row['mp4']);frames=checked(row['original_frames'])
        assert cover['duration_ms']<=6000 and cover['bytes']<=3*2**20 and row['cover']['speed']==row['detail']['speed']==1
        with zipfile.ZipFile(frames['path']) as z:
            raw=z.read('capture_request.json');probe_raw=z.read('probe.json');q=json.loads(raw);probe=json.loads(probe_raw);done=json.loads(z.read('done.json'))
        assert hashlib.sha256(raw).hexdigest()==row['capture_request_sha256'] and hashlib.sha256(probe_raw).hexdigest()==row['original_native_probe_sha256']
        assert str(q['skinId'])==row['id'] and q['rootPath']==world and q['previewScope']=='original_prefab_state_no_world_override'
        assert {int(Path(v['file']).stem) for v in q['bundles']}==set(cr['logical_bundle_ids'])
        root_q=next(v for v in q['bundles'] if v['name']==q['rootBundle'])
        if r3:
            assert root_q['sha256']==root['sha256']==next(v['sha256'] for v in cd['bundles'] if v['id']==int(Path(root_q['file']).stem))
            assert probe['nightCorrectTypeCalls']==row['native_night_correct_type_calls']==0
        else:assert Path(root_q['file']).stem==Path(root['path']).stem
        assert probe['rootName']==world and probe['loaded']==len(cr['logical_bundle_ids']) and probe['missingScripts']==0
        assert done['done'] and not done['failed'] and not done['diagnosticOnly'] and probe['nightAssetRequestCalls']==0
        assert probe['nightCount']==row['native_night_count'] and probe['nightActive']==row['native_night_active'] and row['full_Night_runtime_restored'] is False
        for bundle in cd['bundles']:
            if bundle['id'] in cr['logical_bundle_ids'] and str(bundle['path']) not in checks:checked(bundle)
        request=e/'inputs'/('visibility_request_'+row['id']+'.json');request.write_bytes(raw)
        qp=checked(dict(path=str(request),sha256=hashlib.sha256(raw).hexdigest()))
        pp=e/'inputs'/('visibility_probe_'+row['id']+'.json');pp.write_bytes(probe_raw);probe_info=checked(dict(path=str(pp),sha256=hashlib.sha256(probe_raw).hexdigest()))
        null_audit=None
        if row['id']=='29200687':
            leaf=read(inp/'input.json');null_audit=snapshot(leaf['additional_exact_source_null_slot_audit'],'visibility_null_slots')
            assert null_audit['sha256']==leaf['additional_exact_source_null_slot_audit_sha256'] and probe['zeroParticleOriginalMaterialSlots']
        warning='主体偏小·待重取景' if row['id'] in scope['quality_warning_ids'] else ''
        note=cfg['display_note_by_id'][row['id']];description=row['display_note']+'；'+note+('；'+warning if warning else '')
        origin=row['source_manifest_origin'];source=checked(origin);raw_rows=read(origin['path'])['records']
        assert next(r for r in raw_rows if r['key']==key)=={k:v for k,v in row.items() if k!='source_manifest_origin'}
        evidence=[dict(component=n,count=cr['counts'].get(n,0),path=world,source=closure) for n in ['ParticleSystem','Animator','AnimationClip'] if cr['counts'].get(n,0)];assert evidence
        proof=dict(schema='ss_original_prefab_visibility_display_v1',configured_root=world,configuration_evidence=conf,
            source_game='SS',display_game='State of Survival',leader_approved=True,game_client_recording=False,accepted_native_display_interval=True,
            original_object_closure=cr,closure_source=closure,capture_request=web_safe_integers(q),capture_request_source=qp,
            original_frames=frames,native_interval_seconds=row['native_interval_seconds'],camera_euler=row['preview_camera_euler'],scope=description,
            original_submission_manifest={**source,'original_path':origin['original_path'],'record_key':key,'original_row_unchanged':True},
            original_prefab_visibility=dict(source_root=root,native_inputs=chain,semantic_source=semantic,original_fields=field,original_field_record=fr,
                frozen_host=host,frozen_files=runtime,original_probe=probe_info,source_flags_preserved=True,original_host_variant_leader_approved=row['host_variant_leader_approved'],
                full_Night_runtime_restored=False,world_daynight_equivalence_asserted=False,asset_requests=0,null_slot_audit=null_audit),
            approval={'path':scope['authority']['leader_dispatch'],'sha256':sha(scope['authority']['leader_dispatch'])})
        proof=web_safe_integers(proof);out=copy.deepcopy(overlay.get(key,{}));out.setdefault('ss_prior_cover',copy.deepcopy(out.get('preview_image') or base.get('preview_image')))
        out.update(source_level='原主城动画与粒子还原 GIF',native_resource_key=world,original_world_proof=proof,
            preview_image={**cover,'label':row['cover_label']+(' · '+warning if warning else ''),'source_model':world,'binding_role':'original_world_native_animation','binding':world,'description':description,'quality_warning':warning,'display_note':note},
            dynamic_review=dict(has_dynamic='是',version=base['version'],asset_path=world,dynamic_evidence=evidence,source_sha256=closure['sha256'],scope=description))
        if cover['duration_ms']<detail['duration_ms']:
            out['approved_cover_excerpt']=dict(approved=True,authority=scope['authority_label'],wholecycle=False,complete_original_cycle_approved=False,speed_multiplier=1.0,duration_seconds=cover['duration_ms']/1000,source_kind='original_resource_excerpt',full_emitter_interval_detail_seconds=detail['duration_ms']/1000,full_interval_label='原资源原生展示区间',start_seconds=row['cover_start_native_frame']/row['source_fps'])
        media=copy.deepcopy(out.get('additional_preview_media',[]));full_id='ss-native-full-'+row['id']
        for mid,info,mime,label in [(full_id,detail,'image/gif','原资源原生展示区间'),('ss-native-video-'+row['id'],video,'video/mp4','原资源渲染帧 MP4（非原客户端实拍）')]:
            assert all(m['id']!=mid for m in media);media.append(dict(id=mid,**info,mime=mime,label=label,scope=description,source_kind='SS original native resource frames',source_evidence=proof))
        out['additional_preview_media']=media;overlay[key]=out
        audits[key].update(has_dynamic='是',dynamic_evidence=evidence,negative_evidence=[],dynamic_audit=dict(source=closure,asset_path=world,scope=description,approval_scope=str(e/'approved_scope.json')))
        actions.append(dict(key=key,name=base['name'],root=world,cover=cover,detail=detail,video=video,cover_start_seconds=row['cover_start_native_frame']/row['source_fps'],quality_warning=warning,source_level=out['source_level'],full_media_id=full_id,full_interval_label='原资源原生展示区间',display_note=note))
    assert {a['key'] for a in actions}==set(scope['approved_keys']) and len({a['root'] for a in actions})==len(rows)
    assert op.read_bytes()==old_o and ap.read_bytes()==old_a
    if args.apply:
        assert not (e/'overlay_before.json').exists();(e/'overlay_before.json').write_bytes(old_o);(e/'dynamic_audit_before.json').write_bytes(old_a);write(op,overlay);write(ap,refresh_stats(audit))
    packet=dict(result='PASS',applied=args.apply,approved_dispatch_count=len(rows),attached_subset=len(rows),approved_remaining_after_batch=0,keys=[a['key'] for a in actions],actions=actions,source_SHA=checks,new_A_B_C=[len(rows),0,0],immutable_manifest=str(mp))
    write(e/('attachment.json' if args.apply else 'attachment-plan.json'),packet)
    print(json.dumps(dict(result='PASS',applied=args.apply,configurations=len(rows),source_files=len(checks))))
