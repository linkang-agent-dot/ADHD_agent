"""Finalize exactly ten approved SS entries; seven similar airships remain untouched."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
 v=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert v.returncode==0,v.stdout+v.stderr;return v.stdout
dest=A/'SS原排序飞艇10_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');packet=read(E/'attachment.json')
assert r['result']=='PASS' and r['new_A_B_C_D']==[10,0,0,0] and r['gui']['complete']['passed'] and len(r['keys'])==10
assert r['resource_gif_appearance_totals_4']==dict(city=493,march_skin=14,march_fx=0,city_fx=12) and sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
excluded={'State_of_Survival-skin-'+v for v in cfg['excluded_ids']};assert set(r['unapproved_excluded_keys'])==excluded and r['unapproved_excluded_keys_unchanged'] and not excluded&set(r['keys'])
before=read(E/'overlay_before.json');after=read('D:/gamelab_cache/skin_catalog_8games_20261117/native_appearance_overlays.json');assert all(before.get(v)==after.get(v) for v in excluded)
for v in read(E/'inputs/approved_manifest_union.json')['source_manifests']:assert sha(v['original_path'])==sha(v['path'])==v['sha256']
for action in packet['actions']:
 proof=after[action['key']]['original_world_proof']['original_visibility_native'];original=proof['original_sorting_and_enum_evidence'];assert proof['original_ready'] is False and proof['world_daynight_equivalence_asserted'] is False and original['source_fields_modified'] is False and original['world_type_correction_calls']==0
assert read(E/'sequential-regression.json')['result']=='PASS' and read(E/'ss-admission-integrity.json')['result']=='PASS'
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0 and policy['last_full_web_regression_page_sha256']==r['page_sha256']
matrix=read(A/'核心四类_进度矩阵_20261120.json')['matrix'];ss=next(v for v in matrix if v['game']=='State of Survival' and v['category']=='city');assert ss['verified_appearances']==ss['resource_gif_appearances']==171 and ss['source_configurations']==314
assert read(E/'binary-backing-audit.json')['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0
assert read(E/'disk-threshold-resumed.json')['deleted_files']==0 and not read(E/'disk-threshold-resumed.json')['duplicate_cleanup_plan_executed']
assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed'];(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists();method.write_text('''# SS原排序与飞艇10：接管要点

11-20 16:57只批准29200035/29200063/29200066/29200131/29200142/29200168/29200158/29200145/29200199/29200149。精确10款已接库，新A10；SS主城已验GIF161→171/314，余143配置待补。全库资源GIF A493/B14/C0/D12，另主城静图63。原manifest及input/host/profile的ready/qualified历史旗标不改，批准仅指冻结当前媒体，不提升世界运行时等价。

29200150/151/153/154/155/156/148不接，不建立新卡、不擅自挂别名；实际完整ID取batch.json.excluded_ids。原overlay和has_dynamic缓存只改本批准10key，七排除key与其他条目保持。149是本批唯一获准的彩虹飞艇；158是另已批庆典飞艇，来源原root不同，按本批指令保留。以后LZ若证明七款同源，另按明确结论挂“同图别名”，本批不靠画面相似推断。

## 新原宿主绑定

9款V13、29200199单款V14，逐输入ni.ids交集只限制本批批准范围，不要求不同宿主claimed_ids都包含整个混合10，也不从宿主候选列表继承其他ID资格。冻结APK、host/semantic及staged runtime-source互相核SHA，原AnimationEvents审计空；不拿当前可变UnityProject补证。

V13的NightElement逐字节来自冻结peerR3，SHA92ddbb528942fd9baf5cf52da13a76c961d2d7841e36ac0ad21d5a62943dc33d；V14保V13字节。peer旧批准不继承，当前媒体资格仅由16:57精确派单提供。以实际原root bundle SHA绑定原组件profile，历史unsupported PPtr的每个PathID都映射回原NightElement或NexgenDragon.RendererSortingLayerModifier及原程序集。原Night的0/MaxValue枚举与原字段、预制件激活态保留，native histogram与源一致，CorrectTypeCalls=0，不调用世界Show/Hide、不强纠正类型。

原排序器使用原非空BuildingLightCustom层字段，冻结三份Sorter源和实际native绑定一致；inactive Start=0保真，不冒称已执行。历史unsupported列表、profile.qualified=false、ni.ready=false都保留；原脚本未删除，原root与全部原引用闭包保持。Night/Sorter数量分开对齐，不能把包含两类的unsupported总数全当Night数量。

显示仍是原Sprite平面45/45正交中性预览；完整世界昼夜/低精/热替换与原客户端机位/环境等价未证，随机粒子不声称严格回相。前4款原“夜间灯效未还原”警告保留在详情，其他源说明也保留，不扩大成全批日间标签。主卡GIF≤6秒/3MiB，全区间GIF/原帧MP4进详情，非原客户端实拍。

## 本轮验收与磁盘恢复

source-plan/approved_scope/keys/原manifest union → attachment预检136项/apply一次 → build/local性能PASS → full-local-all → 发布/线上全站回归 → GUI finish/complete/正式回执。原native本地验收中D跌至4.98GiB，按PID/创建时刻/命令只暂停本窗进程，未删文件未写E。4份0.629GiB重复纯LW未引用JSON只列保留删除清单，未获批、未执行。空间恢复后续跑，旧浏览器因墙钟超时而失败，日志保paused-attempt；源及已过build/local不重做，仅fresh full-local-all重跑通过，再上线验收。不能拿暂停上下文当新鲜通过，也不能把恢复空间算本窗清盘。

所有新网页媒体/分片元数据/TEMP实际D，E保护19528文件新增/改动/删除0，本窗设备/渲染/删除/移动0。30新媒体140242251字节，2738旧媒体URL保留。接触表是原GIF首帧+中帧，审查接触表/20261120/SS原排序飞艇10/首中帧.png实际位于D。全站基线随本批清零，下次第3批或新2小时截止先到回归，无后台调度。

复用attach_ss_city_explicit_batch/verify_lw_half_explicit_subset的新visibility_v13/v14分支，按source_native_variant_by_id及original_component_profiles明确配置；非这两类原脚本或枚举仍拒绝。准备和恢复见start_ss_sort_airship10.py、disk-threshold-suspension/resumed.json；不要重复apply或发布，已上传后只按同页SHA续验。
''',encoding='utf-8')
doc=A/'SS原排序飞艇10_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- ss-sorter-airship10-method -->';assert marker not in text;text+='\n'+marker+'\n[原Sorter/枚举、七项排除与低盘恢复链路](网页验收_SS原排序飞艇10_20261120/方法与接管.md) · [仅列未执行的重复JSON计划](网页验收_SS原排序飞艇10_20261120/未引用重复JSON_保留删除清单.md)。\n';doc.write_text(text,encoding='utf-8')
with Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md').open('a',encoding='utf-8') as f:f.write('\n- SS原排序飞艇10：V13/V14原Night/Sorter PathID+原root SHA绑定、七飞艇排除；D阈值暂停及fresh重验，不删重复JSON。见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_SS原排序飞艇10_20261120/方法与接管.md)。\n')
free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'16:57 SS原排序飞艇精确10已接库上线，新增A10/B0/C0/D0，SS161→171/314、余143配置待补；全库GIF A493/B14/C0/D12+静图63。七暂不接ID全保持，不建卡/不挂别名，149仅按本次原版本接入。V13/V14原root SHA+组件PathID、Night0/MaxValue枚举、原Sorter非空层及inactive Start、冻结APK/源码/AnimationEvents绑定，原profile/input/host旗标不改，不声称世界昼夜/机位等价。local/online逐key复制/来源/媒体/播放/390px/登录/性能/默认已验、第三批fresh全站native --check-copy/ABC/旧增量及GUI{r["gui_views"]}finish-complete/fresh finish全PASS。低盘暂停旧超时日志留paused-attempt；恢复空间非本窗清理，4份0.629GiB重复JSON计划未执行，删除/移动0。30新媒体140242251B均D、2738旧URL保留，E保护19528文件0写入；设备/渲染0。回执{dest}；接触表审查接触表/20261120/SS原排序飞艇10/首中帧.png。待接0，全站基线清零，下次第3批或{policy["next_full_web_regression_due_at"]}先到；C/D/E余GiB={free}。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg));print(json.dumps({'result':'FINAL_PASS','SS':171,'new_A_B_C_D':[10,0,0,0],'excluded_airships':7,'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))
