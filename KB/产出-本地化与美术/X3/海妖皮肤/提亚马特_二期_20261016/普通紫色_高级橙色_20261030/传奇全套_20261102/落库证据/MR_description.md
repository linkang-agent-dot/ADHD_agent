传奇海妖40020203此前存在共用头像、卡面/全身回退一期及待机沿用旧文件的问题。本MR新增独立传奇资源并改引用，普通40020204与一期已用文件保留。

## 当前行为
- 用户已确认阶段门槛650七天／1200永久、2400上榜资格；传奇仍需前20名，不是200美元保证获得。
- 新增7个独立DK/GUID：已定稿人形待机v5、兽形待机0/激活2/人形升级4强化片、传奇兽首头像256²、兽形卡面308×420、人形全身1024×1536。
- 仅40020203六个DK字段改变。旧gold_1恢复原字节；普通独立待机及一期资源不变。Display/Path双写，白名单取官方导表产物。
- 兽形升级3两次生成均演出偏移：第一次video_modify提前显形；18:51授权最后再试一次，原首尾帧角色锁定修正空景，但3秒俯冲、5秒横向擦过、8秒回落定姿仍偏移。两次候选留档，沿用旧3，不做第三次，因此不称全套替换完成。

## 验证
- 当前源3b432e5404cdc2b4b1a74aab2feba2fafe86a53a；feature远端/PUSH-VERIFY与本地同SHA，未合主线。
- 官方ExportTable exit0（三签名）；7DK/meta独立，Role1332→1335、Video343→347，全部旧映射保留且下标平行；源与MechaSkin.bytes六字段一致。
- DK pre-commit/pre-build/feature-done均exit0，引用的staged tree与最终HEAD相同。存量4项const告警保留；无C#变更，feature-done未做C#漏注册扫描。
- 独立config验收8/9通过；旧数值ROI/绑定/随机校准未由本轮媒体验收解除。
- 自包含旧新对照HTML10.9MB；原路径与隔离目录17张图片加载、切帧、放大、无横向溢出通过。包含所有原生候选及退回原因。

## 实机与去WIP
- 本轮同一既有Editor已恢复，无第二Unity启动。源3b432e5404c对应导出行级缓存+媒体SHA接入，不称整个WT客户端已构建运行。
- 四条左实机右说明连续成片：阶段72.8秒、两档新资源79.0秒、榜奖27.6秒、行军29.0秒。全片解码exit0、关键帧已复核；原生采集均值18.6～19.9fps，非原生30fps。
- QA32377/3080：649→650、1199→1200真实挖掘；54008七天×1与普通永久expire=-1；真实重登持久，两次重复请求1017003且资产不重复。榜奖页实际显示2400资格，真实皮肤页40020203与新专属头像一致，两档原生行军预览已打开。
- **原生视觉未通过**：普通/传奇视频或兽形小窗有裁切；阶段模板标题/进度文字缺失。全屏ScaleToFit片段仅验资源播放，不是实际激活/升级事务。卡面/全身真实地牢与剧情上下文、榜奖结算邮件未完整覆盖。
- 新兽形升级3演出偏移已退回未接，仍旧3。通用Item54005/54006图标未改；普通与一期、Puzzle1845/卡111保持原样。
- 21:00:53正式交回leader：30978/3080、PlayTrue/compilingFalse，录屏和自动回调已停、两个本窗bridge worker STOP退出。主仓C#与共享Display/Path/tableResInfo、客户端磁盘bytes未写；当前客户端三表/16DK为Play内存叠加，退出或编译后需受控重装。实际服务Resource三表五行及对应MD5有备份；三个无效bin镜像已还原，拼图Reward未写。
- GUI finish预期失败并保留具体问题，不写complete。保持WIP；用户看过对照页＋本轮录屏点头，且leader抽查后才去WIP。旧ROI/绑定/随机校准阻断仍保留。

## 证据入口
`KB/产出-本地化与美术/X3/海妖皮肤/提亚马特_二期_20261016/普通紫色_高级橙色_20261030/传奇全套_20261102/`
- `传奇全套_旧新对照.html`
- `落库证据/source_audit.json`、`asset_registration.json`、三档门禁日志
- `HTML验收/verification.json`
- 本轮完整导表：`D:/X3Export/siren-legend-fullset-20261102/gifts_final`
- 当前运行交接：`E:/X3SirenLegendAcceptance_20261102/handoff_to_leader.json`（runtime_blocker.json为已恢复历史）
- 四条当前录屏入口：`KB/产出-数值设计/X3_11月黑五节日/海妖挖孔排行榜_3768/收口_20261102/实机验收/README.md`
- `落库证据/最终四片验证.json`、`gui_check_finish.json`；全部7DK完整回执为`落库证据/全部7DK.json`。

视频3最后加试证据：`video_3_retry_SE/main_verdict.json`、`chosen_input_role_mapping.json`及live schema；第二次native SHA e2de6afc9205ea87050d55e53ea53d2f6ddd100edc51946ec7a79964cdf786ee。自包含对照页已更新第二候选，最终路径和隔离副本重新验证。此轮没有WT/DK/Unity改动，源SHA不变。
