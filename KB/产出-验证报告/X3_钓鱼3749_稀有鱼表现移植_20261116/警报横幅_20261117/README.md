# 钓鱼3749 品质警报横幅 · FINAL交接入口

目标：普通鱼不触发，稀有/史诗/传说按配置品质显示鱼图和警报横幅；只移植用户批准的这两项表现。

## 当前交付
- 代码 `9293498b94ef9659eb7220f5e90f91d9e3e29e71`，远端SHA已核实相同，工作树干净；df MR !5699，交leader验收/合并，本窗口不自合。
- 独立WT `D:/X3Worktrees/fishing-rare-fx-df-20261117`，最新df底座82bf1547b2b（含!5679/!5701）。相对底座净差6文件，无规则/礼包重复改动。
- 离线7632源/343引用：0错，305既有警告；完整本地ExportTable exit0。六条Text×16语=96格回读，独立Bite11/11、Caption10/10；云Text尚未同步，不冒称云表已更新。
- 本轮Unity已实测：普通无警报，Q2蓝/Q3紫/Q4红金，真实鱼图、两行CN和长DE未越界，期间Hit不增加进度，结束后原生收线盘/循环视频就绪；警报中关闭重开无残留。零尺寸/极小高度网格0/276/64顶点，有限工作量。
- 31.3秒真实连续GameView采集766帧（平均24.5fps），右侧步骤说明MP4约31.6秒，两种MP4完整解码0。不是截图拼片。
- !5701精确LFS压码率EnterReel/ReturnIdle均原生回调正常结束，复看序列未见黑帧/明显内容跳变；录制最大采集间隔95/113ms，不以此承诺逐帧零丢帧。四档均覆盖Idle→原生EnterReel→ReelLoop，ReturnIdle从CatchHold回Idle。单独强制重播EnterReel的前画面是旧Reel姿态，不用这段开头裁决正常入口首帧。
- GUI finish/complete通过。24个临时源/缓存/两视频已逐字节还原，主仓git status与接手时一致；原程序集MVID2fc3616d已恢复，Play=false/编译false/0错。owner已交回linkang-a6，见owner-return-receipt.json。

## 验收产物
- 连续录屏：[品质警报_实机.mp4](实机验收_20261117/品质警报_实机.mp4)，步骤：[品质警报_实机_steps.json](实机验收_20261117/品质警报_实机_steps.json)。
- 四品质对照：[网页vs实机_四品质.png](实机验收_20261117/网页vs实机_四品质.png)。相同咬钩警报阶段、网页约200ms，Unity实际381/210/199/209ms，精确偏移在runtime.json；不伪称逐毫秒同步。网页背景视频/红暗角不在本次移植范围。
- 关键步骤约：1.4s普通、6.4s稀有、11.9s史诗、16.8s传说；20.1s独立视频回归；29.7s德语/中断重开。开放收线各约4.3/9.3/14.7/19.6s。
- 运行断言、配置鱼ID、版本MVID、采集间隔见实机验收_20261117/runtime.json及media-review-stats.json。截图只证明展示，等待/清理交互由运行断言和连续片共同取证。

## 实现与发布
- UIActivityFishGame.cs只加OnPreview→Show、RunFrame→Tick、隐藏/领奖→Hide及输入等待接点；差异单列host-hooks.patch。RarePresentation读取highestFishId→CActvFishingGameFish.Quality，仅Indigo21760002，Q1不触发，Q2/Q3/Q4保持650/1050/1500ms，一批只触发最高鱼一次。视频与横幅最后完成的一方开放收线。
- FishingGameRarityWarning原生MaskableGraphic+真实DK鱼图，继承现役字体，两行Text、非射线、测字宽居中。零尺寸不画网格，极小高度步长有下限。新增2源码+2meta，无新图片/视频/DK/材质；不新增天气、暗角、运镜或飞鱼，不删除已有飞鱼。
- Text六新行通过官方add/import，原有目标字节与值保留；生成bytes不提交。发布方式：客户端DLC+Text配置，无服务端/协议/玩法/奖励变更。
- 范本测试是从真实HUD进入后，在PlayerLoop调度配置鱼的真实预览回调；不测试服务端掉落、扣饵、发奖，也未伪造奖励或发送购买/GM。其他14语只有导出/静态检查，未逐语实机截图。
- 运行接入是在共享基线上最小patch，非整WT覆盖；实际共享源指纹和原像见runtime-install.json，候选WT指纹见gui-evidence.json。主仓分支未切，未复制DLL，未另开Unity。

## 接管与复用
- 代码骨架：配置品质分支、视频/横幅双等待、生命周期清理、非射线原生UI、Text16语。可换皮项：渔场、品质色/时长、鱼图DK和标题副句。
- 经验：bridge EditorUpdate直接调短时UI会遇到Time.unscaledTime滞后，状态Playing=true却未画出。测试必须先UniTask.Yield(PlayerLoopTiming.Update)，记录真实时钟和帧。v2是被复看推翻的旧试录，不作验收；只用本FINAL v3。
- 不采纳方案：网页全套天气/暗角/运镜/飞鱼，用户已明确收窄；旧清单不能恢复这些范围。
- 工作证据/脚本：E:/X3FishingRareWarning_20261117；本目录FINAL是可接管入口。规则/礼包旧!5696已关闭由18并入!5679，禁止重开或重带。
