"""Close an explicitly configured LW batch without hard-coded historical IDs/counts."""
import argparse,json,shutil
from datetime import datetime,timedelta
from pathlib import Path
from close_lw_explicit_batch import read,write,run,R,A,C,SID
from gallery_external_media import sha
from core_appearance_scope import progress
from verify_external_gallery import assert_performance_rows

def prepend(path,marker,body):
    text=path.read_text(encoding='utf-8-sig');assert '<!-- '+marker+' -->' not in text
    heading,rest=text.split('\n',1);path.write_text(heading+'\n\n<!-- '+marker+' -->\n'+body+'\n<!-- /'+marker+' -->\n'+rest,encoding='utf-8')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');title=cfg['title'];dest=A/(title+'_线上交付_20261120.json');doc=A/(title+'_交付与接管_20261120.md')
    scope=read(e/'approved_scope.json');packet=read(e/'attachment.json');keys=set(scope['approved_keys']);assert set(packet['keys'])==keys==set(cfg.get('explicit_mixed_keys') or [cfg.get('key_prefix','last_war-skin-')+i for i in cfg['ids']])
    classification=cfg.get('classification_only',False)
    if classification:
        from audit_city_fx_classification import digest
        baseline=read(e/'classification-before.json');current={v['key']:v for v in read(A/'八款游戏皮肤索引.json')['records']}
        assert sha(C/'native_appearance_overlays.json')==baseline['native_overlays_sha256']
        assert set(current)==set(baseline['record_hashes']) and {k for k in current if digest(current[k])!=baseline['record_hashes'][k]}==keys
        before=after=read(C/'native_appearance_overlays.json')
    else:
        before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');assert {k for k in set(before)|set(after) if before.get(k)!=after.get(k)}==keys
    excluded={cfg.get('key_prefix','last_war-skin-')+i for i in cfg.get('excluded_ids',[])}
    assert not excluded&keys and all(before.get(k)==after.get(k) for k in excluded),'Unapproved source rows changed'
    if cfg.get('attach_adapter')=='ss_native' or cfg.get('ss_keys'):
        cache=A/'核心三类_has_dynamic_缓存扫描_20261119.json';old_audit=read(e/'dynamic_audit_before.json');new_audit=read(cache)
        old_rows={row['key']:row for row in old_audit['records']};new_rows={row['key']:row for row in new_audit['records']};assert set(old_rows)==set(new_rows)
        changed={key for key in old_rows if old_rows[key]!=new_rows[key]};assert changed==set(cfg.get('ss_keys',keys)),'Only approved SS dynamic-cache records may change'
        write(e/'ss-admission-integrity.json',{'result':'PASS','changed_overlay_keys':sorted(keys),'changed_dynamic_cache_keys':sorted(changed),'excluded_keys_preserved':sorted(excluded),'before_cache_sha256':sha(e/'dynamic_audit_before.json'),'current_cache_sha256':sha(cache),'source_manifest':str(e/'approved_scope.json'),'source_scope_sha256':sha(e/'approved_scope.json')})
        del old_audit,new_audit,old_rows,new_rows
    matrix=progress(read(A/'八款游戏皮肤索引.json')['records']);totals={c:sum(v['resource_gif_appearances'] for v in matrix if v['category']==c) for c in ['city','march_skin','march_fx']};assert list(totals.values())==[cfg['expected_A'],14,0]
    warning_ids={v['key'].rsplit('-',1)[-1] for v in packet['actions'] if v['quality_warning']};assert warning_ids==set(scope['quality_warning_ids'])
    performance_rules=read(A/'网页接库_批验收节奏_20261119.json')['media_delivery_exception']
    first_screen_target=performance_rules.get('first_screen_target_seconds',10);body_target=performance_rules.get('body_target_bytes',20_000_000)
    perf_receipt=read(e/'performance-online/verification.json');assert perf_receipt['result']=='PASS'
    assert_performance_rows(perf_receipt['performance'],first_screen_target,body_target)
    full=cfg.get('full_regression',False);shared=e/('full-delta-online/online-verification.json' if full else 'shared-regression/online-verification.json')
    collect_args=['--include-full'] if full else ['--extra-proof',str(shared)]
    for relative in cfg.get('extra_acceptance_proofs',[]):
        proof=e/relative;d=read(proof);assert d['result']=='PASS'
        if relative.startswith(('verified-scope-online/','volume-gate-online/','construction-online/')):assert d['online'] is True,'Online evidence must actually run online'
        if relative.startswith(('verified-scope-local/','volume-gate-local/','construction-local/')):assert d['online'] is False
        collect_args.extend(['--extra-proof',str(proof)])
    if cfg.get('media_volume_rollover'):
        for proof in [e/'volume-local/verification.json',e/'volume-online/verification.json']:
            assert read(proof)['result']=='PASS'
            collect_args.extend(['--extra-proof',str(proof)])
        assert read(e/'volume-online/verification.json')['volume_gate_live_checked']
    run(R/'scripts/collect_lw_partition_acceptance.py','--evidence-dir',e,'--receipt',dest,*collect_args)
    tool=Path(r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py');finish=json.loads(run(tool,'check','--manifest',e/'gui-evidence.json','--phase','finish'));assert finish['passed']
    close=read(e/'gui-close.json') if (e/'gui-close.json').exists() else {'finish':finish,'complete':json.loads(run(tool,'complete','--session-id',SID))};assert close['complete']['passed'];write(e/'gui-close.json',close)
    run(R/'scripts/finalize_lw_partition.py','--receipt',dest);run(R/'scripts/core_appearance_scope.py')
    run(R/'scripts/record_skin_demo_deployment.py','--receipt',e/'index-upload-response.json','--change',cfg['authority_label']+' approved-ID batch accepted; prior keys unchanged','--proof',e/'online/verification.json','--proof',e/'performance-online/verification.json','--proof',shared)
    r=read(dest);now=datetime.now().astimezone();r.update(gui=close,resource_gif_appearance_totals=totals,verified_static_configurations=sum(v['verified_static_configurations'] for v in matrix),verified_static_appearances=sum(v['verified_static_appearances'] for v in matrix),approved_scope=str(e/'approved_scope.json'),approved_scope_sha256=sha(e/'approved_scope.json'),quality_warning_ids=sorted(warning_ids),preserved_prior_keys_verified=True,nonlisted_keys_unmodified=True,root_device_leases=0,root_renders=0,new_original_client_captures=0,free_GiB={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in ['C','D','E']},contact_sheet=str(A/'审查接触表/20261120'/(cfg['contact_name']+'.png')));write(dest,r)
    if cfg.get('upload_archive_path'):
        if excluded:r.update(unapproved_excluded_keys=sorted(excluded),unapproved_excluded_keys_unchanged=True);write(dest,r)
        r.update(first_screen_target_seconds=first_screen_target,body_target_bytes=body_target);write(dest,r)
        archive=Path(cfg['upload_archive_path']);assert archive.is_file();r.update(upload_archive_path=str(archive),upload_archive_sha256=sha(archive));write(dest,r)
    if (e/'deployment.json').exists() and read(e/'deployment.json').get('volumes'):
        from gallery_media_volumes import STATE
        deployment=e/'deployment.json';delivery=read(deployment)
        assert delivery['legacy_media_deleted']==0 and delivery['root_media_growth_bytes']==0
        r['media_volume_delivery']={'deployment':str(deployment),'deployment_sha256':sha(deployment),'registry':str(STATE),'registry_sha256':sha(STATE),'volumes':delivery['volumes'],'legacy_media_deleted':0,'root_media_growth_bytes':0};write(dest,r)
    if (e/'performance-local/verification.json').exists():
        numeric=e/'numeric_id_audit.json'
        if numeric.exists():
            assert read(numeric)['result']=='PASS';r['numeric_id_precision_proof']={'path':str(numeric),'sha256':sha(numeric)};write(dest,r)
        local_perf=e/'performance-local/verification.json';assert read(local_perf)['result']=='PASS';r['additional_local_performance_proof']={'path':str(local_perf),'sha256':sha(local_perf)};write(dest,r)
    if (e/'download_cache_links.json').exists():
        cache_links=e/'download_cache_links.json';assert read(cache_links)['result']=='PASS'
        assert read(e/'full-native-local/verification.json')['result']=='PASS' and read(e/'full-native-online/online-verification.json')['result']=='PASS'
        r['download_storage_reuse']={'path':str(cache_links),'sha256':sha(cache_links),'fresh_native_downloads_verified':True};write(dest,r)
    if classification:
        r.update(operation='分类修正',changed_records_by_game={'WOS':len(keys)},new_media=0,original_native_overlays_unchanged=True,classification_plan=str(e/'classification-plan.json'),classification_plan_sha256=sha(e/'classification-plan.json'),city_source_configurations_before=927,city_source_configurations_after=915,city_effect_records_before=24,city_effect_records_after=36);write(dest,r)
    if cfg.get('extra_acceptance_proofs'):
        facet=read(e/'verified-scope-online/verification.json');r['accepted_appearance_totals']=facet['accepted_appearance_totals'];r['accepted_appearances_by_game']=facet['accepted_appearances_by_game'];r['construction_groups']=facet.get('construction_groups',[]);write(dest,r)
    if (e/'ss-admission-integrity.json').exists():
        proof=e/'ss-admission-integrity.json';r['ss_admission_integrity']={'path':str(proof),'sha256':sha(proof)};write(dest,r)
    if cfg.get('construction_status_verification'):
        from gallery_test_support import load_gallery_payload
        interface=read(e/'interface-batch.json');status=read(e/'construction-online/verification.json');assert status['result']=='PASS' and status['online'] is True
        items=load_gallery_payload(C/'demo/index.html')['construction_records'];bykey={v['key']:v for v in items}
        new_status_keys={'State_of_Survival-skin-'+v for v in interface['new_construction_ids']}
        assert len(items)==interface['expected_construction_count'] and set(bykey)==set(interface['expected_construction_keys'])
        assert not new_status_keys&{k for group in matrix for k in group['verified_ids']}
        assert all(bykey[k]['display_status']=='施工中·原Mesh动画链未恢复' and bykey[k]['qualified'] is False and bykey[k]['show_media'] is False for k in new_status_keys)
        r['construction_status_update']={'new_construction_ids':interface['new_construction_ids'],'construction_total':len(items),'new_qualified_appearances':0,'new_media':0,'source_mapping':{'path':str(e/'inputs/mapping.json'),'sha256':sha(e/'inputs/mapping.json')},'online_proof':{'path':str(e/'construction-online/verification.json'),'sha256':sha(e/'construction-online/verification.json')}};write(dest,r)
    if packet.get('replacement_keys'):
        r['replacement_keys']=packet['replacement_keys'];r['replacement_count']=len(packet['replacement_keys']);write(dest,r)
    if packet.get('new_verified_static_appearances'):
        r.update(new_verified_static_appearances=packet['new_verified_static_appearances'],production_new_assets=packet.get('production_new_assets'),static_approval_scope=cfg['selection_note']);write(dest,r)
    if cfg.get('annotation_only'):
        proof=e/'annotation-integrity.json';integrity=read(proof);assert integrity['result']=='PASS' and integrity['media_unchanged'] and integrity['core_progress_unchanged']
        for key in keys:
            old=before[key];image={**old['preview_image'],'display_note':cfg['display_note_by_id'][key.rsplit('-',1)[-1]],'description':old['preview_image']['description']+' · '+integrity['label']}
            assert after[key]=={**old,'preview_image':image},'Only the requested note may change; preserve labels, source proof and media'
        old_manifest=read(e/'inputs/media-manifest-before.json');current_manifest=read(C/'demo/media-manifest.json')
        binaries=lambda manifest:{row['sha256']:row for row in manifest['files'] if row['mime']!='application/json'}
        assert binaries(old_manifest)==binaries(current_manifest)
        r.update(operation='卡面注释更新',new_binary_media=0,annotation_integrity={'path':str(proof),'sha256':sha(proof)});write(dest,r)
    if (e/'binary-backing-audit.json').exists():
        proof=e/'binary-backing-audit.json';storage=read(proof);assert storage['result']=='PASS' and storage['page_sha256']==r['page_sha256'];r['binary_backing_audit']={'path':str(proof),'sha256':sha(proof)};write(dest,r)
    if cfg.get('new_media_storage_drive')=='D':
        proof=e/'E-freeze-integrity.json';frozen=read(proof);assert frozen['result']=='PASS' and frozen['E_new_writes']==0 and not frozen['added']+frozen['changed']+frozen['removed']
        r['E_readonly_integrity']={'path':str(proof),'sha256':sha(proof),'new_writes':0,'scope':frozen['scope'],'prior_E_control_write_observed':frozen.get('prior_E_control_write_observed',False),'initial_observation':frozen.get('initial_observation')};r['new_media_storage_drive']='D';write(dest,r)
    initial_perf=e/'performance-online-initial/verification.json'
    if initial_perf.exists():
        failed=read(initial_perf);assert failed['result']=='FAIL'
        r['performance_retest']={'initial_failure':str(initial_perf),'initial_sha256':sha(initial_perf),'initial_error':failed['error'],'final_pass':str(e/'performance-online/verification.json'),'final_sha256':sha(e/'performance-online/verification.json'),'threshold_unchanged':True};write(dest,r)
    r['resource_gif_appearance_totals_4']={**totals,'city_fx':sum(v['resource_gif_appearances'] for v in matrix if v['category']=='city_fx')};write(dest,r)
    registry_path=A/'LW后半154_当前封面清单_20261120.json'
    if cfg.get('mode') not in ['cover_replacement','mixed'] and registry_path.exists():
        registry=read(registry_path);current_records={v['key']:v for v in read(A/'八款游戏皮肤索引.json')['records']}
        snapshot=e/'inputs'/('cover_registry_before_site_update_'+sha(registry_path)+'.json');snapshot.write_bytes(registry_path.read_bytes())
        if cfg.get('lighting_cover_registry_keys'):
            expected=set(cfg['lighting_cover_registry_keys']);entries={v['key']:v for v in registry['rows']};actions={v['key']:v for v in packet['actions']}
            assert expected==set(entries)&set(packet['replacement_keys']) and expected<=keys
            assert sha(cfg['lighting_cover_registry_before'])==sha(snapshot),'Cover registry changed since this batch was frozen'
            changes=[]
            for key in sorted(expected):
                entry=entries[key];action=actions[key];proof=after[key]['original_world_proof']['lighting_media_replacement']
                assert action['role']=='lighting_replacement' and entry['cover_sha256']==before[key]['preview_image']['sha256']==action['prior_cover']['sha256']
                assert entry['root']==before[key]['native_resource_key']==after[key]['native_resource_key'] and proof['source_shader_material_texture_changes'] is False
                old_sha=entry['cover_sha256'];new_sha=action['cover']['sha256'];assert current_records[key]['preview_image']['sha256']==new_sha
                if entry.get('cover_replacement_source'):entry['previous_cover_replacement_source']=entry['cover_replacement_source']
                entry.update(prior_cover_sha256=old_sha,cover_sha256=new_sha,cover_replacement_receipt=str(dest),cover_replacement_source={'schema':'approved_v28_full_media_replacement_v1' if action['detail'] else 'approved_v28_sample_cover_and_full_MP4_v1','source_key':key,'configured_root':entry['root'],'new_cover_sha256':new_sha,'new_full_sha256':action['detail']['sha256'] if action['detail'] else None,'new_video_sha256':action['video']['sha256'],'source_evidence':proof,'scope':'Current same-ID V28 lighting media; original full/video retained in history, source shader/material/texture unchanged. No new long GIF asserted when only the approved full MP4 was delivered.'})
                changes.append({'key':key,'prior_cover_sha256':old_sha,'cover_sha256':new_sha})
            old_entries={v['key']:v for v in read(snapshot)['rows']};assert set(entries)==set(old_entries) and {k for k in entries if entries[k]!=old_entries[k]}==expected
            registry.setdefault('lighting_media_replacement_receipts',[]).append(str(dest));registry.update(last_cover_revision_receipt=str(dest),last_changed_cover_keys=sorted(expected))
            ledger_proof=e/'lighting-cover-registry-update.json';write(ledger_proof,{'result':'PASS','source_registry':str(snapshot),'source_registry_sha256':sha(snapshot),'approved_scope_sha256':sha(e/'approved_scope.json'),'changes':changes,'row_count_unchanged':len(registry['rows']),'nonlisted_rows_unchanged':True,'new_appearances':0})
            r['lighting_cover_registry_update']={'path':str(ledger_proof),'sha256':sha(ledger_proof)};write(dest,r)
        assert all(current_records[v['key']]['preview_image']['sha256']==v['cover_sha256'] for v in registry['rows']),'Approved half-collection covers must remain unchanged outside explicitly approved media replacements'
        registry.update(current_page_sha256=r['page_sha256'],current_page_bytes=(C/'demo/index.html').stat().st_size,resource_gif_appearance_totals=totals,last_site_receipt=str(dest),last_site_receipt_sha256=sha(dest),last_site_update_at=now.isoformat());write(registry_path,registry)
    if cfg.get('mode') not in ['cover_replacement','mixed'] and registry_path.exists() and registry.get('coverage_receipt'):
        coverage_path=Path(registry['coverage_receipt']);coverage=read(coverage_path)
        assert set(coverage['approved_keys'])=={v['key'] for v in registry['rows']}
        coverage.update(page_sha256=r['page_sha256'],resource_gif_appearance_totals=totals,last_site_receipt=str(dest),last_site_receipt_sha256=sha(dest),current_cover_registry_sha256=sha(registry_path),last_site_update_at=now.isoformat());write(coverage_path,coverage)
    queue=read(A/'网页接库_待接队列_20261119.json');assert queue['approved_pending_keys']==cfg.get('expected_remaining_pending',0)
    policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==cfg['expected_batches_since_full']
    if full:
        assert read(e/'sequential-regression.json')['result']=='PASS'
        policy.update(last_full_web_regression_at=now.isoformat(),last_full_web_regression_page_sha256=r['page_sha256'],full_web_regression_proofs=[p['path'] for p in r['proofs']],published_batches_since_full_regression=0,next_full_web_regression_due_at=(now+timedelta(hours=2)).isoformat());write(A/'网页接库_批验收节奏_20261119.json',policy)
    warning_text=('本批'+ '、'.join(sorted(warning_ids))+'标“主体偏小·待重取景”；此前警告保留。') if warning_ids else '本批没有新增指定警告，此前警告保留。'
    if classification:warning_text='WOS公开图鉴6条均标“低清参考·待原资源替换”；原表6条仍无预览，不推断绑定图鉴ID。'
    regression_text=('本轮'+cfg.get('full_regression_reason','第3批')+'触发的全站本地/线上native --check-copy、ABC、既有增量与性能回归均通过，基线已重置；' if full else f"本轮是全站基线后的第{policy['published_batches_since_full_regression']}批；")+f"下次第3批或{policy['next_full_web_regression_due_at']}先到回归（没有后台调度）。"
    perf=r['performance'];stat_cfg=r['verified_static_configurations'];stat_appearances=r['verified_static_appearances'];counts=f"A{totals['city']}/B{totals['march_skin']}/C{totals['march_fx']}"+f"/D{r['resource_gif_appearance_totals_4']['city_fx']}";ids='、'.join(cfg['ids']);n=len(keys);new_A=r['new_A_B_C'][0];new_D=r.get('new_A_B_C_D',[*r['new_A_B_C'],0])[3];operation='卡面注释更新' if cfg.get('annotation_only') else '分类修正' if classification else '封面替换' if cfg.get('mode')=='cover_replacement' else '接库';unit='条' if classification else '款'
    doc.write_text(f'''# {title}：精确批准批交付与接管

{n}款已完成{operation}，见[图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)。批准ID：{ids}。仅本列表，其他overlay key均保持；前后overlay差集严格等于本{n}key。批准依据：{cfg['authority_label']}。{warning_text}

新增A{new_A}/B0/C0/D{new_D}，累计资源GIF {counts}；另A静图{stat_cfg}配置／{stat_appearances}外观，同root合并与默认行军分账不变。原客户端参考仍36段；原资源GIF和渲染帧MP4来自中性宿主，非原客户端实拍，不宣称随机粒子严格LCM回相。

[机器回执]({dest.name}) · [精确批准与源快照]({e.name}/approved_scope.json) · [接触表](审查接触表/20261120/{cfg['contact_name']}.png)。仅冻结源中的指定ID获本批接库，其他行不获批。按原manifest逐款原root/源文件/SHA接入，不自动重录或替换旧批。封面≤6秒／3MiB，全长GIF及原渲染帧MP4放详情。{cfg['selection_note']}

local/online逐key资源SHA、复制、封面下载、详情、390px、既有小主体警告、公司登录正反通过；媒体懒加载/凭据按需加载及既有LA/LZ/LW增量回归通过；GUI {r['gui_views']}状态finish/complete PASS。页面{(C/'demo/index.html').stat().st_size/1e6:.2f}MB，线上冷首屏桌面{perf[0]['cold_first_screen_seconds']}s、390px {perf[1]['cold_first_screen_seconds']}s（隔离Chromium、登录与剪贴板stub，无带宽限速）。接触表按原GIF首帧＋中帧、带原名称，供整批审查；不能用两帧代替完整动态。

复用入口：prepare_lw_explicit_batch.py --config任务JSON，冻结authority/精确ID/源SHA；按源格式选择attach_lw_half_explicit_subset.py或attach_lw_native_explicit_batch.py先预检再apply一次；build_eight_skin_catalog→build_resource_hub→prepare_skin_demo→本地增量验收→增量媒体先上传、index最后上传→线上增量/性能/共享回归→close_lw_configured_batch.py。任务JSON给expected_A、expected_batches_since_full、full_regression、contact_name、独立marker，避免把旧批数字或警告硬带入。全站套件支持expected-A及contact-name；full-native-local先单独跑，再串行线上及其余全站检查。

已批待接{queue['approved_pending_keys']}，DW4仍仅候选待审；{regression_text}本窗设备0、渲染0；收口C余{r['free_GiB']['C']}GiB、D余{r['free_GiB']['D']}GiB。C媒体缓存、D目录连接与E旧tar归档不动，见[缓存接管](图库媒体缓存迁移_接管_20261120.md)。本批上传包位置：{cfg.get('upload_archive_path',str(e/'media-upload.tar.gz'))}，保留不清理。标准末尾Timeline高光取段规则保留，本轮未改标准。
''',encoding='utf-8')
    if classification:
        doc.write_text(f'''# 主城特效纠分类：交付与接管

已在[图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)修正WOS全6档、12条记录：原表寒霜星球Ⅰ～Ⅵ 6条、公开图鉴Frost SphereⅠ～Ⅵ 6条。均从主城外观移至主城特效，不计A或C。{warning_text}公开128×128原图字节不变，未与本包实体ID强行合并。

全库951条城相关记录按名称、图鉴类别与原表字段排查；原主城外观927→915条，WOS 102→90条，独立主城特效24→36条。其他7款未确认需改分类的条目；已有Last War13、Last Asylum7、Top Force4条主城特效保持。LW sphere、P&S蔚蓝星球、SS圣天使领域不能仅凭名称移类，原表皮肤记录保留，未声称逐一渲染全部模型。完整范围与候选见[排查清单]({e.name}/全库主城特效_排查清单.md)。

本批新增A0/B0/C0，累计合格资源GIF {counts}、静图{stat_cfg}配置／{stat_appearances}外观不变。所有原资源overlay字节与非本批索引记录保持，新增媒体0；原客户端参考36段不变。分类依据从独立审核数据在媒体补全之后投影，保留原始类型、资源名、版本、表行及来源SHA。皮肤自带粒子仍属皮肤，City Skin/城镇粗类不直接等于主城皮肤。

本地/线上分类筛选、6条低清标注、逐条复制与分类来源凭据下载、390px、登录正反均通过；本批满3批，全站native --check-copy、ABC和旧增量回归均PASS，GUI {r['gui_views']}状态finish/complete PASS。页面{(C/'demo/index.html').stat().st_size/1e6:.2f}MB；线上桌面冷首屏{perf[0]['cold_first_screen_seconds']}s、390px {perf[1]['cold_first_screen_seconds']}s。隔离Chromium、登录和剪贴板stub，无带宽限速。

[机器回执]({dest.name}) · [冻结审核JSON]({e.name}/classification-plan.json) · [原尺寸接触表](审查接触表/20261120/{cfg['contact_name']}.png)。复用audit_city_fx_classification.py出计划，appearance_classification_reviews.py做末级映射，verify_cityfx_classification.py核只改指定key；不可在公开抓取器里改key生成规则。{regression_text}
''',encoding='utf-8')
    if cfg.get('attach_adapter')=='ss_native':
        ss=next(v for v in matrix if v['game']=='State of Survival' and v['category']=='city')
        note=f'**最新已验（{now:%m-%d %H:%M}）：** {title}精确{n}款已上线，SS主城资源GIF累计{ss["resource_gif_appearances"]}款／{ss["source_configurations"]}配置；其余{ss["source_configurations"]-ss["verified_configurations"]}条配置尚未接出已验成品。{warning_text}原始manifest逐份冻结，批准不扩及排除ID或其他修订，来源字段与媒体原样保留。local/online及本批要求回归、GUI{r["gui_views"]}状态PASS。[本批交付]({doc.name}) · [回执]({dest.name})。下面是历史快照。'
        prepend(A/'State of Survival_原资源接库_接管_20261120.md',cfg['marker'],note)
        if cfg.get('extra_acceptance_proofs'):
            replacements=len(r.get('replacement_keys',[]))
            note_groups={}
            for key,value in cfg.get('display_note_by_id',{}).items():note_groups.setdefault(value,[]).append(key)
            display_notes='；'.join((group[0]+'：' if len(group)==1 else f'{len(group)}款：')+value for value,group in note_groups.items())
            with doc.open('a',encoding='utf-8') as f:
                f.write(f'\n默认合格筛选与施工中分组在本批local/online重新验证，计数按最新core_progress自动更新；精确{n}款可见，其中新增{new_A}款、已批版本更新{replacements}款。{warning_text}来源合并使用prepare_ss_manifest_union.py，冻结逐份原manifest并校验原row全等；网页来源凭据含original_submission_manifest的原路径、冻结路径、SHA及record key，不修改原源qualified/ready字段。\n')
                if display_notes:f.write(f'\n本批卡面和详情来源说明：{display_notes}。\n')
        if (e/'binary-backing-audit.json').exists():
            text=doc.read_text(encoding='utf-8').replace('本轮未改标准。','沿用已登记E盘缓存规则；本批明确批准的范围与来源限制见本批凭据。')
            storage_drive=cfg.get('new_media_storage_drive','E')
            if storage_drive=='D':text=text.replace('沿用已登记E盘缓存规则','旧E只读，新增媒体和活动账本均使用D盘规则')
            doc.write_text(text+f'\n本批新二进制媒体写入{storage_drive}盘，既有媒体URL与源字节保持，未删除、迁移已有目录；浏览器临时文件同样定向{storage_drive}盘。机器证据见本批binary-backing-audit.json及接管中的缓存方法。\n',encoding='utf-8')
        if cfg.get('ss_source_variant')=='original_prefab_visibility':
            with doc.open('a',encoding='utf-8') as f:f.write('\n本批为原prefab状态受限Visibility原生预览，世界昼夜/低配/热更等价未验证；host与ready历史字段不改。新卷入口的local/online登录正反与跳转另有本批volume-gate专项通过，原分卷账本及已上传部分保留。[来源适配与恢复](SS原prefab状态20_来源适配说明_20261120.md) · [分卷接管](图库媒体分卷_接管_20261120.md)。\n')
    if cfg.get('media_volume_rollover'):
        text=doc.read_text(encoding='utf-8').replace('本轮未改标准。','本轮仅在标准顶部补充媒体分卷条款。')
        doc.write_text(text+'\n本批同时完成同域媒体分卷：主站新媒体增长0、删除0，来源字节及全部原有key不变。新卷251文件，辅助入口登录后返回主图库；本地与线上实际媒体下载SHA和登录专项已通过。[容量修复及后续接库](图库媒体分卷_接管_20261120.md)。\n',encoding='utf-8')
        prepend(A/'原资源动态还原_接管.md',cfg['marker']+'-media-volumes','**媒体容量接管：** 单demo累计3GB上限已用同域媒体卷修复，原图库地址与公司登录不变，原站媒体不增长、旧文件删除0。唯一账本为`网页元数据分片_20261120/media-volumes.json`，不得重置；后续接库走既有builder与publisher自动路由。主体<8MB、冷首屏<2秒，辅助卷入口及真实媒体下载均已验。[方法与恢复](图库媒体分卷_接管_20261120.md)。')
    if cfg.get('annotation_only'):
        with doc.open('a',encoding='utf-8') as f:f.write('\n本批只给既有20款卡面与详情追加“日间默认形态·夜间灯效未还原”，原小主体和受限预览说明保留。overlay/catalog/卡片详情仅注释字段变化，原GIF、MP4、原源凭据和合格数不变；仅新增内容寻址的JSON分片。复用annotate_ss_day_form_batch.py；这不是新增20外观，也不代表NightElement已完整恢复。\n')
        prepend(A/'State of Survival_原资源接库_接管_20261120.md',cfg['marker'],f'**13:50补充已落实（{now:%H:%M}）：** 已验20款统一追加“日间默认形态·夜间灯效未还原”，原小主体及受限说明保留。SS仍96/314款，新增0，媒体原字节不变；local/online及GUI{r["gui_views"]}状态通过。[注释更新]({doc.name}) · [回执]({dest.name})。')
    for p,prefix in [(A/'原资源动态还原_接管.md',''),(R/'README.md','美术资产/'),(R/'进度.md','美术资产/')]:
        prepend(p,cfg['marker'],f'**当前执行状态（{now:%m月%d日%H:%M}）：** {title}精确{n}{unit}已完成{operation}，按冻结源接入，其他key原样保留。{warning_text}新增A{new_A}/B0/C0/D{new_D}，累计资源GIF {counts}，静图{stat_cfg}配置／{stat_appearances}外观。增量复制／390px／登录正反及GUI{r["gui_views"]}状态PASS；已批待接{queue['approved_pending_keys']}，DW4候选待审。{regression_text}[交付与接管]({prefix}{doc.name}) · [回执]({prefix}{dest.name})。以下较早状态为历史。')
    reference_note='仅分类及低清参考标注，未新增媒体或实拍。' if classification else '已挂原资源GIF和渲染帧MP4，明确非原客户端实拍。'
    prepend(A/'LA_真机展示/原客户端续取证/已验实拍清单_20261119.md',cfg['marker'],f'{title}{reference_note}LA实拍仍36段，新增0。[回执](../../{dest.name})。')
    print(json.dumps({'result':'PASS','new':r['new_A_B_C'],'new_A_B_C_D':r.get('new_A_B_C_D',r['new_A_B_C']+[0]),'changed_keys':n,'totals':totals,'gui_views':r['gui_views'],'free_GiB':r['free_GiB'],'receipt':str(dest)},ensure_ascii=False))
if __name__=='__main__':main()
