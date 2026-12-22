# 4078 A2 实机补测：关键保护已验证，仍有两类未核

给 leader 的结论：本轮关键保护链通过，19:29 已还原交回共享 Unity；活动结束宽限期和真实写库失败重试未测，不能据此宣布全部实机验收通过。

## 被测代码与环境

- !6108 master `cdad94ef7653e785fc57cccd40d6247bcb62b0c1`；!6109 dev-r2 `cde11ba3dd3d1c6af2dac1b5cfb70286397828a1` 保留 WIP，未提交新改动、未合并。
- 按 leader 批准的增强叠加方案，在共享 `local/df-20261118@58a3eb22553` 上叠加 master 候选 9 个源码及 policy meta；包含常驻 CSShared 数据模型、上游 policy 和 PaidUnsettled 依赖。不是把旧主仓整切为 master/dev，也不是直接替换分支 DLL。
- 独立闭包 WT 完整编译验证后，现场 GameServer 主程序集及 Hotfix 配套重编、实际重启，客户端源码重编。使用现场协议 2680；未混其他协议 DLL。测试账号为新建本地 3080/32899，已跳过引导。
- 确认实际 Play 的 GameMainLogic MVID 为 `e79d825a-f253-4931-b16b-2857487eeeec`，与新编磁盘 DLL 一致；主程序 MVID 为 `9e51c1b5-a0c2-42cc-bd25-e81ac32bbe10`，持久字段真实存在。
- Hotfix 启动器会用 Mono.Cecil 改名并随机改 MVID、重排元数据 token；不能要求运行 MVID/原始 IL 与输入 DLL 一致。已比对实际新输入 DLL SHA256 与运行中 6 个关键方法的规范化指令、常量和成员名，全部一致。服务端重启后再次确认。

## 本轮结果

| 场景 | 结果与实际观察 | 原始证据（run_1808 内） |
|---|---|---|
| 新 Prepare 后支付选择窗关闭/隐藏/销毁 | 真实入口、现金确认、Prepare、遮罩关闭；生成取消终态，券不扣；另一 SKU 可 Prepare，隐藏/销毁不重复释放 | runtime-results.json，第1组及 fresh/close 探针 |
| token 已交支付入口后，旧端两类 SDK 取消 proof | 新 token 持久资格仍 true 时，客户端 Fresh 已撤销；实际网络发送 IAS_ERROR_PAYMENT_IS_CANCEL、missing_pay_token 均拒绝释放 | 第2组；第一段录屏末段 |
| 真冷域 + 服务端重启/Mongo 重载，复用旧 T 后关窗 | 客户端 AppDomain sentinel 丢失；服务端实际重启，T 从 Mongo 恢复。复用 T 持久化资格 false，关窗不释放；旧 prepay proof 也拒绝；另一 SKU 返回 1010064 | 第3组、cold-other-1010064.log、cold-server-loaded-verified.json |
| 同一 T 晚到支付及重复通知 | 经实际持久可靠收件箱投递 QA 支付通知，真实事务发奖：券1→0、57005数量240→1640，产生 Paid 收据。换可靠消息 ID 重投相同订单，券/奖励/收据数不再变化 | 第4组；cold-late-paid/replay-* |
| 正常金砖付款 | 实际购买按钮；按配置加恰好499金砖，499→0、券1→0，Local 终态一笔 | 第5组；normal-gold-before/after-evidence.json |
| 4075 原场景 | 发 Prepare 后同调用退出专区，Ack 到达后取消成功，形成持久取消收据，券不扣 | 第6组；ack-after-evidence.json |
| 20秒窗口 | 实际服务器 preparedAt 构造窗口；实际回读约16.2秒时取消成功，21秒外拒绝释放；两类 SDK proof 在窗口外也拒绝 | 第7组；window-in/out-*。精确20000/20001毫秒属于此前离线证据，不当作本轮毫秒级实测 |

所有数据库操作仅针对新 QA32899。晚到支付使用本地 QA 的真实可靠消息入口和结算处理，不代表真实 SDK 扣款或网页回调。Editor 的原 SDK 入口会转本地 BuyGift；测试已开启正式服校验并令余额不足，使该入口拒购后保留预约，不把 Editor 免费付款当 SDK 付款。

测试造数时曾遇到本地免费付款开关及 GM 金砖单位问题；相应过程保留在原录屏，之后重新构造并核对了实际交易前后状态。结果表只采上述有对应持久证据的有效用例。

## 未核与下一步

