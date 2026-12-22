> **11-03已批准合入并改走本地导表。** !4878已去WIP合入dev_festival_11，merge `4a4773cd`；合入树与已验6019完全相同。按用户最新要求，本地完整官方导表exit0、556份bytes及关键字段反查通过；CI30537保留后台，不冒称CI成功，也不阻塞本次收口。产物D:/X3Export/siren-merged-local-20261103/official_export/ProtoGen。最新回执：资源侧适配_20261103/合入放行_20261103/README.md。下文旧WIP限制为放行前历史。

# 普通海妖资源侧适配 · 当前 WIP 入口

当前源 **6019bb53072722baf79e50a2a5ea1c09a9153b25**，同远端及 [!4878](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4878)，保持 WIP、未合。用户23:50要求资源侧修复，旧65b9064a三CS补丁已撤回并留档；相对bc0a的净C#差异为空。

普通待机沿用既有成品，前景完整等比缩至768×960，居中放入1080×1080方片；四周用同片强模糊背景补齐，不裁人物、不新生成。H264/yuv420p/24fps/121帧/5.041667秒/静音，原meta、GUID和DK不变。原4:5成品完整保留为_原4x5保留.mp4。首中尾前景比对及规格见video_proof.json。

普通兽形新增独立Mecha_SeaDragon_Ordinary.prefab/DK/GUID，从原普通SeaDragon复制，只改根名称和内部Root倍率0.26666668（同族三倍归一后再留20%摆尾余量）。保留原网格、材质、动画和事件，无一期紫色特效。源查明普通/一期/传奇均无Collider，实际差异在子Renderer倍率；因此不添加猜测Collider，不改相机、共享prefab或代码。MechaSkin仅40020204.DKModel一格改到独立DK，其余8行字段比对一致；Display/Path双写、白名单仅增1键。此模型也用于行军/地图：已核原生行军预览，真实地图战斗未测。

[最终两段连续MP4](实机验收/README.md)分别36.2秒和55.4秒，左实机右说明；自看、全片解码exit0。覆盖650/1200阶段标题进度（没有新领奖）、七天与永久预览、视频/模型大小窗互换、原生皮肤入口和普通行军。一期/传奇同窗口参照保存在运行证据/pre_record_margin；本轮不改其资源与默认展示参数。

官方完整ExportTable exit0，protoc/localization/MD5三签名；三档最终DK门禁覆盖6019/tree935f并exit0。ActvScoreGroup、RankCfg、Reward二进制与原官方导出完全相同。代码DK扫描EMPTY仅表示无新代码引用，不当注册证明；4项存量const警告保留。资源导入与原5b9e模块证据见asset_import_verified.json，未写主仓CS、未重编、未切Play、未开第二Editor。GUI本轮4状态finish检查通过并complete；独立验收员已复核两片SHA/probe/完整解码、原生状态与实体还原通过，可交leader审；证据与SHA见gui-evidence.json、recordings_verified.json。

共享74472/3080已恢复原30978账号、原视频和六配置全量缓存，临时模型/meta移出Assets归档保留，DK逐键与valid集合完全还原为13762；原CS、共享Display/Path/tableResInfo字节未改。持久桥STOP/worker exit0，浮窗关闭并正式交回leader。精确回执见交窗回执.json、共享状态_交回leader.json。当前共享Editor已还原，不能称仍加载MR资源。

650/1200真领取/重登防重与2400榜奖沿用[既有有效片](../实机验收/README.md)，本轮没有重复交易。传奇候选1头像+独立idle_v5+原0/2/3/4+SeaDragon3维持既有成品，不采用当天新生成；其大模型现役摆尾可能触右缘，仍不宣称完整边界通过。激活/升级全幅段只核资源播放，非真实事务；榜结算邮件、七天到期、真实地图战斗未测。

正式ROI、两档属性敞口、同档活动绑定/白名单、随机棋盘/工具与完整拼图假设校准及leader/user审批仍未放行，不能去WIP或合并。

文件状态：当前两段为FINAL_FOR_REVIEW；65b普通适配片为SUPERSEDED；025439预览因3.269秒采样间隔为PROCESS_ONLY；所有候选和补丁保留，不清理。

会话登记补核：后到派送把已完成GUI任务重新激活并清空manifest关联，原台账未损坏。本轮验证现有台账后恢复关联，同一Stop由block变为空，官方complete再次通过；没有修改全局hook或重新接Unity。复现及修复前后结果见hook_台账关联复核.json。底层派送分类/恢复入口尚未修改。
