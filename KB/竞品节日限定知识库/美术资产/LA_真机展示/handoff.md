# LA 真机展示取证接管

目标：取得游戏内外观预览/世界摆放的实际表现，覆盖模型、动画、内置粒子和镜头；原模型缩略图不能算完成。

当前：原LA1.0.108四分包已安装、处于序章，原游戏四款预览仍0/4。独立原资源播放器四款完整Timeline已齐：黑鸦128、小屋160、幻想120、惊魂208帧；小屋/幻想由v5有效绘制槽校验重验成功。全部本次viewer已回收后卸载、设备已释放。最新机器事实见 [viewer_v5_result.json](viewer_v5_result.json)、[viewer_v3_result.json](viewer_v3_result.json)、[viewer_v2_result.json](viewer_v2_result.json)；下列为过程证据，不把完整Timeline等同最终游戏实景验收。

- 设备：OnePlus CPH2551 / Android 13，serial 5a6cd7d3。
- 任务：20261117-125509-fbdd02，passed / exit 0；awm verify matches=true；任务结束已自动释放设备。
- 操作：仅第三方包清单、活动前台、截图和UI树。没有启动、覆盖或清除任何应用。
- 当时前台：X2；该状态被保留，未控制其游戏。
- 产物：D:\gamelab_cache\la_device_presentation_20261117\inventory_result\out\。
- 脚本：scripts/la_device_inventory.sh；固定源快照在D盘 inventory_source。
- gamelab根原APK实际为com.phs.global 1.0.104/104；本次同版安装已改用package/v1.0.108/apk四分包，不能从目录名称默认推断版本。
- gamelab screenshots目录：13,507份带时间及界面标签的文件；名称未命中皮肤/外观/装扮/城堡。未取得四款皮肤证据，不能以此冒认。

约束：本条线不跑任何 Unity Editor。AWM真机一人一台，不使用takeover，不碰busy设备；不购买、不使用他人账号、不改其它应用数据。

下一步：复核同设备租约后继续本次新装的初始进度到外观入口；或另行获得明确授权的已解锁取证账号。安装脚本检测已有LA包会退出，不能重新安装覆盖已有进度。取得动画时保留原始连续画面，并从真实画面生成GIF，标明版本及场景；缺入口或进度时继续单列，不假装完成。

## 21:04 正确版本分包已齐

- 根目录 apk/base.apk 的实际二进制manifest是1.0.104/104，不用于同版预览。
- 已定位并下载 package/v1.0.108/apk 的4个原样分包，共542,309,063字节；逐件大小/MD5与源manifest一致，额外记SHA256。
- 1.0.108 base二进制manifest确认package=com.phs.global、versionCode=108、versionName=1.0.108；证据：D盘 apk_identity_108.json 和 apk108/download_manifest.json。
- 新任务20261117-130354-23565b：OnePlus独占安装/启动；输入指纹25a35c8e4fda0c3c3a4b1ae1d2fbd5b88b5669043dc8fc2c9778130a7951e590。
- 安装前活检若已有com.phs.global即退出，不覆盖包/账号。仅当未安装时安装4split并启动原launcher，保留启动8/20/40秒截图及本游戏日志；随后会话保持600秒供预览检查。
- 使用--device-keep-apps保留本次新装LA以免后续预览进度丢失；结束时必须回报设备释放与新装应用留存情况，不擅自清理它。
- 当前仍未取得四款皮肤展示，不把可安装或启动成功当成外观验收。

## 本轮已验证结果与未决

- 安装/启动任务20261117-130354-23565b已passed/exit0，awm verify matches=true；Android dumpsys也确认versionCode=108 / versionName=1.0.108。设备已释放并核ready/无job，新装LA及其序章进度保留。
- 首启页实际显示Version 1.0.789、App Version 1.0.108.108，并完成约120MB热更。没有把显示Version与APK版本混成一个字段。
- 取消了手机原有Google Play账号登录，未选择该账号、未付费；只对新装应用做了有限且逐屏确认的剧情继续/引导点击。当前刚进入医院剧情，没有到外观界面；并不据此判断四款是否在该服开放或可预览。
- 已读同版源码：20103=BuildingLevelToTargetLevel，ConditionMeet.Condition_20103取建筑param1等级≥param2。CastleSkin183/Aura184要求1001号建筑≥3；总Appearance在Lua同名键覆盖后有效为210，要求≥4；另必须通过UnlockSystemManager.HasPlayedUnlockSystem状态。
- 四目标（1005诡奇小屋、1002黑鸦堡垒、1013幻想之城、1017惊魂号）实际预览仍0/4，未开录像、未生成目标GIF、未改共享网页或总索引。
- 复用工具：la_device_manifest.py按二进制manifest核身份；la_device_fetch_apks.py只下载entries观察URL并核源MD5/大小；la_device_stage_install.py硬链接准确4分包；la_device_install_session.sh不覆盖已有LA；la_device_write_result.py导出机器边界和证据SHA。
- AWM同workspace旧out文件仍会被回收。install_result/out里的initial.png/packages.txt/activity.txt等是前一盘点任务残留，不冒当安装本轮新证据。后续新任务按任务ID单独输出目录。原始日志与Google Play账号弹窗截图仅内部取证，不嵌入外显网页；网页只考虑明确取得的目标展示白名单。