1. 活动结束+1小时边界：有券且无冲突的晚到结算；有冲突时不扣其他预约的券并写真实 PaidUnsettled 持久记录。
2. 人工接管记录真实 DB 写入失败时，可靠收件箱保留原消息并可重试。
3. 真实 Android/iOS SDK 扣款、取消回调、Web 收银台关闭/返回交 QA；本轮实际验证的是旧形状取消协议到新服务端后的拒绝行为。

本轮最后一个业务用例于19:17:13完成，未在65分钟停测点19:18:45后启动新场景；19:22停录并退出Play进入源码还原，19:29交回，早于90分钟截止19:43:45。未用剩余占用时间继续扩测。若要补上前两类，需要 leader 重新排期放行；交回后本轮授权已失效。

A 的业务取舍仍为宁锁不误放：只允许本进程新 Prepare、未交支付入口、服务端资格可证且在20秒内的选择窗退出取消。SDK结果、旧 token、冷态来源不明不据此释放。预约计数何时停止仍按上游活动结束+1小时 policy；该上游宽限期与20秒取消窗口是两件事。

## 录屏与还原

真实域重载需要退出 Play，因此保留两段各自连续、未剪切、未加速的原录及左游戏右说明版；不宣称跨域重载是一条不断流视频。视频文件和对应步骤由本目录的 video-index.json 索引，解码与抽帧自看记录在 video-review.json。

- [第一段说明版：新预约退出、SDK交接与旧proof拒绝](4078_A2_1_连续实机说明.mp4)，约9分54秒。
- [第二段说明版：冷态复用、晚到幂等、正常付款、4075与20秒](4078_A2_2_连续实机说明.mp4)，约23分55秒。
- [视频索引与步骤](video-index.json)、[解码和自看记录](video-review.json)、[原帧连续性](recording-integrity.json)、[还原回执](evidence/还原回执.json)。

第二段按通用模板合成长说明面板时发生 vf 内存不足；降静态说明中间帧率仍触发4GiB监控上限而停机，原始录屏均不受影响。因此改用原30fps游戏作为唯一主时间轴，按原时间点叠加单帧静态说明图，省去长PNG时间戳补帧中间流；游戏不剪切不加速。说明图继续用标准渲染器，仅缩短显示标题避免时间线文字越界，完整备注和业务步骤保留。30秒探针验证画面和内存，再跑整段并完整解码。限制滤镜/解码线程并记录峰值RSS，超过4GiB就停本任务编码。未修改共享合成工具，失败日志及有界重试数据另留 run_1808。

原始帧保留 D:\KB_录屏过程稿\X3NEW4078_01a207bb_20261124_184104\raw 与同父目录 X3NEW4078_01a207bb_20261124_185807\raw。D盘余量低，合成文件放本 KB 目录，未清理原始帧或备份。

19:29:06 已按原备份逐字节恢复14,003个文件、完整 Git status、8,610项注册表偏好、GameBoot字段、场景和原客户端 MVID。恢复原 GameServer EXE 并实际重启为 PID2636，原主MVID `d4dcfc90-e344-464a-be74-3fd53dca08c3`、字段不存在、协议2680、公服开关false、时钟偏移47572608ms均已确认；Unity45612/Center160404/Map163632保持原进程。

本次 Unity 自动打包使原先 Git clean 的 AtlasVisitLike.spriteatlas 变脏；已先存留生成内容，再仅还原该文件至原 clean 状态。其他原脏文件一律用本轮字节备份恢复。未清库、未清理无关文件；新QA收据保留为证据。

共享 JSON current_owner 已改回 leader，recording=false、live_written=false。本轮完整还原回执与运行输入留在：D:\CodexWork\X3NEW-4078_20261123\official_lock_2043\live_A2_1729\run_1808。关键小文件另存本目录 evidence；2.3GB 原始备份仍在该 run 的 backup，不复制膨胀。

## 接管要点

- 继续测试前读本页的未核项，再取新放行，不重复已经有证据的关键链。
- 私有闭包 WT 为 C:\x3p-wt-4078-a2-runtime-1124；其9个输入 SHA 与本轮叠加输入相同。共享主仓已还原，不能再拿主仓旧源码 SHA 当候选指纹。
- 取消/结算对象归档后会从 active purchases 消失，取证须同时读 Common.GiftCouponPackReceipts 的 purchase，不能把 active 不见当释放成功。
- 热更加载器会重写 Hotfix MVID 和 metadata token；验证新输入路径+哈希，再比关键方法规范化语义。
- 服务端程序集变动必须主程序/Hotfix配套并重启；还原必须恢复原 EXE/DLL/PDB/md5，重启后验实际加载，不能只看文件或 PID。
