"""Current operations entry; preserve frozen media/manifests and prior v5 handoff."""
import json,hashlib
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=read(D/'范围与进度.json');assert scope['qualified_count']==40
byid={r['id']:r for r in scope['records']};assert sum(not r.get('delegated_to') for r in byid.values())==91
at=datetime.now().astimezone().isoformat()
for sid,job in [('29200086','20261120-062248-b1a765'),('29200025','20261120-062256-923ce2')]:
 manifest=E/'导出作业'/job/'out/manifest.json';r=next(r for r in read(manifest)['records'] if r['id']==sid)
 assert r['cover']['bytes']<=3*2**20 and r['cover']['duration_ms']<=6000
 byid[sid].update(state='visually_accepted_candidate_pending_batch',candidate_manifest=str(manifest),candidate_encode_job=job,candidate_visual_note='Actual decoded GIF four timepoints reviewed: full readable subject and clean background. Not counted until next batch of10 is frozen.')
scope.update(at=at,next_work='40 self reviewed/ready0,51 undelivered.87/86/25 are actual-GIF-reviewed candidates, no recount. FXQuality7 native064039-237630 is queued/running; R52 borrowed14:40:37 due15:05:37. Collect into new own D output junction, verify uninstall and return. Read fresh status for actual state. R10 original neutral manager-not-initialized branch is not game quality/map equivalence.')
(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
old=D/'接管_v5_1400.md';p=D/'接管_续做.md'
if not old.exists():old.write_bytes(p.read_bytes())
text=f'''# SS后半当前入口 v6

更新 {at}。**有效91，自验40／ready0／leader待批40，未交51**。原111已让渡20，本窗不做原37在途与让渡ID。对方13:47首20获批与本窗91无交集；对方最新恢复其另20，不改变本窗范围。精确归属看分工/范围账，不合并对方计数。

## 当下先看

本窗R52N91BQZ0X **14:40:37借，15:05:37到期**，请求SS保留FXQuality7原资源R10。作业 **20261120-064039-237630**，指纹a88236acca747eacff3cb62547f5527e684058b1bc3a7c2351d57c9d5abce179。登记时queued，必须fresh status，排队超过15分钟取消自己的并归还；完成后取原帧/原卸载回执、verify、归还登记。0镜像、0本地Unity构建。来源E/原生输入/ss_back_fxquality7_r10，APK **fcc748b0b7958c776a01406bfc30f07fda51c32bfab5f779f07d8da8f9cfee24**。原速区间920/921/1317/1373/1456/1544/1549=60/60/30/60/30/60/60s。不修改原clip/PS，不宣称随机发射器全部严格回相。

本窗新大原帧放D：E/原生作业/064039完整作业ID目录是指向 **D:/gamelab_cache/SSBack_01a1f32a_outputs_20261120/原生作业/20261120-064039-237630** 的目录联接，metadata/media继续按E逻辑路径读取。新编码同样先用ss_back_output_storage工具为精确自己的新job预留D目录，禁止替换既有目录。14:36共享E曾降0.27GiB，已报leader；后来fresh E约2.26GiB、D约9.97GiB（共享余量会变），不能把恢复归功于本窗。只移动本窗未消费的FX新逻辑缓存14文件4,771,626B到D，不删其他窗口文件。源目录空壳保留。

## 已交与候选

最近[第四批10](报审_当前91第四批10款_1356/manifest.json) SHA b9c9d7e41e7cbc6fdcdaba692d972a84402d17c031b28defa96328d4245d3c6c。前三批及全部冻结媒体/manifest保留，批准另出，不重写报审件、不自动ready。网页只夜班01a1ef08写。历史完整证据入口：[v5方法链](接管_v5_1400.md)，其“0作业/86未试”等当时快照已被本节覆盖。

**下一批已有3候选，不计新增**：87梦幻圣诞城（054611-351680）；86雪花圣诞城（062248-b1a765）；25末日平安夜（062256-923ce2）。实际GIF已看，主体完整、背景干净。86封面2,019,696B、25为2,686,691B，均6s。接触图E/自验接触表/R9_86与25实际GIF_1426.png。86原生060417-acaa9b 72帧已取回，卸载Success/viewer_present_after=false，**14:13:11归还**；原Animation启用/Default/自动播，原片段ani_stronghold_kingdom_2020christmas 0–1s非loop，原录6s保留完整区间；原Default源证据E/原时钟诊断/29200086。不是手动Play或改组件。

25直接复用原054149-a4e111已录20s/240帧，不重录、不强切状态。新精确Santa source controller+probe/frames/request SHA证明绑定E/原时钟诊断/29200025/20261120-054149-a4e111/原ExitTime1_12fps跨帧时钟证明.json，原A→B→A→B三过渡，单状态与跨状态overshoot误差约2.526e-7s；.9765625是12fps正常采样。新own_unknown25_post只编码25，原4根entry/已冻44/45不变。已取消的require os=windows排队尝试以及旧output out回收0文件的passed尝试留作历史，不能充当最终有产物作业；最终两个job均passed/verify/已取回。**后续AWM必须 --output out/**，指定worker时不带wait；wait是配require等环境，os不是caps。

## FXQuality原方法与范围

入口脚本ss_back_fxquality_read/manager_read/fields；E/原脚本证据/FXQuality_原ARM64.txt、FXQualityManager_原ARM64.txt、FXQuality7原字段.json。原FXQuality是Low0/Mid1/High2。原Awake写三层Name；OnEnable在autoPlay且isPlaying时Init再Play(2)，随后SureHide(true)并Register。原Play(2)按High→Medium→Low累计播放，GFXLevel按原res/pss激活；对playOnAwake=false者调用原Play。StopDirect仅本层原_isPlay或force时停止/清理，不强清未播放层。原Default管理器构造isRunning=false，Singleton getter不Initialize，Register在false分支返回0。资源宿主不伪造SettingModule画质值；Play()参数空版本或初始化管理器路径一旦触发，明确失败。

R9冻结在E/冻结宿主_R9_before_fxquality_R10；私有项目UnityProjectNightR6现在实际为R10。src ss_back_fxquality_original_01a1f32a.cs，写到Assets/FXQualityPlayer.cs，正确Assembly-CSharp::NexgenDragon.FXQualityPlayer，基类仍Kingsgroup.NexgenDragonFramework.Runtime。原prefab启用/active/LOD数组不变。runtime probe增加FX状态、Awake/OnEnable/原自动Play计数、manualPlay与managerInitialized；每帧后两项必须0/false，UnsupportedBranch必须null。**展示标原FXQuality资源宿主默认分支，非游戏地图画质/环境等价**。这不重建完整世界管理器，也不调用手动Play。

R10新鲜构建14:35:14 exit0/0errors、NDK偏好已还原；最初prepare遗漏source_files继承旧表，已从未变C#补齐并重新构建后才冻输入。输入semantic-source的旧variant字符串仍写R9，但runtime_revision明确R10、9个source SHA/实APK/compiled时间已核；不要篡改已投递输入来修旧标签，正式卡片用revision与APK说明真实R10。

FX7官方依赖13个physical约4.52MiB取源job062544-5e4b24 passed/verify/已取回。实际PPtr闭包140 whole bundles194.24MiB，不加载catalog候选2721全部。源图E/FXQuality7/十根原对象引用闭包.json；原逻辑索引仅14个本窗新文件路径迁D并逐字节SHA核对；其余既有源路径不动。stage跨卷对这14文件copy，其余同卷硬链；全部原bundle SHA不变。所有新候选仍需实际原生通过、实际GIF与10款冻结才能计数。

## 不放行的余项

SS1292/1053原网格空材质槽仍仅候选，未继承LW例外；两款主体也偏小，未计数。1564/1387 R5昼夜0/1负结果保持，不能称修好。未知5（832/690 Night.Sprite/UV/加载链，1110/1111/1112官方精确world键缺失）保持未确定，不猜近邻。其余U2D/GameEvent/URP附加灯/未知脚本/原材质根按范围总账逐项推进，方法详见v5及本案已有审查标准。
'''
p.write_text(text,encoding='utf-8')
(D/'操作快照_v6_1442.json').write_text(json.dumps(dict(at=at,self_reviewed=40,ready=0,undelivered=51,candidates=['29200087','29200086','29200025'],active_native_job='20261120-064039-237630',device='R52N91BQZ0X',due='2026-11-20T15:05:37+08:00'),ensure_ascii=False,indent=2),encoding='utf-8')
print(p)