## 独立播放器前置核查

- 按主对话新派任务做只读ABI短任务20261117-132205-a056ff：passed/exit0、verify matches=true，设备结束清理nothing to undo。未启动应用、未安装新包、未继续LA剧情。
- abilist=arm64-v8a,armeabi-v7a,armeabi；abilist32=armeabi-v7a,armeabi；zygote=zygote64_32。OnePlus支持尝试Mono ARMv7；不冒称Unity出包或原材质播放已过。
- 后续预计运行独立com.tap4fun.competitorpreview原资源播放器，不改LA/X3账号；当前APK未提供，尚未安装。后续主对话派来APK后，再核租约并以同一OnePlus独占任务安装新包、回收帧和JSON。AWM依旧不跑Editor。

## 独立播放器运行脚本已准备（尚未运行）

- 新入口：播放器运行协议与回收.md。已与march_motion_restore确认persistentDataPath根probe/completion/runs协议；只认本次新probe.run_id匹配的最终布尔done/ok，不吃旧completion。
- 当前生产者v1仅单帧闭环，不宣称完整周期GIF。capture需APK中完整config衍生的已审request，不接受partial overrides；默认仅probe。
- scripts/la_device_viewer_session.sh、la_device_viewer_runner.py、la_device_stage_viewer.py已准备；D盘viewer_prepared_source仅脚本，preparation.json标ready=false/no APK/no submitted job。
- 脚本固定独立viewer包与OnePlus serial；拒绝原LA包、缺ABI、已有viewer覆盖；缺AWM serial时连finally都零adb。输出按AWM_JOB_ID隔离，回收当前run帧/JSON及本进程日志。
- 为先取完产物，提交模板带device-keep-apps，只有本次新viewer运行/回收均无错才卸载它；失败保留其数据以便恢复，原LA/X2/X3不动。此变化已告知主对话。
- 已通过Python语法与离线协议检查10项；没有提供、安装或运行viewer APK，没有新设备任务。实际Shader/Timeline/PNG与清理仍未验证，等待主对话APK后再派真机执行。

## v1独立播放器已真机probe通过，单帧任务进行中

- 实际APK：D:\CompetitorRender\LA_20261117\outputs\CompetitorOriginalPreview.apk，70,031,190字节；实际manifest com.tap4fun.competitorpreview/0.1.0(code1)，native ABI armeabi-v7a；APK SHA256 b6680700745c04afd5676bd015d08057586b9b39b09e79aef5a66850aa47c01e。
- 完整内嵌config核出22bundles、黑鸦world原rootPathId6153144891789472470、2048/fps30/dist100、captureRequested=false。
- Probe任务20261117-141927-459fdb已passed/exit0、verify matches=true；原JSON为OpenGLES3/Adreno740/Gamma，22 bundles，TimelineAsset 08shuishanghuati /10.666666666666秒/Loop，5粒子/1Animator/1Director，errors空。唯一warning说明原地形/世界UI/后处理未加载，仍非最终游戏展示验收。
- 结果根D:\gamelab_cache\la_device_presentation_20261117\viewer_results\20261117-141927-459fdb\out\20261117-141927-459fdb\；脚本记录other_package_paths_unchanged=true、new_viewer_uninstalled=true。
- 同APK、仅把完整config的captureRequested改true，已在fresh ready设备上提交任务20261117-142302-5a9236；输入指纹9c87052a82bfbdfa301631c264a4584d11fa34606e531709072cfa0bec52c94e。仍只导一张源镜头图，未称完整周期/GIF。

## v1 真机闭环已完成（单帧诊断，非最终展示）

