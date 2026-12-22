"""Attach approved SS world Sprite/animation/particle captures with original closure evidence."""
import argparse,copy,hashlib,json,zipfile
from datetime import datetime
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
from attach_lw_half_explicit_subset import web_safe_integers
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def prior_indexed_reference(out,sid):
    """Retain an existing indexed preview when native media first replaces an icon."""
    old=out.get('ss_prior_cover') or {}
    if not old.get('path'):return None
    path=Path(old['path']);assert path.is_file()
    mime={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.gif':'image/gif','.webp':'image/webp'}[path.suffix.lower()]
    return {'id':'ss-prior-indexed-'+sid,'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size,'mime':mime,'label':'此前索引预览 · 选择图标参考','scope':'历史原图和原URL保留；不作地图外观或验收合格封面。','source_kind':'prior indexed reference before native admission','reference_only':True,'source_evidence':copy.deepcopy(old)}

def refresh_stats(audit):
    for stat in audit['stats']:
        if stat['game'] not in ['SS','State of Survival']:continue
        rows=[r for r in audit['records'] if r['game'] in ['SS','State of Survival'] and r['category']==stat['category']]
        yes=sum(r['has_dynamic'] in ['是',True] for r in rows);no=sum(r['has_dynamic'] in ['否',False] for r in rows)
        stat.update(game='State of Survival',total=len(rows),has_dynamic_yes=yes,has_dynamic_no=no,unresolved=len(rows)-yes-no)
    audit.setdefault('original_scan_updated_at',audit['updated_at']);audit['updated_at']=datetime.now().astimezone().isoformat();audit['game_aliases']={'SS':'State of Survival'}
    return audit

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir
    cfg=read(e/'batch.json')
    if cfg.get('ss_source_variant')=='original_prefab_visibility':
        from attach_ss_visibility_batch import attach
        return attach(a)
    scope=read(e/'approved_scope.json');part=read(e/'keys.json');assert part['scope_SHA']==sha(e/'approved_scope.json')
    assert set(part['keys'])==set(scope['approved_keys'])
    manifest_path=Path(scope['source_manifest_snapshot']);assert sha(manifest_path)==scope['source_manifest_snapshot_SHA'];manifest=read(manifest_path)
    rows=[r for r in manifest['records'] if r['key'] in part['keys']];assert len(rows)==part['expected_count']==len(scope['approved_keys'])
    overlay_path=CACHE/'native_appearance_overlays.json';original=overlay_path.read_bytes();overlay=json.loads(original)
    audit_path=ART/'核心三类_has_dynamic_缓存扫描_20261119.json';audit_raw=audit_path.read_bytes();audit=json.loads(audit_raw);audits={r['key']:r for r in audit['records']}
    index={r['key']:r for r in read(ART/'八款游戏皮肤索引.json')['records']};checks={str(manifest_path):sha(manifest_path)};actions=[]
    def checked(info,gif=False):
        p=Path(info['path']);assert p.is_file() and sha(p)==info['sha256'],p;checks[str(p)]=info['sha256'];v={'path':str(p),'sha256':info['sha256'],'bytes':p.stat().st_size}
        if gif:
            with Image.open(p) as im:
                ms=0
                for i in range(im.n_frames):im.seek(i);ms+=im.info.get('duration',0)
                v.update(width=im.width,height=im.height,frames=im.n_frames,duration_ms=ms)
            assert ms==info['duration_ms']
        return v
    def snapshot(p,label):
        p=Path(p);raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest();dest=e/'inputs'/(label+'_'+digest+'.json')
        if dest.exists():assert dest.read_bytes()==raw
        else:dest.write_bytes(raw)
        return checked({'path':str(dest),'sha256':digest})
    for row in rows:
        key=row['key'];base=index[key];conf=row['configuration_evidence'];world=row['source_world_key'];assert base['project']=='State_of_Survival' and base['kind']=='主城外观'
        if row['id'] in cfg.get('same_image_alias_ids',[]):
            from ss_same_image_alias import attach_alias
            canonical_key=cfg['same_image_alias_canonical'];canonical=overlay[canonical_key]
            origin=row['source_manifest_origin'];checked(origin)
            out,action=attach_alias(row,base,copy.deepcopy(overlay.get(key,{})),canonical_key,canonical,scope,origin,audits[key],checked)
            overlay[key]=out;actions.append(action);continue
        is_revision=bool(overlay.get(key,{}).get('original_world_proof',{}).get('leader_approved'))
        assert is_revision==(row['id'] in cfg.get('replacement_ids',[])),'Existing approved IDs require explicit replacement scope'
        assert row['qualified'] and str(base['skin_id'])==str(conf['InternalId'])==str(row['id']) and conf['Image'] in base['image_keys']
        dragon_identity=None
        if row['id'] in cfg.get('ss_dragon_ids',[]):
            from ss_dragon_native_evidence import identity
            dragon_identity=identity(row,conf,cfg,snapshot,checked)
        assert (world==conf['Image']+'_kingdom' or dragon_identity and world.casefold()==(conf['Image']+'_kingdom').casefold())
        assert row.get('default_appearance',False if dragon_identity else None) is False
        closure_file=snapshot(row['source_original_object_closure'],'ss_original_closure');closure=read(row['source_original_object_closure']);cr=[v for v in closure['records'] if str(v['id'])==str(row['id'])];assert len(cr)==1;cr=cr[0]
        assert cr['resource_key']==world and cr['all_original_PPtrs_resolved'] and cr['entire_selected_bundle_bytes_unchanged']
        native_input=snapshot(Path(row['source_native_input'])/'input.json','ss_native_input');ni=read(Path(row['source_native_input'])/'input.json')
        visibility_variant=cfg.get('source_native_variant_by_id',{}).get(row['id'],cfg.get('source_native_variant'))
        visibility_peer=visibility_variant in ('visibility_v13','visibility_v14','visibility_v15','visibility_v16','visibility_v17','visibility_v18','visibility_v19','visibility_v20','visibility_v21','visibility_v23')
        visibility_v10=visibility_variant in ('visibility_v10','visibility_v11','visibility_v12','visibility_v13','visibility_v14','visibility_v15','visibility_v16','visibility_v17','visibility_v18','visibility_v19','visibility_v20','visibility_v21','visibility_v23')
        inactive_variant=visibility_variant in ['inactive_light_r12','inactive_u2d_r14b','inactive_u2d_joint_r14b']
        technical5_variant=visibility_variant=='technical5_day_r14b'
        dragon_r14b=bool(dragon_identity) and visibility_variant=='dragon_r14b'
        if technical5_variant or dragon_r14b:assert ni['source_original_resources_changed'] is False
        elif inactive_variant:
            assert ni['original_bundles_unchanged'] if visibility_variant=='inactive_light_r12' else ni['source_original_resources_changed'] is False
        else:assert ni['source_original_bytes_unchanged'] if visibility_v10 or visibility_variant=='visibility_v9' else ni['original_bundles_unchanged']
        frozen_apk=None
        if cfg.get('require_frozen_APK'):
            apks=list(Path(row['source_native_input']).glob('*.apk'));assert len(apks)==1
            frozen_apk=checked({'path':str(apks[0]),'sha256':ni['sha256']})
        historical_closure=None
        if ni['original_PPtr_closure_sha256']!=closure_file['sha256']:
            bounded_technical=technical5_variant and row['id'] in ['29200526','29200597','29201669','29200647','29200648'] and native_input['sha256']=='a4c7851992cfe09de67db5c8f0ff1327b9f36b27ae60eeae9c5efdb4e803314a'
            bounded_joint=visibility_variant=='inactive_u2d_joint_r14b' and row['id'] in ['29200810','29200811','29201126','29201160','29201134'] and native_input['sha256']=='a4c7851992cfe09de67db5c8f0ff1327b9f36b27ae60eeae9c5efdb4e803314a'
            assert row['id'] in cfg.get('capture_bound_closure_ids',[]) and (not cr['unsupported_MonoBehaviour'] or bounded_technical or bounded_joint)
            historical_closure=snapshot(ni['original_PPtr_closure'],'ss_historical_host_closure')
            assert historical_closure['sha256']==ni['original_PPtr_closure_sha256']
        cover=checked(row['cover'],True);detail=checked(row['detail'],True);video=checked(row['mp4']);frames=checked(row['original_frames'])
        assert cover['duration_ms']<=6000 and cover['bytes']<=3*2**20 and row['cover']['speed']==row['detail']['speed']==1
        with zipfile.ZipFile(frames['path']) as z:
            request_raw=z.read('capture_request.json');assert hashlib.sha256(request_raw).hexdigest()==row['capture_request_sha256'];request=json.loads(request_raw)
            probe_raw=z.read('probe.json');probe=json.loads(probe_raw);done=json.loads(z.read('done.json'))
        assert str(request['skinId'])==str(row['id']) and world.lower() in request['rootPath'].lower()
        root_entries=[v for v in request['bundles'] if v['name']==request['rootBundle']];assert len(root_entries)==1
        assert Path(root_entries[0]['file']).stem==str(cr['root_bundle_id'])
        assert {int(Path(v['file']).stem) for v in request['bundles']}==set(cr['logical_bundle_ids'])
        root_name_matches=probe['rootName']==world or dragon_identity and probe['rootName']==dragon_identity['original_config_world_key']
        assert probe['loaded']==cr['bundle_count'] and probe['missingScripts']==0 and root_name_matches
        assert done['done'] and not done['failed'] and not done['diagnosticOnly']
        bounded_night=None
        if row['id'] in cfg.get('bounded_night_visibility_ids',[]):
            ne=row['original_Night_runtime_evidence'];np=snapshot(ne['probe'],'ss_bounded_night_probe')
            assert np['sha256']==ne['probe_sha256']
            assert ne['source_prefab_active_states_preserved'] and ne['world_day_night_Show_Hide_invoked'] is False
            for field in ['nightEnable','nightDisable','nightRefresh','nightUnload','nightAssetRequests']:
                assert ne[field]==probe[field]==read(np['path'])[field]==0
            bounded_night={'original_evidence':ne,'original_probe':np,'world_daynight_equivalence_asserted':False,'full_Night_runtime_restored':False,'source_flags_preserved':True,'display_note':cfg.get('display_note_by_id',{}).get(row['id'],'')}
        restored=None;visibility_native=None;fxquality=None;legacy_animation=None;visibility9=None;original_effects_proof=None;inactive_components=None;technical5=None;dragon_native=None
        if dragon_identity:
            from ss_dragon_native_evidence import runtime
            dragon_native=runtime(row,ni,cr,probe,root_entries[0],cfg,snapshot,checked)
        if dragon_r14b:
            pass  # Exact original FXQuality/zero-emission evidence validated above.
        elif visibility_v10:
            assert row['id'] in ni['ids'] and ni['full_world_Night_equivalence'] is False
            semantic=snapshot(ni['semantic_source'],'ss_visibility_native_semantic');assert semantic['sha256']==ni['semantic_source_sha256']
            sem=read(ni['semantic_source']);host=snapshot(ni['frozen_host_manifest'],'ss_visibility_native_host');hd=read(ni['frozen_host_manifest'])
            assert hd['build']['result']=='Succeeded' and hd['build']['errors']==0 and hd['semantic_source_sha256']==semantic['sha256']
            claimed=set(cfg['ids'])&set(ni['ids']) if visibility_peer else set(cfg['ids'])
            assert row['id'] in claimed and claimed<=set(hd['claimed_ids']) and claimed<=set(sem['scope_ids'])
            assert hd['APK_SHA256']==ni['sha256'];apk=checked({'path':hd['APK'],'sha256':hd['APK_SHA256']})
            predecessor_flag='NightElement_exact_V18_bytes_unchanged' if visibility_variant=='visibility_v19' else 'NightElement_exact_V20_bytes_unchanged' if visibility_variant=='visibility_v21' else 'NightElement_exact_peer_R3_bytes' if visibility_variant=='visibility_v13' else 'NightElement_exact_V17_bytes_unchanged' if visibility_variant=='visibility_v18' else 'NightElement_exact_V16_bytes_unchanged' if visibility_variant=='visibility_v17' else 'NightElement_exact_V15_bytes_unchanged' if visibility_variant=='visibility_v16' else 'NightElement_exact_V14_bytes_unchanged' if visibility_variant=='visibility_v15' else 'NightElement_exact_V13_bytes_unchanged' if visibility_variant=='visibility_v14' else 'NightElement_exact_V10_bytes_unchanged' if visibility_variant in ('visibility_v11','visibility_v12') else 'NightElement_exact_V9_bytes_unchanged'
            night_sha='92ddbb528942fd9baf5cf52da13a76c961d2d7841e36ac0ad21d5a62943dc33d' if visibility_peer else 'a040ded0b9b8da1b8a85c82498c09dca2969f93c3be2d93af3dac85eb7cdfa50'
            assert sem['NightElement_SHA256']==night_sha
            events_sem=sem;keep_awake_parent=None
            if visibility_variant=='visibility_v20':
                parent_path=Path(ni['derived_from_input'])/'input.json'
                parent=snapshot(parent_path,'ss_v20_parent_input');assert parent['sha256']==ni['derived_from_input_json_sha256']
                parent_input=read(parent['path']);assert parent_input['sha256']==ni['parent_APK_SHA256'] and parent_input['source_original_bytes_unchanged']
                parent_sem=snapshot(parent_input['semantic_source'],'ss_v20_parent_semantic');assert parent_sem['sha256']==parent_input['semantic_source_sha256']
                events_sem=read(parent_sem['path']);flags=[k for k in events_sem if k.startswith('NightElement_exact_') and k.endswith('_bytes_unchanged')];assert len(flags)==1 and events_sem[flags[0]] and events_sem['NightElement_SHA256']==night_sha
                assert ni['host_only_keep_awake_change'] and probe['screenSleepTimeout']==-1
                keep_awake_parent={'input':parent,'semantic_source':parent_sem,'device_unlock_or_world_Night_equivalence_asserted':False}
            else:
                if visibility_variant=='visibility_v23':predecessor_flag='NightElement_exact_V22_bytes_unchanged'
                assert sem[predecessor_flag]
            peer_source=None
            if visibility_variant=='visibility_v13':
                peer_source=checked({'path':sem['peer_original_source'],'sha256':sem['peer_original_source_SHA256']});assert peer_source['sha256']==night_sha and sem['previous_peer_approval_not_inherited'] and sem['sorter_original_nonempty_serialized_layers_only']
            animation_events=None
            if visibility_variant in ('visibility_v11','visibility_v12','visibility_v13','visibility_v14','visibility_v15','visibility_v16','visibility_v17','visibility_v18','visibility_v19','visibility_v20','visibility_v21','visibility_v23'):
                animation_events=snapshot(events_sem['source_AnimationEvents_audit'],'ss_original_animation_events')
                event_audit=read(animation_events['path'])
                assert event_audit['all_empty']
                if visibility_variant=='visibility_v11':assert set(cfg['ids'])<={str(v['id']) for v in event_audit['records']}
                elif row['id'] not in {str(v['id']) for v in event_audit['records']}:assert cr['original_clips']==[] and probe['animators']==0
                assert all(v['event_count']==0 and v['events']==[] for v in event_audit['records'])
            runtime=[]
            for relative,digest in ni['runtime_source_files'].items():
                source=Path(row['source_native_input'])/relative;assert source.resolve().is_relative_to(Path(row['source_native_input']).resolve())
                original_relative=relative.removeprefix('runtime-source\\')
                assert hd['source_files'][original_relative]==sem['source_files'][original_relative]==digest
                runtime.append(checked({'path':str(source),'sha256':digest}))
            ne=row['Night_original_branch_evidence'];np=snapshot(ne['probe'],'ss_visibility_native_probe')
            assert np['sha256']==ne['probe_sha256']==row['original_native_probe_sha256']
            assert hashlib.sha256(probe_raw).hexdigest()==row['original_native_probe_sha256']
            assert ne['source_scripts_not_removed'] and ne['unsupported_asset_request_fails'] and ne['full_original_world_Night_equivalence'] is False
            original_sorting=None
            if visibility_peer:
                profile=snapshot(cfg['original_component_profiles'][row['id']],'ss_original_component_profile');pr=read(profile['path']);assert pr['id']==row['id'] and pr['resource_key']==world and pr['source_sha256']==root_entries[0]['sha256']
                original_root=checked({'path':pr['source_file'],'sha256':pr['source_sha256']})
                historical={str(v['path_id']) for v in cr['unsupported_MonoBehaviour']};components=[v for v in pr['scripts'] if str(v['component_path_id']) in historical];assert {str(v['component_path_id']) for v in components}==historical
                allowed={('','NightElement','Assembly-CSharp'),('NexgenDragon','RendererSortingLayerModifier','Assembly-CSharp-firstpass')}
                from ss_visibility_variant_evidence import original_effects
                original_effects_proof=original_effects(row,ni,profile,components,root_entries[0]['sha256'],snapshot)
                effects=[v for v in components if v['class'] in ['ParticleVisualEffect','SimpleVisualEffect']]
                if effects:
                    assert original_effects_proof and probe['originalEffectBindings']==original_effects_proof['native_bindings']
                    allowed|={('NexgenDragon',name,'Kingsgroup.NexgenDragonFramework.Runtime') for name in ['ParticleVisualEffect','SimpleVisualEffect']}
                assert all((v['namespace'],v['class'],v['assembly']) in allowed for v in components)
                nights=[v for v in components if v['class']=='NightElement'];sorters=[v for v in components if v['class']=='RendererSortingLayerModifier'];assert len(nights)==ne['nightCount']==probe['nightCount'] and len(nights)+len(sorters)+len(effects)==len(historical)
                original_types=sorted(v['source_fields']['type'] for v in nights);assert set(original_types)<={0,2147483647} and original_types==sorted(ne['nightOriginalTypes'])==sorted(probe['nightOriginalTypes'])
                assert ne['nightCorrectTypeCalls']==probe['nightCorrectTypeCalls']==0 and ne['source_enums_preserved'] and ne['no_world_Show_Hide_or_automatic_type_correction']
                sorter_evidence=row.get('original_sorter_source_evidence') or {};bindings=probe['originalSortingBindings']
                assert len(sorters)==sorter_evidence.get('expected_source_count',0)
                sorter_count_discrepancy=None
                if len(bindings)!=len(sorters):
                    difference=cfg.get('reviewed_runtime_sorter_count_discrepancies',{}).get(row['id']);assert difference
                    origin=row['source_manifest_origin'];assert origin['sha256']==difference['source_manifest_sha256']
                    assert len(bindings)==difference['runtime_recorded_count'] and len(sorters)==difference['profile_count']==difference['manifest_expected_count']
                    assert bindings==sorter_evidence['native_bindings'] and all(v.startswith(world+'(Clone)/') for v in bindings)
                    sorter_count_discrepancy={**difference,'actual_runtime_bindings_equal_original_manifest':True,'runtime_instance_expansion_explained':False,'all_runtime_instances_matched_to_profile_asserted':False}
                if sorters:
                    assert bindings==sorter_evidence['native_bindings'] and sorter_evidence['active_Start_checked_by_native_host'] and sorter_evidence['inactive_Start_not_claimed_executed']
                    layers=[v['source_fields']['m_SortingLayerName'] for v in sorters];assert all(layers)
                    if visibility_variant=='visibility_v23':
                        from collections import Counter
                        field_audit=snapshot(ni['original_sorter_binding_audit'],'ss_sorter_per_component_fields')
                        assert field_audit['sha256']==ni['original_sorter_binding_audit_sha256']==sorter_evidence['source_field_audit_sha256']
                        audit_data=read(field_audit['path']);assert audit_data['source_modified'] is False and sorter_evidence['per_component_source_fields_checked'] and not sorter_evidence['source_sorting_behavior_changed']
                        audited=next(v for v in audit_data['records'] if str(v['id'])==row['id'])['original_sorters']
                        assert Counter(v['layer'] for v in audited)==Counter(layers)
                        expected={(v['path'],v['className'],v['layer']) for v in audited}
                        actual={(v.split(' | ')[0],v.split(' | ')[2].rsplit('.',1)[-1],v.split(' | ')[3].removeprefix('sourceLayer=')) for v in bindings}
                        assert expected==actual and len(audited)==len(bindings)
                    else:
                        assert set(layers)=={sorter_evidence['source_layer']}
                        assert all(' | Assembly-CSharp-firstpass | NexgenDragon.RendererSortingLayerModifier | sourceLayer='+sorter_evidence['source_layer']+' | ' in b for b in bindings)
                sorter_sources={name:digest for name,digest in ni['runtime_source_files'].items() if Path(name).name.startswith('RendererSorting')};assert len(sorter_sources)==3
                assert ni['runtime_source_files']['runtime-source\\Assets\\NightElement.cs']==night_sha
                original_sorting={'source_profile':profile,'original_root':original_root,'original_components':components,'native_bindings':bindings,'original_Night_types':original_types,'sorter_runtime_sources':sorter_sources,'peer_source':peer_source,'historical_unsupported_reclassified_only_for_this_capture':True,'source_profile_qualified_flag':pr['qualified'],'world_type_correction_calls':0,'source_fields_modified':False,'inactive_Start_not_claimed_executed':True}
            else:assert ne['nightCount']==probe['nightCount']==len(cr['unsupported_MonoBehaviour'])
            assert ne['nightActive']==probe['nightActive'] and ne['nightAssetRequestCalls']==probe['nightAssetRequestCalls']==0
            visibility_native={'frozen_host':host,'semantic_source':semantic,'frozen_APK':apk,'runtime_sources':runtime,'original_probe':np,'original_Night_evidence':ne,'historical_unsupported_preserved':cr['unsupported_MonoBehaviour'],'world_daynight_equivalence_asserted':False,'source_flags_preserved':True,'original_ready':ni['ready'],'source_original_bytes_unchanged':ni['source_original_bytes_unchanged'],'semantic_variant':visibility_variant,'original_animation_events_audit':animation_events}
            if original_sorting:visibility_native['original_sorting_and_enum_evidence']=original_sorting
            if visibility_peer and sorter_count_discrepancy:visibility_native['runtime_sorter_count_discrepancy']=sorter_count_discrepancy
            if visibility_variant=='visibility_v23':visibility_native['per_component_sorter_field_audit']=field_audit
            if keep_awake_parent:visibility_native['app_local_keep_awake_parent']=keep_awake_parent
        elif visibility_variant=='visibility_v9':
            from ss_visibility_variant_evidence import visibility_v9
            visibility9=visibility_v9(row,ni,probe,probe_raw,snapshot,checked)
        elif technical5_variant:
            from ss_technical5_evidence import validate
            technical5=validate(row,ni,probe,probe_raw,root_entries[0],cfg,snapshot,checked)
        elif inactive_variant:
            from ss_inactive_component_evidence import validate
            inactive_components=validate(row,ni,cr,probe,probe_raw,root_entries[0],cfg,snapshot,checked)
        elif cr['unsupported_MonoBehaviour']:
            assert ni['source_scripts_removed'] is False and ni['original_prefab_bytes_unchanged'] is True
            assert ni['build_result']['result']=='Succeeded' and ni['build_result']['errors']==0
            scripts=snapshot(ni['original_script_closure'],'ss_restored_script_closure');assert scripts['sha256']==ni['original_script_closure_sha256']
            semantic=snapshot(ni['semantic_source'],'ss_restored_script_semantics');assert semantic['sha256']==ni['semantic_source_sha256']
            sr=[v for v in read(ni['original_script_closure'])['records'] if str(v['id'])==row['id']];assert len(sr)==1;sr=sr[0]
            assert sr['all_reachable_source_scripts_accounted'] and sr['serialized_component_count']==len(sr['original_scripts'])
            assert {str(v['path_id']) for v in sr['original_scripts']}=={str(v['path_id']) for v in cr['unsupported_MonoBehaviour']}
            captured_root=Path(root_entries[0]['file'])
            if not captured_root.is_absolute():captured_root=Path(row['source_native_input'])/'original-bundles'/captured_root
            assert captured_root.resolve().is_relative_to(Path(row['source_native_input']).resolve())
            assert Path(sr['original_root_path']).stem==str(cr['root_bundle_id']) and sha(captured_root)==sr['original_root_sha256']
            allowed={('NexgenDragon','RendererSortingLayerModifier','Assembly-CSharp-firstpass'),('NexgenDragon','ParticleVisualEffect','Kingsgroup.NexgenDragonFramework.Runtime'),('NexgenDragon','SimpleVisualEffect','Kingsgroup.NexgenDragonFramework.Runtime')}
            if bounded_night:allowed.add(('','NightElement','Assembly-CSharp'))
            needs_fx=any(v['class']=='FXQualityPlayer' for v in sr['original_scripts'])
            assert needs_fx==(row['id'] in cfg.get('original_fxquality_ids',[]))
            if needs_fx:allowed.add(('NexgenDragon','FXQualityPlayer','Assembly-CSharp'))
            assert all((v['namespace'],v['class'],v['assembly']) in allowed for v in sr['original_scripts'])
            runtime=[]
            for relative,digest in ni['runtime_source_files'].items():
                source=Path(row['source_native_input'])/relative;assert source.resolve().is_relative_to(Path(row['source_native_input']).resolve());runtime.append(checked({'path':str(source),'sha256':digest}))
            sem=read(ni['semantic_source']);method=snapshot(sem['method_evidence'],'ss_original_method_evidence');assert method['sha256']==sem['method_evidence_sha256']
            restored={'historical_unsupported_preserved':cr['unsupported_MonoBehaviour'],'original_scripts':sr,'script_closure':scripts,'semantic_source':semantic,'original_method_evidence':method,'runtime_sources':runtime,'original_host_variant_approved_flag':ni['host_variant_leader_approved'],'current_media_approval':scope['authority_label'],'binding':'Exact original root bundle SHA and original component PathIDs; historical Cab references preserved, no source component removal; captured runtime missingScripts=0.'}
            if needs_fx:
                assert sem['runtime_revision']=='R10 original FXQuality neutral uninitialized-manager branch'
                ev=row['original_FXQuality_runtime_evidence'];assert ev['fxManagerInitialized'] is False and ev['fxManualPlay']==0
                assert all(probe[k]==v for k,v in ev.items())
                assert ni['runtime_source_files']['runtime-source\\FXQualityPlayer.cs']==sem['fxquality_source_host']['sha256']
                assert ni['runtime_source_files']['runtime-source\\Preview\\SsNativePlayer.cs']==sem['preview_player_source']['sha256']
                original_evidence=[]
                for info in sem['original_fxquality_evidence']+row['original_FXQuality_source_evidence']['evidence']:
                    checked(info);snap=snapshot(info['path'],'ss_original_fxquality');assert snap['sha256']==info['sha256'];original_evidence.append(snap)
                fxquality={'original_evidence':original_evidence,'runtime_evidence':ev,'scope':sem['fx_scope'],'frozen_FXQualityPlayer_sha256':sem['fxquality_source_host']['sha256'],'frozen_preview_player_sha256':sem['preview_player_source']['sha256'],'setting_module_quality_equivalence_asserted':False,'original_source_flags_modified':False}
            if row['id'] in cfg.get('original_legacy_ids',[]):
                le=row['original_legacy_animation_evidence'];assert le['original_autoplay_configured'] and le['host_manual_Animation_Play_invoked'] is False and le['map_default_loop_asserted'] is False
                audit_file=snapshot(le['source_audit'],'ss_original_legacy_audit');assert audit_file['sha256']==le['source_audit_sha256']
                src=checked({'path':row['source_path'],'sha256':le['original_source_sha256']});assert src['sha256']==row['source_sha256']==sr['original_root_sha256']
                assert le['original_components'] and all(v['original_tree']['m_Enabled']==1 and v['original_tree']['m_PlayAutomatically'] and v['original_tree']['m_Animation']['m_PathID']!=0 for v in le['original_components'])
                legacy_animation={'original_evidence':le,'source_audit':audit_file,'original_source':src,'source_fields_modified':False,'manual_Animation_Play_invoked':False,'map_default_loop_asserted':False,'runtime_legacy_state_clock_recorded':le['runtime_legacy_state_clock_recorded'],'historical_legacy_only_86_excluded_flag':ni.get('legacy_only_86_excluded'),'scope':'原enabled/Default/PlayAutomatically保持；历史宿主排除旗标原样保留，批准绑定实际原帧与当前媒体；未记录的Legacy状态时钟不冒称已测。'}
        request_path=e/'inputs'/('ss_capture_request_'+row['id']+'_'+row['capture_request_sha256']+'.json');request_path.write_bytes(request_raw)
        request_file=checked({'path':str(request_path),'sha256':row['capture_request_sha256']})
        warning='主体偏小·待重取景' if row['id'] in scope['quality_warning_ids'] else ''
        acquisition_note=dragon_identity['derived_acquisition_note'] if dragon_identity else row['acquisition_note']
        description=row['display_note']+'；'+acquisition_note+('；'+warning if warning else '')
        if visibility_v10:description+='；'+'；'.join(row['warnings'])
        if legacy_animation:description+='；原Default启播展示，地图默认循环未证。'
        if fxquality:description+='；原资源默认态预览，游戏内品质设置等价未证。'
        display_note=cfg.get('display_note_by_id',{}).get(row['id'],'')
        if display_note:description+='；'+display_note
        if inactive_components:description+='；'+'；'.join(row.get('warnings',[]))+'；原禁用Light或U2D字段与祖先状态保留；活跃附加光照/完整UI生命周期等价未证。'
        if technical5:description+='；'+row.get('original_color_warning','')+'；日间默认形态·夜间灯效未还原；原禁用名称栏保留，不泛放材质错误。'
        evidence=[{'component':name,'count':cr['object_type_counts'].get(name,0),'path':world,'source':closure_file} for name in ['ParticleSystem','Animator','AnimationClip'] if cr['object_type_counts'].get(name,0)]
        assert evidence
        proof={'schema':'ss_original_world_native_display_v1','source_key':key,'configured_root':world,'source_game':'SS','display_game':'State of Survival',
               'configuration_evidence':conf,'configuration_source':{'path':base['source'],'sha256':sha(Path(base['source']))},'original_object_closure':cr,'closure_source':closure_file,
               'source_native_input':native_input,'original_input_qualification':ni.get('qualification'),'capture_request':web_safe_integers(request),'capture_request_source':request_file,
               'original_frames':frames,'native_interval_seconds':row['native_interval_seconds'],'Animator_clocks':row['Animator_clocks'],'camera_euler':row['preview_camera_euler'],
               'source_manifest':{'path':str(manifest_path),'sha256':sha(manifest_path),'original_path':cfg['source_manifest']},
               'approval':{'path':scope['authority']['leader_dispatch'],'sha256':sha(Path(scope['authority']['leader_dispatch']))},
               'leader_approved':True,'accepted_native_display_interval':True,'game_client_recording':False,'strict_random_pixel_phase_return_asserted':False,'scope':description}
        if restored:proof['restored_original_scripts']=web_safe_integers(restored)
        if inactive_components:proof['original_inactive_components']=web_safe_integers(inactive_components)
        if technical5:proof['original_technical5_day_capture']=web_safe_integers(technical5)
        if dragon_native:proof['original_dragon_capture']=web_safe_integers({**dragon_native,'source_identity':dragon_identity})
        if frozen_apk:proof['frozen_capture_APK']=frozen_apk
        if fxquality:proof['original_fxquality']=web_safe_integers(fxquality)
        if legacy_animation:proof['original_legacy_animation']=web_safe_integers(legacy_animation)
        if visibility_native:proof['original_visibility_native']=web_safe_integers(visibility_native)
        if visibility9:proof['original_visibility_v9']=web_safe_integers(visibility9)
        if original_effects_proof:proof['original_visual_effect_fields']=web_safe_integers(original_effects_proof)
        if bounded_night:proof['bounded_night_visibility']=web_safe_integers(bounded_night)
        if historical_closure:
            proof['historical_host_closure_mismatch']={'historical_closure':historical_closure,'historical_input_unchanged':True,'actual_capture_root_and_all_bundle_ids_match_row_closure':True,'scope':'Reused host input retains an older closure pointer. Current frozen capture_request binds this approved row root and complete original bundle set; input flags are not corrected or promoted.'}
        if row.get('source_manifest_origin'):
            origin=row['source_manifest_origin'];original_manifest=checked(origin);original_rows=[v for v in read(Path(origin['path']))['records'] if v['key']==key]
            assert len(original_rows)==1 and original_rows[0]=={k:v for k,v in row.items() if k!='source_manifest_origin'}
            proof['original_submission_manifest']={**original_manifest,'original_path':origin['original_path'],'record_key':key,'original_row_unchanged':True}
        if row['id'] in cfg.get('as_is_null_material_ids',[]):
            probe_path=e/'inputs'/('ss_original_probe_'+row['id']+'_'+sha(frames['path'])+'.json');write(probe_path,probe)
            proof['original_null_material_as_is']={'label':display_note,'explicit_approval':scope['authority_label'],'original_probe':checked({'path':str(probe_path),'sha256':sha(probe_path)}),'original_input_qualification':ni['qualification'],'integration_modified_source_flags':False,'original_bundle_bytes_unchanged':ni['original_bundles_unchanged']}
        if row.get('cover_capture_is_separate_take'):
            csr=row['cover_source_record'];assert csr['id']==row['id'] and csr['source_world_key']==world and csr['cover']['sha256']==cover['sha256']
            ci=snapshot(Path(row['cover_source_input'])/'input.json','ss_separate_cover_input');assert ci['sha256']==row['cover_source_input_sha256'];cin=read(Path(row['cover_source_input'])/'input.json');assert cin['original_bundles_unchanged']
            cf=checked({'path':str(Path(row['cover']['path']).parent/Path(csr['original_frames']['path']).name),'sha256':csr['original_frames']['sha256']})
            with zipfile.ZipFile(cf['path']) as z:
                raw=z.read('capture_request.json');cp=json.loads(z.read('probe.json'));cd=json.loads(z.read('done.json'))
            assert hashlib.sha256(raw).hexdigest()==row['cover_source_capture_request_sha256']==csr['capture_request_sha256']
            cq=json.loads(raw);assert str(cq['skinId'])==row['id'] and world.lower() in cq['rootPath'].lower() and cp['rootName']==world and cp['missingScripts']==0 and cd['done'] and not cd['failed']
            assert {int(Path(v['file']).stem) for v in cq['bundles']}==set(cr['logical_bundle_ids'])
            cqp=e/'inputs'/('ss_separate_cover_request_'+row['id']+'_'+hashlib.sha256(raw).hexdigest()+'.json');cqp.write_bytes(raw)
            proof['separate_cover_take']={'same_take_as_details':False,'composition_scope':row['cover_details_composition_scope'],'display_note':row['separate_cover_note'],'cover_native_input':ci,'cover_native_frames':cf,'cover_capture_request':checked({'path':str(cqp),'sha256':sha(cqp)}),'original_cover_record':web_safe_integers(csr),'original_input_qualification':cin['qualification'],'cover_duration_seconds':cover['duration_ms']/1000,'full_detail_duration_seconds':detail['duration_ms']/1000,'full_details_source_unchanged':row['full_details_source_unchanged']}
        prior=copy.deepcopy(overlay.get(key,{}));out=copy.deepcopy(prior);out.setdefault('ss_prior_cover',copy.deepcopy(out.get('preview_image') or base.get('preview_image')))
        if is_revision:
            old_path=e/'inputs'/('ss_prior_approved_'+row['id']+'.json');write(old_path,prior);old_info=checked({'path':str(old_path),'sha256':sha(old_path)})
            proof['prior_approved_revision']={**old_info,'cover_sha256':prior['preview_image']['sha256'],'media_sha256':[v['sha256'] for v in prior.get('additional_preview_media',[])],'revision_counted_as_new_appearance':False}
        level='原主城动画与粒子还原 GIF';full_label='原资源原生展示区间';full_id='ss-native-full-'+row['id'];start=row['cover_start_native_frame']/row['source_fps']
        out.update(source_level=level,native_resource_key=world,original_world_proof=web_safe_integers(proof),
                   preview_image={**cover,'label':row['cover_label']+(' · '+warning if warning else ''),'source_model':world,'binding_role':'original_world_native_animation','binding':world,'description':description,'quality_warning':warning},
                   dynamic_review={'has_dynamic':'是','version':base['version'],'asset_path':world,'dynamic_evidence':evidence,'source_sha256':closure_file['sha256'],'scope':description})
        if display_note:out['preview_image']['display_note']=display_note
        out['approved_cover_excerpt']={'approved':True,'authority':scope['authority_label'],'wholecycle':False,'complete_original_cycle_approved':False,'speed_multiplier':1.0,'duration_seconds':cover['duration_ms']/1000,'source_kind':'original_resource_excerpt','full_emitter_interval_detail_seconds':detail['duration_ms']/1000,'full_interval_label':full_label,'start_seconds':start}
        if cover['duration_ms']>=detail['duration_ms']:out.pop('approved_cover_excerpt',None)
        media=copy.deepcopy(out.get('additional_preview_media',[]))
        if not is_revision:
            reference=prior_indexed_reference(out,row['id'])
            if reference and not any(v['sha256']==reference['sha256'] for v in media):
                checked(reference);media.append(reference)
        for mid,info,mime,label in [(full_id,detail,'image/gif',full_label+' · '+str(detail['duration_ms']/1000)+'秒'),('ss-native-video-'+row['id'],video,'video/mp4','原资源渲染帧 MP4（非原客户端实拍）')]:
            existing=[v for v in media if v['id']==mid];assert not existing or is_revision
            if existing:
                old=existing[0];media=[v for v in media if v['id']!=mid]
                if old['sha256']!=info['sha256']:media.append({**old,'id':mid+'-history-'+old['sha256'][:12],'label':'此前已批版本 · '+old['label']})
            media.append({'id':mid,**info,'mime':mime,'label':label,'scope':description+('；详情宽景主体偏小·待重取景' if row.get('cover_capture_is_separate_take') else ''),'source_kind':'SS original native resource frames','source_evidence':web_safe_integers(proof)})
        if is_revision and prior['preview_image']['sha256']!=cover['sha256']:
            old=prior['preview_image'];media.append({'id':'ss-prior-cover-'+row['id']+'-'+old['sha256'][:12],**{k:old[k] for k in ['path','sha256','bytes']},'mime':'image/gif','label':'此前已批封面','scope':'旧版原字节保留','source_kind':'prior approved SS cover','source_evidence':prior['original_world_proof']})
        out['additional_preview_media']=media;overlay[key]=out
        old=audits[key];assert old['version']==base['version'] and old['resource_keys']==base['resource_keys']
        old.update(has_dynamic='是',dynamic_evidence=evidence,negative_evidence=[],dynamic_audit={'source':closure_file,'asset_path':world,'scope':description,'approval_scope':str(e/'approved_scope.json')})
        actions.append({'key':key,'name':base['name'],'root':world,'cover':cover,'detail':detail,'video':video,'cover_start_seconds':start,'quality_warning':warning,'source_level':level,'full_media_id':full_id,'full_interval_label':full_label,'is_revision':is_revision,'display_note':display_note})
    # A source list is not blanket admission: only the explicit approved subset enters.
    assert len({r['root'] for r in actions})==len(rows)<=manifest['appearance_count']
    assert {r['key'] for r in actions}==set(scope['approved_keys'])
    assert overlay_path.read_bytes()==original and audit_path.read_bytes()==audit_raw
    if a.apply:
        assert not (e/'overlay_before.json').exists();(e/'overlay_before.json').write_bytes(original);(e/'dynamic_audit_before.json').write_bytes(audit_raw)
        write(overlay_path,overlay);write(audit_path,refresh_stats(audit))
    packet={'result':'PASS','applied':a.apply,'approved_dispatch_count':len(rows),'attached_subset':len(rows),'approved_remaining_after_batch':0,'keys':[r['key'] for r in actions],'actions':actions,'source_SHA':checks,'new_A_B_C':[sum(not r['is_revision'] and not r.get('is_same_image_alias') for r in actions),0,0],'replacement_keys':[r['key'] for r in actions if r['is_revision']],'immutable_manifest':str(manifest_path)}
    write(e/('attachment.json' if a.apply else 'attachment-plan.json'),packet);print(json.dumps({'result':'PASS','applied':a.apply,'configurations':len(rows),'source_files':len(checks)}))
if __name__=='__main__':main()
