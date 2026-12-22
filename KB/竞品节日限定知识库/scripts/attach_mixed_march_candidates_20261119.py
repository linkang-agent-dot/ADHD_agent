"""Plan/apply original-world motion attachments without inventing model assets.

Default is dry-run. Apply requires explicit reviewer attestation and expected
overlay SHA. This script never edits the index, builder, HTML or original media.
LastZ accepted staging media supersedes earlier media in the source contract.
"""
import argparse,copy,hashlib,json,os,uuid
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit,parse_qsl
from PIL import Image

ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
CONTRACT=ROOT/'美术资产/行军动作还原/混合行军候选_附件合同_20261119.json'
INDEX=ROOT/'美术资产/八款游戏皮肤索引.json'
OVERLAYS=CACHE/'native_appearance_overlays.json'
STAGING=ROOT/'美术资产/交付暂存/LastZ_20261119'
HASHES={}

def digest(raw):return hashlib.sha256(raw).hexdigest()
def sha(path):
    path=Path(path)
    if str(path) not in HASHES:
        h=hashlib.sha256()
        with path.open('rb') as stream:
            for b in iter(lambda:stream.read(1024*1024),b''):h.update(b)
        HASHES[str(path)]=h.hexdigest()
    return HASHES[str(path)]
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def verify(path,expected):assert sha(path)==expected,('SHA mismatch',str(path));return expected
def canonical(value):
    if isinstance(value,dict):return {k:canonical(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [canonical(v) for v in value]
    if isinstance(value,int) and not isinstance(value,bool) and abs(value)>2**53:return str(value)
    return value
def encode(data):return json.dumps(canonical(data),ensure_ascii=False,indent=2,allow_nan=False).encode('utf-8')
def manifest_ref(path):return {'path':str(path),'sha256':sha(path)}

def proven_url(source):
    """Only an exact successful download receipt can provide an API URL."""
    path=Path(source['local_path']);receipt_path=path.with_suffix(path.suffix+'.receipt.json')
    if not receipt_path.is_file():return None,None
    r=read(receipt_path);endpoint=r.get('endpoint')
    if r.get('http')!=200 or r.get('exit')!=0 or r.get('bytes')!=path.stat().st_size:return None,None
    if not isinstance(endpoint,str) or not endpoint.startswith('/api/'):return None,None
    split=urlsplit(endpoint)
    if split.scheme or split.netloc:return None,None
    if any(any(s in key.lower() for s in ['key','token','auth','secret','signature']) for key,_ in parse_qsl(split.query)):return None,None
    if r.get('sha256') and r['sha256']!=source['sha256']:return None,None
    return 'https://gamelab.tap4fun.com'+endpoint,manifest_ref(receipt_path)

def source_bundle(path,sha256):
    return {'local_path':str(path),'sha256':sha256,'api_relative_path':None}

def accepted_staging(row,manifest,leader,authority,s4=False,contract=None):
    c=copy.deepcopy(contract or {});ident=str(row['id']);assert leader.get('library_accepted') is True
    accepted=leader['gif_sha256' if s4 else 'accepted_gif_sha256'];assert accepted[ident]==row['gif_sha256'];assert row['body_original_run_accepted'] and row['reviewed_all_frames']
    if contract:
        assert c['key']==row['key'] and c['model']==row['model'] and c['root_id']==row['root_id']
        assert c['source_animation_clip_id']==row['source_clip_id'] and c['source_prefab_bundle']['sha256']==row['source_prefab_sha256'] and c['source_motion_bundle']['sha256']==row['source_clip_bundle_sha256']
        assert abs(c['source_clip_duration_seconds']-row['source_duration_seconds'])<1e-8
    else:
        verify(row['source_prepared'],row['source_prepared_sha256']);prepared=read(row['source_prepared']);state=prepared['source_run'];assert str(state['clip']['m_PathID'])==row['source_clip_id'] and state['name']=='run';assert prepared['root_id']==row['root_id'] and prepared['model']==row['model']
        c={'project':'lastz','key':row['key'],'model':row['model'],'name':row['name'],'root_id':row['root_id'],'motion_source_type':'AnimationClip','source_asset_id':row['source_clip_id'],'source_animation_clip_id':row['source_clip_id'],'state_name':'run','raw_state':state,'original_animation_name':row['source_clip'],'original_fps':row['source_sample_rate'],'source_fps':row['source_sample_rate'],'source_clip_duration_seconds':row['source_duration_seconds'],'source_display_frames':row['rendered_frames'],'source_loop_time':row['source_loop'],'source_prefab_bundle':source_bundle(row['source_prefab'],row['source_prefab_sha256']),'source_motion_bundle':source_bundle(row['source_clip_bundle'],row['source_clip_bundle_sha256']),'skeleton':{'source_type':'OriginalRuntimeAnimatorAvatar','avatar_asset_id':row['source_avatar_id'],'avatar_cab':prepared.get('source_avatar_cab'),'actor_path':prepared.get('animator_path'),'ancestor_chain':prepared.get('animator_chain')},'GPU':None,'body_mesh_omissions':[],'omitted_renderers':[],'generic_shadow_omissions':[],'extra_animators_unrestored':[],'legacy_animations_unrestored':[],'other_animation_components':[],'material_features_pending':[],'default_reference_only':False,'counts_as_skin_completion':True,'provenance':{'manifest_path':str(manifest),'manifest_sha256':sha(manifest),'support_inputs':[{'path':row['source_prepared'],'sha256':row['source_prepared_sha256']}]},'geometry_source_type':'original_mesh_CPU_native_skinning','source_timeline_verification_claim':{'decoded_timeline_matches_original_quantized_frames':row['decoded_timeline_matches_original_quantized_frames']}}
    c.update(name=row['name'],gif=row['gif'],gif_sha256=row['gif_sha256'],gif_frames=row['gif_frames'],gif_frame_durations_ms=row['frame_durations_ms'],quantized_gif_duration_seconds=row['duration_seconds'],contact_sheet=row['all_frames_contact_sheet'],first_frame=row['first_frame'],middle_frame=row['middle_frame'],evidence=row['evidence'],initial_visible_emitting_PS_pending=row['initial_visible_emitting_particle_count'],initial_enabled_trails_pending=row['initial_visible_trail_count'],complete_game_presentation_accepted=False)
    if row.get('evidence_sha256'):verify(row['evidence'],row['evidence_sha256'])
    c['accepted_staging']=manifest_ref(manifest);c['leader_acceptance']=manifest_ref(authority);c['accepted_row_gaps']=copy.deepcopy(row.get('gaps',[]));c['accepted_effects_audit']=copy.deepcopy(row.get('effects_audit',[]));c['accepted_material_uv_evidence']=copy.deepcopy(row.get('uv_evidence'));c['body_original_run_accepted']=True;c['source_initial_visible_component_set_complete']=row['source_initial_visible_component_set_complete'];c['leader_reviewed_all_frames']=True;c['leader_approved_gif_sha256']=accepted[ident]
    c['default_acquisition']=not s4;c['default_reference_only']=not s4;c['acquisition_classification']='非默认B · S4获取（是否付费/在售未证）' if s4 else '默认获取 · type_gain=1常规战车（不计非默认B）';c['counts_toward_skin_category']=s4
    if not s4:c['counts_as_skin_completion']=False
    c['qualification_authority']={'manifest':manifest_ref(authority),'README':manifest_ref(manifest.parent/'README.md'),'original_type_gain':row['type_gain'],'original_index_is_default_unchanged':True,'replaces_stale_contract_category_qualification':True}
    c['scope_note']='只还原原run，原model_effect中的attack/bullet/hit不在本批范围；原客户端Shader/镜头等价未证。' if s4 else '默认车本体原run通过；原轮迹/粒子/全局材质分支缺口按交付保留，离线宿主无法等价项不冒称已补。'
    return c

def load_candidates(args):
    data=read(args.contract);assert data['candidate_only'];records=copy.deepcopy(data['records']);assert len(records)==23
    manifest=STAGING/'交付清单.json';authority=STAGING/'leader验收_1757.json';leader=read(authority);rows={r['key']:r for r in read(manifest)['records']};assert len(rows)==15
    for i,c in enumerate(records):
        if c['project']=='lastz':records[i]=accepted_staging(rows[c['key']],manifest,leader,authority,contract=c)
        else:
            c['default_acquisition']=c['default_reference_only'];c['acquisition_classification']='默认原动作共享根参考（40000/49900原is_default各自保留）' if c['default_reference_only'] else '原非默认行军外观来源候选（不推断付费/限定）';c['leader_reviewed_all_frames']=False
            if c['default_reference_only']:c['counts_as_skin_completion']=False;c['counts_toward_skin_category']=False
    if args.extra_s4:
        base=STAGING/'S4恐龙3款';s4_manifest=base/'交付清单.json';authority=base/'leader验收_1803.json';leader=read(authority);checks=read(base/'验收结果.json');assert checks['result']=='PASS'
        s4=read(s4_manifest);assert s4['count']==3 and s4['frame_count']==84
        for row in s4['records']:
            assert row['type_gain']=='10' and row['default_acquisition'] is False and row['initial_visible_emitting_particle_count']==row['initial_visible_trail_count']==0
            check=next(r for r in checks['records'] if r['id']==row['id']);assert check['source_sha_ok'] and check['full_native_frame_bounds_ok']
            records.append(accepted_staging(row,s4_manifest,leader,authority,s4=True))
    for c in records:c['input_contract_ref']=manifest_ref(args.contract) if c['key'] not in ['lastz-skin-40005','lastz-skin-40006','lastz-skin-40007'] else copy.deepcopy(c['accepted_staging'])
    assert len({(r['project'],r['root_id']) for r in records})==len(records)
    return records

def actual_media(c):
    verify(c['gif'],c['gif_sha256']);durations=[]
    with Image.open(c['gif']) as im:
        n=im.n_frames;size=im.size
        for frame in range(n):im.seek(frame);durations.append(im.info['duration'])
    assert n==c['gif_frames'] and n>1 and durations==c['gif_frame_durations_ms'];assert abs(sum(durations)/1000-c['quantized_gif_duration_seconds'])<1e-8
    return n,durations,size

def completeness(c,reviewed):
    ps=c.get('initial_visible_emitting_PS_pending');trails=c.get('initial_enabled_trails_pending');extra=c.get('extra_animators_unrestored');body=c.get('body_mesh_omissions');material=c.get('material_features_pending');legacy=c.get('legacy_animations_unrestored');omitted=c.get('omitted_renderers') or []
    pending=[]
    if ps is None:pending.append('初始可见粒子数未声明')
    elif ps:pending.append(f'原初始可见发射粒子{ps}个未恢复')
    if trails is None:pending.append('原轮迹启用数未声明，不能按0验完整')
    elif trails:pending.append(f'原轮胎/地面尾迹{trails}条未恢复')
    if body:pending.append(f'独立原刚体效果Mesh{len(body)}个未恢复')
    if extra:pending.append(f'额外FX Animator{len(extra)}个未恢复')
    if legacy and not c.get('source_initial_visible_component_set_complete'):pending.append(f'源legacy/idle组件{len(legacy)}个未复现（对象作用见来源）')
    if material:pending.append('源材质/全局分支未完整恢复')
    if omitted:pending.append(f'源省略Renderer{len(omitted)}个另列，不能因PS0判完整')
    if c.get('accepted_staging'):
        # Leader scope accepts the known initial run components, not Unity equivalence.
        complete=bool(reviewed and c['source_initial_visible_component_set_complete'] and ps==0 and trails==0 and not body and not extra and not material)
    else:complete=False  # No typed authority proving all unknown DW effect layers complete.
    return complete,pending

def proof(c,index_row):
    resource_keys=copy.deepcopy(index_row.get('resource_keys',{}));assert c['model'] in resource_keys.values(),('Exact original resource key missing',index_row['key'],c['model'],resource_keys)
    src=c.get('accepted_staging') or {'path':c['provenance']['manifest_path'],'sha256':c['provenance']['manifest_sha256']}
    return {'schema':'original_world_motion_proof_v1','project':c['project'],'source_key':index_row['key'],'source_model':c['model'],'original_resource_keys':resource_keys,'root_id':c['root_id'],'source_prefab':{'path':c['source_prefab_bundle']['local_path'],'sha256':c['source_prefab_bundle']['sha256']},'motion_source_type':c['motion_source_type'],'source_asset_id':c['source_asset_id'],'source_animation_clip_id':c['source_animation_clip_id'],'state_name':c['state_name'],'raw_state':copy.deepcopy(c['raw_state']),'source_motion_bundle':{'path':c['source_motion_bundle']['local_path'],'sha256':c['source_motion_bundle']['sha256']},'source_manifest':copy.deepcopy(src),'source_contract':copy.deepcopy(c['input_contract_ref']),'source_original_frozen_manifest':copy.deepcopy(c['provenance']),'evidence':c['evidence'],'avatar_asset_id':c['skeleton']['avatar_asset_id'],'skeleton':copy.deepcopy(c['skeleton']),'GPU':copy.deepcopy(c.get('GPU')),'geometry_source_type':c['geometry_source_type'],'no_remote_model_asset_fabricated':True}

def classification(c):
    return {'default_reference_only':bool(c['default_reference_only']),'default_acquisition':bool(c['default_acquisition']),'acquisition_classification':c['acquisition_classification'],'counts_toward_skin_category':bool(c['counts_toward_skin_category']),'counts_as_skin_completion':c.get('counts_as_skin_completion'),'acquisition_classification_authority':copy.deepcopy(c.get('qualification_authority'))}

def merge_links(old,new):
    result=copy.deepcopy(old or [])
    for item in new:
        if item not in result:result.append(item)
    return result

def plan(c,index_rows,overlays,args):
    count,durations,size=actual_media(c);aliases=c.get('aliases') or [{'key':c['key']}];keys=[a['key'] for a in aliases];reviewed=args.reviewed_all_frames or c.get('leader_reviewed_all_frames',False);complete,pending=completeness(c,reviewed);flags=classification(c);links=[];files=[]
    for label,bundle in [('原world Prefab包',c['source_prefab_bundle']),('原GPU矩阵动作数据包' if c['motion_source_type']=='GPUSkinningAnimation' else '原AnimationClip与层级资源包',c['source_motion_bundle'])]:
        url,receipt=proven_url(bundle);files.append({'path':bundle['local_path'],'sha256':bundle['sha256'],'source_url':url,'URL_receipt':receipt})
        if url:links.append({'label':label,'url':url})
    kind='原GPU矩阵动作' if c['motion_source_type']=='GPUSkinningAnimation' else '原AnimationClip'
    note=f"原world根{c['root_id']}，{kind} {c['source_clip_duration_seconds']:.6g}秒，源{c['original_fps']:g}fps，GIF量化展示{sum(durations)/1000:g}秒；完整主体/原run，固定玩家斜俯视。"
    if c.get('GPU'):note+=f" GPUSkinningAnimation资产{c['source_asset_id']}内嵌run[{c['GPU']['embedded_state_index_zero_based']}]，矩阵纹理{c['GPU']['matrix_texture_id']}，起始pixel{c['GPU']['matrix_pixels_start']}；无AnimationClip/Avatar冒名。原倍速/端点宿主规则未取到。"
    note+=' '+c['acquisition_classification']+'。'
    if pending:note+=' 随附效果待补：'+'；'.join(pending)+'。'
    note+=' '+c.get('scope_note','离线源主体动作还原；原Shader、场景辅助和运行时切换等价未证。')
    media_label='原行军动作还原 · 完整周期GIF'+(' · 默认获取参考' if flags['default_reference_only'] else '')+(' · 随附效果待补' if not complete else '')
    changed={};skipped=[];metadata_only=[];attached=[];names=[];proofs=[]
    for key in keys:
        row=index_rows[key];assert row['project']==c['project'];p=proof(c,row);existing=copy.deepcopy(overlays.get(key,{}));has_attachment=bool(existing and (existing.get('preview_image') or existing.get('native_march_batch') or existing.get('march_motion_review') or existing.get('original_client_presentation')))
        if has_attachment and not args.replace_existing:
            # Correct the newly authorized classification without replacing any media.
            updated={**existing,**flags}
            if updated!=existing:changed[key]=updated;metadata_only.append({'key':key,'classification':flags,'preview_preserved':True})
            skipped.append({'key':key,'reason':'existing attachment preserved; use --replace-existing only for deliberate media replacement','current_gif':(existing.get('preview_image') or {}).get('path'),'desired_gif':c['gif'],'classification_only_applied':updated!=existing});continue
        binding=f"原表key={key} → source_model={c['model']} → 原Prefab rootPathID={c['root_id']} → {c['motion_source_type']} assetPathID={c['source_asset_id']} → 原{c['state_name']}；原资源本体动画，非客户端实拍。"
        review={'reviewed':bool(reviewed),'reviewed_all_frames':bool(reviewed),'complete_visible_subject':bool(reviewed),'complete_original_run_segment':bool(reviewed),'complete_visible_appearance':complete,'complete_game_presentation_accepted':False,'moving':True,'motion_source_type':c['motion_source_type'],'movement_scope':'Original source run only; host world-path translation not simulated','original_clip_loop_time':c.get('source_loop_time'),'active_visible_particle_branches_unrestored':c.get('initial_visible_emitting_PS_pending'),'initial_enabled_trails_unrestored':c.get('initial_enabled_trails_pending'),'omitted_body_renderers':c.get('body_mesh_omissions'),'omitted_renderers':c.get('omitted_renderers'),'extra_animators_unrestored':c.get('extra_animators_unrestored'),'legacy_animations_unrestored':c.get('legacy_animations_unrestored'),'material_features_pending':c.get('material_features_pending'),'source_scope':c.get('source_visibility_scope',c.get('scope_note')),'source_manifest':p['source_manifest']['path'],'evidence':c['evidence'],'source_model_binding':p,'pending_effects':pending}
        picture={**copy.deepcopy(existing.get('preview_image') or {}),'path':c['gif'],'label':media_label,'source_url':links[0]['url'] if links else None,'width':size[0],'height':size[1],'frames':count,'description':note,'binding':binding,'source_model':c['model'],'binding_role':'original_world_motion','original_world_proof':p}
        update={'preview_image':picture,'source_level':'原行军动作还原 GIF'+(' · 默认获取参考' if flags['default_reference_only'] else '')+(' · 随附效果待补' if not complete else ''),'asset_status':note,'native_resource_key':c['model'],'native_animation':c['state_name'],'native_resource_links':merge_links(existing.get('native_resource_links'),links),'native_resource_files':merge_links(existing.get('native_resource_files'),files),'march_motion_review':review,'original_world_proof':p,'source_model_binding':{'schema':'original_world_motion_binding_v1','source_model':c['model'],'original_resource_keys':copy.deepcopy(row.get('resource_keys',{})),'exact_original_index_resource_key_match':True,'proof_location':'preview_image.original_world_proof','no_remote_model_asset_fabricated':True},'prior_resource_preview':copy.deepcopy(existing.get('prior_resource_preview',existing.get('preview_image',row.get('preview_image')))),'native_march_batch':str(args.receipt),**flags}
        proposed={**existing,**update}
        if existing and args.replace_existing:proposed['previous_mixed_attachment_overlay']=existing
        assert 'is_default' not in update and all(proposed[k]==v for k,v in existing.items() if k not in update)
        changed[key]=proposed;attached.append(key);names.append(row['name']);proofs.append(p)
    record=None
    if attached:
        record={'project':c['project'],'model':c['model'],'keys':attached,'names':names,'gif':c['gif'],'gif_sha256':c['gif_sha256'],'frames':count,'durations_ms':durations,'source_duration_seconds':c['source_clip_duration_seconds'],'presentation_duration_seconds':sum(durations)/1000,'source_sample_rate':c['original_fps'],'default_reference_only':flags['default_reference_only'],'default_acquisition':flags['default_acquisition'],'acquisition_classification':flags['acquisition_classification'],'counts_toward_skin_category':flags['counts_toward_skin_category'],'counts_as_skin_completion':flags['counts_as_skin_completion'],'complete_visible_appearance':complete,'active_visible_particle_branches_unrestored':c.get('initial_visible_emitting_PS_pending'),'initial_enabled_trails_unrestored':c.get('initial_enabled_trails_pending'),'reviewed_all_frames':bool(reviewed),'source_manifest':proofs[0]['source_manifest']['path'],'source_files':files,'source_clip_id':c['source_animation_clip_id'],'source_asset_id':c['source_asset_id'],'source_animation_clip_id':c['source_animation_clip_id'],'motion_source_type':c['motion_source_type'],'source_avatar_id':c['skeleton']['avatar_asset_id'],'root_id':c['root_id'],'evidence':c['evidence'],'contact_sheet':c['contact_sheet'],'source':proofs[0],'proofs_by_key':dict(zip(attached,proofs)),'notes':note}
    return changed,record,skipped,metadata_only

def cas_write(path,expected,content):
    assert digest(path.read_bytes())==expected,'CAS conflict before temporary write'
    temp=path.with_name(path.name+'.mixed-'+uuid.uuid4().hex+'.tmp')
    with temp.open('xb') as stream:stream.write(content);stream.flush();os.fsync(stream.fileno())
    assert digest(path.read_bytes())==expected,('CAS conflict; target preserved, small temporary retained',str(temp))
    os.replace(temp,path);assert digest(path.read_bytes())==digest(content),'Overlay post-write verification failed'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--contract',type=Path,default=CONTRACT);ap.add_argument('--index',type=Path,default=INDEX);ap.add_argument('--overlays',type=Path,default=OVERLAYS);ap.add_argument('--receipt',type=Path);ap.add_argument('--extra-s4',action='store_true');ap.add_argument('--reviewed-all-frames',action='store_true');ap.add_argument('--replace-existing',action='store_true');ap.add_argument('--expected-overlay-sha');ap.add_argument('--expected-index-sha');mode=ap.add_mutually_exclusive_group();mode.add_argument('--dry-run',action='store_true');mode.add_argument('--apply',action='store_true');args=ap.parse_args()
    if args.receipt is None:args.receipt=ROOT/('美术资产/行军动作还原/混合附件器_'+('apply' if args.apply else 'dryrun')+'_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:6]+'.json')
    assert not args.receipt.exists(),'Choose a new independent receipt path'
    if args.apply:assert args.reviewed_all_frames and args.expected_overlay_sha,'Apply requires root --reviewed-all-frames and --expected-overlay-sha from reviewed dry-run'
    original=args.overlays.read_bytes();overlay_sha=digest(original);index_bytes=args.index.read_bytes();index_sha=digest(index_bytes);overlays=json.loads(original.decode('utf-8-sig'));index_rows={r['key']:r for r in json.loads(index_bytes.decode('utf-8-sig'))['records']}
    if args.expected_overlay_sha:assert overlay_sha==args.expected_overlay_sha,'Expected overlay SHA differs before planning'
    if args.expected_index_sha:assert index_sha==args.expected_index_sha,'Expected original index SHA differs'
    candidates=load_candidates(args);proposed=copy.deepcopy(overlays);changed={};rows=[];skipped=[];metadata=[]
    for c in candidates:
        changes,row,skip,meta=plan(c,index_rows,proposed,args);assert not(set(changed)&set(changes)),'Duplicate physical alias target';changed.update(changes);proposed.update(changes)
        if row:rows.append(row)
        skipped+=skip;metadata+=meta
    for key,value in overlays.items():
        if key not in changed:assert proposed[key]==value,'Unrelated overlay changed'
    output=encode(proposed);assert digest(args.index.read_bytes())==index_sha,'Index changed concurrently during plan';assert digest(args.overlays.read_bytes())==overlay_sha,'Overlay changed concurrently during plan'
    receipt={'at':datetime.now().astimezone().isoformat(),'status':'applied_pending_web_verification' if args.apply else 'dry_run_not_applied','published':False,'applied':bool(args.apply),'records':rows,'root_gifs':len(rows),'configurations':sum(len(r['keys']) for r in rows),'complete_roots':sum(r['complete_visible_appearance'] for r in rows),'partial_roots':sum(not r['complete_visible_appearance'] for r in rows),'frames':sum(r['frames'] for r in rows),'source_batches':sorted({r['source_manifest'] for r in rows}),'input_candidates':len(candidates),'input_frames':sum(c['gif_frames'] for c in candidates),'input_default_reference_roots':sum(c['default_reference_only'] for c in candidates),'input_nondefault_category_candidates':sum(c['counts_toward_skin_category'] for c in candidates),'skipped_existing':skipped,'metadata_only_updates':metadata,'overlay_path':str(args.overlays),'expected_overlay_sha256':overlay_sha,'proposed_overlay_sha256':digest(output),'index_path':str(args.index),'original_index_sha256':index_sha,'changed_keys':list(changed),'proposed_overlay_entries':changed,'source_contract':manifest_ref(args.contract),'extra_s4':bool(args.extra_s4),'builder_required_support':{'binding_role':'original_world_motion','proof_path':'preview_image.original_world_proof (also overlay.original_world_proof)','proof_schema':'original_world_motion_proof_v1','validation':'source_model exact in original resource_keys.values plus source_prefab/root_id/source hashes; model_assets may be absent; never invent remote model assets','classification_passthrough':['default_reference_only','default_acquisition','acquisition_classification'],'default_reference_rule':'is_default OR default_reference_only OR default_acquisition'},'limits':'Original body/run preview acceptance and known initial effect-layer completeness are separate from native Unity/client equivalence. Regular LastZ15 are default acquisition regardless of stale original is_default; S4three nondefaultB have explicit 1803 authority. No paid/current-sale inference. Existing attachments default preserved; classification-only corrections do not replace media.'}
    if args.apply:cas_write(args.overlays,overlay_sha,output);receipt['actual_overlay_sha256']=digest(args.overlays.read_bytes())
    else:assert args.overlays.read_bytes()==original and args.index.read_bytes()==index_bytes,'Dry-run changed source files'
    args.receipt.parent.mkdir(exist_ok=True,parents=True);args.receipt.write_bytes(encode(receipt));print(json.dumps({k:v for k,v in receipt.items() if k in ['status','applied','root_gifs','configurations','complete_roots','partial_roots','frames','input_candidates','input_frames','input_default_reference_roots','input_nondefault_category_candidates','expected_overlay_sha256','proposed_overlay_sha256']},ensure_ascii=False));print('RECEIPT',str(args.receipt))

if __name__=='__main__':main()