- Probe `20261117-141927-459fdb`、capture `20261117-142302-5a9236` 均 passed / exit 0，`awm verify matches=true`。
- 实际 APK SHA256 `b6680700745c04afd5676bd015d08057586b9b39b09e79aef5a66850aa47c01e`，独立包 0.1.0/code1、ARMv7；OpenGLES3 / Adreno740 / Gamma，22 bundles，5 粒子、1 Animator、1 Director，原 Timeline 10.666666666666 秒/Loop，errors 为空。
- Capture 仅把 APK 内完整配置的 captureRequested 改 true，保持原 dist100/fov10/angle44.375；实际生成一张 2048×2048 PNG，146,695 字节，SHA256 `8021a4fd348f45496a6c8da6838b3e0b794f11ce7ed64f35aac2d4d8522607b3`。
- 图路径：`D:\gamelab_cache\la_device_presentation_20261117\viewer_results\20261117-142302-5a9236\out\20261117-142302-5a9236\runs\20261118-022504-964\frames\black_crow_world_default\frame_000000.png`。目视黑鸦堡垒正置、有源阴影、无粉材质；原 dist100 主体较小、蓝底。
- `mode=single_original_camera_frame`、`frames_written=1`、`game_presentation_accepted=false`。原地形、世界 UI、后处理未加载，t=0 不证明完整粒子/动画周期，不能把 capture_complete 当成完整 GIF 完成。
- 两次任务均回收后只卸本次新 viewer，原 LA 与其它包路径清单一致；新鲜设备清单确认 OnePlus ready/无 job，证据 D 盘 `viewer_v1_release_device.json`。原 LA guest/序章进度保留。
- 接管入口：[viewer_v1_result.json](viewer_v1_result.json)。主对话先看首帧，再决定独立 v2 完整周期；本条线不自行启动 v2，不跑任何 Editor，不修改共享图库。

## v2 黑鸦原 Timeline 全周期已真机回收

