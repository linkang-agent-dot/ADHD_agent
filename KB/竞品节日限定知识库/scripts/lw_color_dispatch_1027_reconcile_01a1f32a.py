"""Reconcile late LW color-repair dispatch with the existing producer's frozen evidence; add explicitly named Taxi Lord as unresolved, no rerender/reapproval."""
from pathlib import Path
from datetime import datetime
import json,hashlib,copy
A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');C=A/'LW角色发黑_01a1f6a7';D=Path('D:/CompetitorRender/LWColorFollowup_01a1f32a_20261120');O=A/'LW角色发黑_补达1027_01a1f32a';sources={}
def rd(p):
 raw=p.read_bytes();sources[str(p)]=hashlib.sha256(raw).hexdigest();return json.loads(raw.decode('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
original_path=A/'LW角色发黑_修复清单_20261120.json';original=rd(original_path);all_shader=rd(C/'冲刺_1356/全部角色Shader精确ID_1404.json');supp=rd(C/'冲刺_1356/筛外182_视觉补列候选.json');state_path=C/'冲刺_1356/当前进度与接管.json';state=rd(state_path);index_path=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/150款报审总索引/manifest.json');index=rd(index_path)
assert original['approved_IDs_audited']==314 and original['front_approved_IDs']==122 and all_shader['character_count']==280
risk=set(original['repair_candidate_ids']);extra=set(supp['candidate_ids']);assert len(risk)==98 and len(extra)==56 and not risk&extra
bulk={r['id']:r for r in index['records']};samples=set(index['method_approved_samples']);no_replacement={r['id'] for r in index['no_replacement_source_audits']};assert len(bulk)==150 and len(samples)==3 and len(no_replacement)==1
assert set(bulk)|samples|no_replacement==risk|extra and not set(bulk)&samples and not samples&no_replacement
for b in index['batches']:assert sha(Path(b['path']))==b['sha256']
approved=set(state['bulk_approved_IDs']);assert len(approved)==state['bulk_approved_count'] and approved<=set(bulk)
close_path=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW收口_2107/收口结论.json');close=rd(close_path);preserved={r['id']:r for r in close['original_preservation']};night_path=Path(close['night_mapping']);assert sha(night_path)==close['night_mapping_sha256'];night=rd(night_path)
assert set(preserved)=={'16023','16027'} and approved==set(bulk)-{'16027'} and len(approved)==149 and close['pending_new_media_approval']==0
assert {r['id'] for r in night['records']}==approved and len(night['keep_original'])==2
approval_records={};approval_proofs=[]
for evt in state['bulk_approval_events']:
 p=Path(evt['approved_manifest']);assert sha(p)==evt['approved_manifest_sha256'];m=rd(p);assert set(evt['ids'])=={r['id'] for r in m['records']}
 for r in m['records']:
  sid=r['id'];assert r['ready_for_gallery'] and sid in bulk
  assert all(r[k]['sha256']==bulk[sid][k]['sha256'] for k in ['cover','detail','mp4','original_frames'])
  assert sid not in approval_records;approval_records[sid]=dict(manifest=str(p),sha256=sha(p),dispatch_at=evt['dispatch_at'])
 approval_proofs.append(dict(manifest=str(p),sha256=sha(p),ids=evt['ids']))
assert set(approval_records)==approved
packet_path=A.parent.parent/'审查接触表/20261120/LW角色发黑_三款_01a1f6a7_1127/manifest.json';packet=rd(packet_path);method_path=Path(state['method_approved']['evidence']);method=rd(method_path);assert method['verdict']=='approved' and sha(packet_path)==method['sample_packet_sha256']=='daf3715ce3cd0b465ad01a5a431b57ad1431980674e6315c092373cb68040b5d'
assert set(packet['ids'])==samples==set(method['ids'])
for pathkey in ['contact','equal_crop_color_closeup']:assert sha(Path(packet[pathkey]))==packet[pathkey+'_sha256']
sample_checks=[]
for r in packet['records']:
 assert r['same_camera_position_error_max']==0 and r['all_frame_index_file_time_duration_pairs_match'] and r['old_new_actual_engine_time_error_max']<.015
 assert r['native_visible_lights']==1 and 'LightData' in r['per_object_flags'] and 'OcclusionProbe' in r['per_object_flags']
 assert r['source_bundles_match_old_native_SHA'] and r['source_shader_material_texture_changes'] is False
 for key in ['new_mp4','new_cover','new_native_png']:
  p=Path(r[key]['path']);assert p.is_file() and sha(p)==r[key]['sha256']
 sample_checks.append(dict(id=r['id'],name=r['name'],same_camera_error=0,time_error=r['old_new_actual_engine_time_error_max'],native_visible_lights=1,per_object_flags=r['per_object_flags'],original_source_unchanged=True,source_packet_record=r,existing_leader_method_approval=str(method_path),full_frame_and_identical_crop_contacts_visually_reviewed=True,additional_media_approval_created=False))
original_records={r['id']:r for r in original['records']};shader_records={r['id']:r for r in all_shader['records']};supp_records={r['id']:r for r in supp['records']};taxi=copy.deepcopy(original_records['16122']);assert taxi['name']=='Taxi Lord' and 'LastWar/CharactorV1' in taxi['attached_character_shaders'] and not taxi['repair_candidate'] and '16122' not in risk|extra
ta=Path(taxi['attached_shader_audit']);assert sha(ta)==taxi['attached_shader_audit_sha256'];taxi_audit=rd(ta);body_materials=[r for r in taxi_audit['attached_materials'] if r.get('body_character_material')];assert len(body_materials)==2 and all(r['shader']=='LastWar/CharactorV1' for r in body_materials)
taxi_contact=D/'16122_TaxiLord_旧GIF三时点.png';assert taxi_contact.is_file() and sha(Path(taxi['old_cover']['path']))==taxi['old_cover']['sha256']
taxi.update(repair_candidate=True,prior_machine_screen_selected=False,candidate_authority='user-forwarded leader10:27 explicitly named Taxi Lord; explicit report supplements mean-brightness screen',candidate_state='user_named_same_frame_V28_comparison_pending',wrong_color_proven=False,new_render_completed=False,visual_review='Old original cover f0/f36/f71 inspected: car-to-gold-chest sequence, bright gold/green effects; no conclusion of correct or incorrect character palette from whole-image average. Original CharactorV1 body materials are car/chest SkinnedMesh renderers, not proof of a human actor.',body_materials=body_materials,old_GIF_contact=str(taxi_contact),old_GIF_contact_sha256=sha(taxi_contact),new_A_B_C=[0,0,0],ready_for_gallery=False,source_original_report_record=original_records['16122'])
pool=risk|extra|{'16122'};assert len(pool)==155;records=[]
for sid in sorted(pool,key=int):
 row=dict(id=sid,name=original_records[sid]['name'],original_approved_manifest=original_records[sid]['approved_manifest'],character_shaders=shader_records[sid]['attached_character_shaders'],risk_group='initial_mean_brightness98' if sid in risk else 'visual_supplement56' if sid in extra else 'explicit_user_named_TaxiLord',machine_initial_screen=original_records[sid]['machine_low_light_screen'],new_A_B_C=[0,0,0])
 if sid in preserved:row.update(state='approved_keep_original_no_replacement',source_resolution=preserved[sid],historical_new_candidate_not_selected=bulk.get(sid),producer='01a1f6a7')
 elif sid in bulk:row.update(state='new_media_approved' if sid in approved else 'native_encoded_self_reviewed_new_media_pending',frozen_delivery=bulk[sid],approval_proof=approval_records.get(sid),producer='01a1f6a7')
 elif sid in samples:row.update(state='three_samples_method_approved_not_automatic_media_replacement',sample_packet=str(packet_path),method_approval=str(method_path),producer='01a1f6a7')
 elif sid in no_replacement:row.update(state='existing_original_V28_no_rerender_needed',source_resolution=state['no_replacement_resolutions'],producer='01a1f6a7')
 else:row.update(state=taxi['candidate_state'],source=taxi,producer='unassigned_followup_pending_coordination')
 records.append(row)
at=datetime.now().astimezone().isoformat();result=dict(at=at,goal='Reconcile existing LW V28 repairs and explicitly named omitted Taxi Lord without duplicating completed captures or inheriting new media approval.',original_requested_screen_file=str(original_path),original_requested_screen_file_sha256=sources[str(original_path)],original_requested_screen_file_is_immutable_initial_98_snapshot=True,approved_IDs_audited=314,front_IDs=122,character_shader_IDs=280,initial_priority_candidates=98,visual_supplement_candidates=56,explicit_user_named_additional_ids=['16122'],comparison_scope_count=155,comparison_scope_is_risk_not155_proven_wrong_colors=True,bulk_native_encoded_self_reviewed=150,bulk_new_media_approved=len(approved),bulk_new_media_pending=sorted(set(bulk)-approved,key=int),method_approved_samples=sorted(samples,key=int),existing_correct_V28_no_replacement=sorted(no_replacement,key=int),remaining_native_comparison=['16122'],other_character_scope_cover_only_no_obvious_issue=125,other_scope_not_full_cycle_correctness_proof=True,received_actual_publication_receipts=state['formal_replacement_count'],publication_scope=state['formal_replacement_scope'],new_A_B_C=[0,0,0],new_AWM_jobs=0,new_encoding_runs=0,website_modified=False,producer_live_status=str(state_path),producer_status_snapshot_at=state['at'],records=records,sample_checks=sample_checks,source_snapshots=sources,approval_proofs=approval_proofs,next_action='Use existing exact approved media mappings for night replacement; leave unapproved versions pending. Taxi16122 requires original-camera/full-interval V28 comparison; source native batching remains10..20, so do not launch one-skin job or pad with completed assets.')
result.update(bulk_new_media_pending=sorted(set(bulk)-approved-set(preserved),key=int),original_preserved_ids=sorted(preserved,key=int),producer_final_closeout=str(close_path),producer_final_closeout_sha256=sources[str(close_path)],night_149_approved_replacements_and2_originals=str(night_path),night_mapping_sha256=sha(night_path),historical_new_candidate_not_selected_ids=['16027'],producer_original154_scope_closed=True,Taxi16122_outside_producer_closed_scope=True)
wr(D/'补达1027_修复范围与现状.json',result);wr(O/'核对回执.json',result)
pointer=dict(at=at,current_reconciliation=str(O/'核对回执.json'),current_reconciliation_sha256=sha(O/'核对回执.json'),original_initial_screen=str(original_path),original_initial_screen_sha256=sources[str(original_path)],producer_current_status=str(state_path),candidate_scope155_risk_only=True,explicit_user_named_TaxiLord_followup='16122',note='Original requested JSON is the preserved initial98 scan; use this pointer and producer live status for later154+Taxi reconciliation. No new rendering or approval created.')
wr(A/'LW角色发黑_修复清单_20261120_当前指针.json',pointer)
readme=f'''# LW角色发黑：10:27补达核对

314个原已批ID已扫，280有实际挂载角色Shader；原98低亮风险＋筛外56视觉补列已由01a1f6a7收口：149款新媒体已批＋3方法样本＋16023/16027两原样保留，共154，待生产/待审0。150历史批修候选中16027新候选不采用，保原霓虹而非报错粉；16023原已正确V28、保空槽标签。实际新媒体上线替换仅按已收到回执计{state['formal_replacement_count']}，不推断外部网页已替换。夜班取D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW收口_2107/夜班_149已批替换与2原样保留.json。全部方法批准/新媒体批准/实际上线分开，不重复录制150。

16166 Abbaddon、16216 All Day Every Day（火焰熊描述不另确认为官方名称）、16054 Pug的原机位/同帧总表及同裁框近看本轮已复看：灰狼毛发、熊裸露皮毛、Pug棕色身体细节恢复，原火焰/场景位置一致，未见明显过曝；原黑色铠甲保留。不补色、不改Shader或材质。原机位误差0、时刻误差<0.015s、visibleLights1、LightData/OcclusionProbe齐。14:04已有明确方法批准绑定daf3715c…样本包，本窗不造新批准，也不拿此自动批准150新媒体。

**补漏16122 Taxi Lord**：在用户10:27点名，但不在现有154对照池；原全画面均亮97.29/平均饱和0.3675未触筛，且筛外56未选它。实际两块主体为汽车/宝箱SkinnedMesh，用原CharactorV1；不是看到Shader名字就假定是人。旧GIF0/36/71帧已看，金色/绿色场景不能证明主体受光正确；仅列用户点名待同帧V28对照，未宣称已证错误，更未宣称已修。故完整需核风险155，而非154已覆盖全部点名，也非155均已证错色。16122未取新帧，按10–20/批待合批，不凑重复成品。

原指定修复清单JSON是12:01初筛98快照，保SHA不改；旁边新增当前指针，所有当前清单/生产者状态/已批映射/样本及Taxi原源证据见核对回执.json。此目录新增ABC0/新AWM0/新编码0/网页0；SS原生未在途，没有中断SS作业。
'''
(O/'README.md').write_text(readme,encoding='utf-8');print(json.dumps(dict(reconciliation=str(O/'核对回执.json'),sha256=sha(O/'核对回执.json'),comparison_scope=155,historical_bulk_candidates=150,bulk_approved=len(approved),bulk_pending=len(set(bulk)-approved-set(preserved)),original_preserved=list(preserved),new_named_followup=['16122'],new_A_B_C=[0,0,0]),ensure_ascii=False))
