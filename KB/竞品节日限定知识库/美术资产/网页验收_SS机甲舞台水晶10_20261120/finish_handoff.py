"""Finish ten precisely approved SS V15 previews without changing original source flags."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
dest=A/'SS机甲舞台水晶10_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');packet=read(E/'attachment.json')
assert r['result']=='PASS' and r['new_A_B_C_D']==[10,0,0,0] and len(r['keys'])==10 and r['gui']['finish']['passed'] and r['gui']['complete']['passed'] and not r['quality_warning_ids']
assert r['resource_gif_appearance_totals_4']==dict(city=503,march_skin=14,march_fx=0,city_fx=12) and sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
for v in read(E/'inputs/approved_manifest_union.json')['source_manifests']:assert sha(v['original_path'])==sha(v['path'])==v['sha256']
before=read(E/'overlay_before.json');after=read('D:/gamelab_cache/skin_catalog_8games_20261117/native_appearance_overlays.json');assert {k for k in set(before)|set(after) if before.get(k)!=after.get(k)}==set(r['keys'])
for action in packet['actions']:
 v=after[action['key']]['original_world_proof']['original_visibility_native'];s=v['original_sorting_and_enum_evidence'];assert v['semantic_variant']=='visibility_v15' and not v['original_ready'] and not v['world_daynight_equivalence_asserted'] and not s['source_fields_modified'] and s['world_type_correction_calls']==0
 assert read(s['source_profile']['path'])['qualified']==s['source_profile_qualified_flag'] and sha(s['original_root']['path'])==s['original_root']['sha256']
version=read(E/'V15-version-binding.json');assert version['result']=='PASS' and version['only_player_change_is_allowlist'] and version['only_build_changes_are_version_and_output_paths'] and version['all_other_runtime_source_bytes_preserved']
assert read(E/'ss-admission-integrity.json')['result']=='PASS' and read(E/'shared-regression/online-verification.json')['result']=='PASS'
matrix=read(A/'核心四类_进度矩阵_20261120.json')['matrix'];ss=next(v for v in matrix if v['game']=='State of Survival' and v['category']=='city');assert ss['resource_gif_appearances']==ss['verified_appearances']==181 and ss['source_configurations']==314
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==1 and not cfg['full_regression'] and policy['sprint']['AWM_jobs_per_window_max']==1 and not policy['sprint']['AWM_encode_allowed']
audit=read(E/'binary-backing-audit.json');assert audit['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0 and read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
method=E/'方法与接管.md';assert not method.exists();method.write_text('''# SS机甲舞台与水晶10：接管要点

17:18仅批准29200215/29200262/29200263/29200264/29200279/29200196/29200197/29200208/29200204/29200214当前冻结媒体。新增A10，SS主城资源GIF171→181/314，剩余133配置未接出已验成品。全库资源GIF A503/B14/C0/D12、主城静图63。无本批指定新警告，不套其他批次统一日间标签；原manifest/input/host/profile的qualified/ready/leader历史旗标不改，不由旧已批ID或宿主allowlist继承其他版本批准。

源manifest SHA3a4882770cfe769c9a50173a38fd0299b450412b4d84b7f09d2e94165531baa5逐字节冻结，union只派生本10且逐行保存原source_manifest_origin。两个输入S601/S602均V15，冻结APK/host/semantic/runtime源码互相核SHA。对冻结V14实际源码做归一化字节对照：Player仅追加本10ID到allowlist；Build仅升版本号及输出路径；其他源码字节不变。NightElement保92ddbb…及3份原Sorter源码。旧allowlist中的其他ID不因此获批。

逐款原root bundle SHA绑定组件profile及PathID；历史unsupported列表保持，Night/Sorter分别计数，原Night 0/MaxValue枚举、原预制件激活态和原排序层BuildingLightCustom保持，CorrectTypeCalls=0。inactive Start不冒称执行，世界Show/Hide、完整昼夜/低配/热替换与原客户端机位等价未证。构建前AnimationEvents均空；263/214没有原动画clips且animators=0，所以不强造空审计行；粒子动态仍按原源。262原瞬时闪光保留批准原帧，不换成新录制。

原Sprite平面45/45正交中性预览，2626原帧记录；封面为已批原速高光6秒、每款≤3MiB，完整原生GIF/MP4进详情。来源、原RGBA字节、原时序及录制范围保持，不声称随机粒子严格LCM回相，非原客户端实拍。

恢复链：source-plan→prepare_ss_manifest_union冻结media-before/精确source→attachment-plan116项→apply一次（SS动态cache before必留）→build/local→run_ss_gallery_acceptance增量online复制/来源凭据下载/真实媒体SHA/新MP4/390px/登录正反/严格性能/默认已验/共享旧增量→通用close/GUI finish+complete。仅批准10key的overlay和has_dynamic缓存变动，其他key保持；ss-admission-integrity.json实核差集。LW回收尾2刚完成全站回归，本批是其后第1批，下次第3批或新两小时截止先到再回归，没有后台调度，不将本批增量称全站。

新媒体/元数据/TEMP实际D，E保护目录只读，本窗设备/渲染/删除/移动/AWM提交0。继续保持唯一网页写者及17:10限流规则；候选不接、批次数与新增款分账。新批用新目录，勿重跑本批apply或重复上传。
''',encoding='utf-8')
doc=A/'SS机甲舞台水晶10_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- ss-mecha-crystal10-method -->';assert marker not in text;doc.write_text(text+'\n'+marker+'\n[冻结V15与原V14对照、组件绑定和增量接管](网页验收_SS机甲舞台水晶10_20261120/方法与接管.md) · [V15版本字节对照](网页验收_SS机甲舞台水晶10_20261120/V15-version-binding.json)。\n',encoding='utf-8')
with Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md').open('a',encoding='utf-8') as f:f.write('\n- SS机甲舞台水晶10：V15仅allowlist/构建版本路径变化，原Night/Sorter/枚举与profile绑定；SS181/314。见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_SS机甲舞台水晶10_20261120/方法与接管.md)。\n')
free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'17:18 SS机甲舞台水晶精确10已接库上线，新增A10/B0/C0/D0，SS171→181/314、余133配置；全库GIF A503/B14/C0/D12+静图63。source3a488…逐字节冻结，V15与冻结V14实比仅追加10ID allowlist/构建版本及输出路径，其他源码不变；原Night0/Max枚举、原Sorter、原root SHA+组件PathID绑定，原input/host/profile/manifest旗标保持，不扩大世界昼夜/机位等价。local/online逐key复制/来源/实际媒体/播放/390px/登录/严格性能/默认已验/共享回归及GUI{r["gui_views"]}finish-complete PASS；overlay与has_dynamic缓存只改批准10。回执{dest}；接触表审查接触表/20261120/SS机甲舞台水晶10/首中帧.png。新{audit["new_binary_count"]}媒体/{audit["new_binary_bytes"]}B均D、{audit["legacy_binary_count"]}旧URL保留，E保护目录0写入，设备/渲染/删除/移动/AWM本小时提交0。已批待接0，本批为最新全站基线后第1批；下次第3批或{policy["next_full_web_regression_due_at"]}先到；C/D/E余GiB={free}。'
v=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg],capture_output=True,encoding='utf-8',errors='replace');assert v.returncode==0,v.stdout+v.stderr;print(v.stdout);print(json.dumps({'result':'FINAL_PASS','new_A_B_C_D':[10,0,0,0],'SS':181,'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))