- 任务 `20261117-144940-633701`：passed / exit 0，54.7 秒，`awm verify matches=true`；输入指纹 `db564c703208677ba7932ae554b8ad9acf4ca616395d8b57289b72bd1391aee9`。
- 实际 APK 0.2.0/code2、ARMv7，70,033,829 字节，SHA256 `b9d243aba635ec895b005da201d5e91dad1be9283a85239b5d30333b0e41495b`。完整内嵌配置只改授权五字段：captureRequested=true、captureMode=cycle、fps12、2048、dist50；保留22原包/root字段/原时长。
- 同任务先 probe，后新 run `20261118-025143-529` 采样。mode=full_original_timeline，128/128 PNG、128 行 frames.jsonl；全图2048方形且128个不同SHA。hold总和10.666666666666秒，末采样10.583333333333334、末hold0.08333333333266602秒。完整PNG已本地逐件verify。
- 当前任务输出：`D:\gamelab_cache\la_device_presentation_20261117\viewer_results\20261117-144940-633701\out\20261117-144940-633701\`。run内有frames.jsonl、frame_metadata.json、frames/black_crow_world_default；本进程日志、probe/completion与包清单在任务根。
- runner最小补充全周期mode、PNG与JSONL数量、逐帧时刻/正hold、hold总时长核验；未扩测试框架，未改APK/Unity工程。中帧000064目视模型正置、阴影和底部粒子可见，无粉材质；完整动态目视与GIF派生交主对话。
- 取齐后只卸本次新viewer；other_package_paths_unchanged=true。fresh核OnePlus ready/无job，证据D盘viewer_v2_release_device.json。未启动Editor，未改原LA进度/账号，未开手机录屏。
- game_presentation_accepted仍false：原地形/世界UI/后处理未加载，不冒称完整游戏实景。主对话下一步：按真实逐帧hold生成可看动效，目视全周期、审模型与特效是否完整，再决定图库呈现；原LA实机四款入口仍0/4。
- 机器接管入口：[viewer_v2_result.json](viewer_v2_result.json)。

## v3 三款串行准备（尚未出包运行）

- runner按completion.frames_relative_dir读取当前款frames目录，核安全run路径和JSONL对应PNG，数量按原duration×fps计算，无固定128。
- 每款capture先把完整同款config的captureRequested设false推到新viewer自身files，先验证目标root probe，再推true跑周期，不让默认黑鸦probe替代其它款。
- la_device_v3_stage.py只在实际0.3.0/code3与父agent给SHA吻合时准备单款输入；不提交、不安装，已过Python语法检查。
- 原dist100保持，1005/1013/1017分别预期160/120/208帧；等待父agent实际Succeeded与SHA再逐款独占OnePlus串行执行。未运行旧APK、未启动Editor。


## v3 首两款实测门禁失败，第三款进行中

- APK实际0.3.0/code3，70035996bytes，SHA bba89824a5942775fe8aa7b0e5e20fe1850da1525433525e76508a28d5f2e2eb。
- 1005任务20261117-150714-560c07：同款probe失败、0帧。19粒子/1Animator/1Director/原Timeline与root均匹配，但7个幽灵renderer材质槽missing，含active节点。原final-probe完整errors和renderer详表已回收给父agent；verify=true。
- 1013任务20261117-150912-894485：同款probe失败、0帧；EF_17_huanxiangzhicheng_xuli/Head及xulipao等missing。完整probe/log回收，verify=true。两款不盲重试、不造材质或忽略缺槽。
- 失败新viewer均另行独占短任务核精确APK SHA与对应failed runid，二次取完整files后仅卸本次viewer；清理任务20261117-150840-33741c与20261117-150951-cfcfee均passed/exit0、fetch/verify=true，其他包清单一致。
- 1017在freshready设备独占任务20261117-151020-a245f5进行中，输入7700a42a09e6b1afbaaecacd0c8b7714d3a4771bf810b03f84d0cad4baa43368；尚未判成功或最终释放。


## v3 三款本轮收口

- 1017任务20261117-151020-a245f5已passed/exit0、verify=true，run20261118-031222-425；完整208帧和208行JSONL，2048方图、208独立SHA，本地逐件PNG verify通过。原周期与hold总和17.26385436939698秒，最后hold约0.013854369397秒。
- 当前任务D盘viewer_results/20261117-151020-a245f5/out/20261117-151020-a245f5/runs/20261118-031222-425；frames/build_pifu_haidaochuan_world及frames.jsonl、frame_metadata.json可供主对话编码。中帧104目视船体、蓝色内置效果、原阴影均可见，无粉材质；未作裁图/调色/改摄像机。
- 1005七处、1013四处材质槽missing，完整probe含root/Timeline/rendereractive/shader槽等证据已给父agent/原包组；这两款0帧，不盲重试。
- 三款原任务和两次精确viewer清理任务均已fetch并verify=true；1005/1013回收后专属清理、1017回收后runner卸新viewer。other_package_paths_unchanged均true，fresh设备ready无job，D盘viewer_v3_release_device.json。原LA/X2/X3未改，无Editor，无未停录像。
- 接管入口viewer_v3_result.json含逐款完整probe/completion/session/verify与成功帧SHA。主对话下一步：惊魂号先按JSONL真实hold编码/目视，另两款等原包组查明缺槽是否真实缺依赖再定修复；game_presentation_accepted仍false。


## v5 重验进行中

- 父agent已核本地构建成功并授权，实际0.5.0/code5、70037444bytes、SHA 4dd7073fc0f4d6f56a8c0ca1b3b26ef26c25dfa03d2c4ca35bec34a7cceb1fe2。修改点为原None槽/禁用renderer/无发射空容器的有效绘制门禁，每帧PNG前仍查实际槽，不禁原粒子不换材质。
- 本子任务仅给既有stage/submit加精确version+SHA白名单，日志按version独立命名；复用原v3完整request、dist100/12fps2048，未改APK/Unity工程。
- 1005 freshready独占20261117-151718-e60efd运行中；同款probe已done，尚未判周期完成、回收、最终释放。1013已stage待串行，1017不重采。


## v5 两款重验成功，四款完整周期已齐

- 1005任务20261117-151718-e60efd，run20261118-031921-271：160/160帧、160独立SHA、13.333333333332秒、末hold0.08333333333199988。
- 1013任务20261117-151837-723c18，run20261118-032040-111：120/120帧、120独立SHA、9.999999999999秒。
- 两任务均passed/exit0、verify=true，probe与整个cycle的errors空，full_original_timeline/capture_complete=true，JSONL逐帧hold核对完成；全部280张PNG在本地逐件verify通过。保持dist100，未禁粒子/替材质/改Shader；具体运行源码与门禁修复由父agent提供，本条线只核精确APK及真实输出。
- 当前D盘viewer_results/<job>/out/<job>/runs/<runid>分别含frames/build_pifu_guiyixiaowu_world与frames/build_pifu_huanxiangzhicheng_world、frames.jsonl、frame_metadata.json。中帧小屋80可见幽灵/辉光，幻想60可见气球/烟/船体，两者原阴影正常，无粉材质；未据中帧冒认全周期最终目视通过。
- 本次viewer均回收后卸载、other_package_paths_unchanged=true；freshOnePlus ready无job，D盘viewer_v5_release_device.json。原LA及其进度/账号不动，无Editor，无设备录像。
- 机器入口viewer_v5_result.json与README已更新，v3原失败证据保留。四款独立播放器周期齐：黑鸦v2 128、小屋v5 160、幻想v5 120、惊魂v3 208。父agent下一步使用逐帧hold编码并目视，再接图库；仍缺原地形/世界UI/后处理，game_presentation_accepted=false。

