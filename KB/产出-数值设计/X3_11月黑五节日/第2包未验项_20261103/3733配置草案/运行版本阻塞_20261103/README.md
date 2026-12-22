# 3733实机前置阻塞：当前运行版本未接阶段奖

目标：录df11@8914a697（!4985）九档货架、限购、3/6/10阶段奖/防重、换场或重登及背景。

**本轮未进Play、未进游戏、未录制，0条MP4；GUI仍未验。** bridge已接通且只执行读取，阻塞为现场实际程序集不含阶段功能。

## 现场与目标

|项|现场实际读取|目标源|
|---|---|---|
|客户端消息版本|2646，MD5 438D65C9CFB975DEFE38C127EBDB9EC5|df11源2649|
|ActivityFlashSaleData|没有stageBoughtCount、stageRewardClaimed|阶段累计数与已领位掩码|
|CActvFlashSaleCfg|没有StageThresholds|3/6/10与Reward302/2022/100|
|UIActvFlashSale|没有InitStageReward，阶段partial未加载|阶段奖显示与原生领取按钮|
|服务端DLL磁盘检查|GameServer.dll和GameServer.Hotfix.dll均未找到stageBoughtCount/StageClaimReq标识；这是磁盘检查，不冒充进程加载模块证明|同版Model/Hotfix处理阶段领取|

仅叠加8210配置仍无法产生真实阶段按钮、协议或服务端处理器，不能据此验阶段奖。

## 已准备的受控集成材料

- D盘固定源客户端已编译exit0：7241源、343引用，source scripts tree b48749ec75d0aa88daed841049b2e30a7417e7d4。`D:/X3FlashSale3733Acceptance_20261103/client_8914/client_compile.log`及GameMainLogic.dll。**未加载共享Editor，不能当当前运行编译通过。**
- 原阶段提交ba01c3c3624及防重修复0f3d6065ea0已定位。原阶段源码增量在D盘15路径只读check：VersionControl.cs、ActivityMeta.cs公共通知处两处不适配现场；其余路径check未报冲突。材料`3733_stage_source.patch`、`stage_patch_check.json`。只做check，没有apply到主仓。
- **不能整份覆盖目标协议**：现场gift.cs有多倍券couponExtraInfo，目标换为团购unionRechargeBargainExtraInfo；现场activityGuildRegatta.cs有personalRankId，目标没有。直接整份换目标协议会撤掉现场其他WIP字段。
- 下一步须把阶段奖协议按增量合进组合运行态，保留其他WIP；对齐客户端与服务端Model/Hotfix，确认实际加载字段/处理器后再录。这涉及协议与运行版本集成，不是改TSV或强开UI可以替代。

## 交回现场

- owner已交回leader，持久bridge worker退出0；非Play、非编译、录屏回调null、GameBoot场景dirty=false，原UI MVID5b9e15c1-472f-458c-a4a9-e870fedfa3f0。
- 本轮共享工程/服务端/场景文件叠加均0；24条目标源路径的SHA及存在性与起始一致，main status字节一致、HEAD未变，因此没有本轮待还原文件。
- 没有电脑控制、.unity写入、GM、服务器启停/重载、奖励/限购/阶段状态修改。钥匙替换、Skin15、iGame均未动。
- 精确回执和证据：本目录JSON；全部D盘过程稿保留。收到可运行同版环境及正式交接后继续3733录屏，不扩展其他任务。
