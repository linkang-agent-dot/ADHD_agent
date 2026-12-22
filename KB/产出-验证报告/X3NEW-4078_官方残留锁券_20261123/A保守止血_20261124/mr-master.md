⚠ 未经 leader/用户确认禁止合并

目标 master；追加提交 48e70bc0f329f2e88e74156154105c3a940dbfc7，父提交 27c56828bdc6d267eb2296167f1925dc871ef2fd（保留原历史，未强推）。

## 本轮：A 保守止血（用户/leader 11-24 10:29 已批）

目标是防止已交平台的旧预约被误释放。只允许“当前 GiftMeta 本次刚 Prepare 创建、尚未调用支付入口”的预约发取消；宁可仍锁券，不凭本地没有支付锁推断未付款。采用 A，不做 B 的持久支付阶段/握手，不新增消息协议、不做 TTL；维持单一 WIP: 标题，API draft=false 按用户选择保留。

触发：唯一券，A 已交 Web/原生 SDK → 原 Prepare 起20秒内进程冷状态丢失 → 重试同 SKU 复用 T → 关新选择窗。旧版会误取消 T，让 B 抢券，A 真实付款晚到时拒发。本轮让客户端不发该取消，服务端也拒绝复用/未知 token 的取消。

## 改动及兼容边界

- 新 token 使用现有字符串字段绑定创建 requestID（cp1:requestID:唯一ID，最长56字符，小于既有64上限）。客户端只有匹配当前请求才登记本地可取消资格；恢复、Meta清理、同SKU复用和旧格式均无资格。调用 SdkBuyProduct 前不可逆撤销，SDK cancel/missing PayToken/未知失败也不恢复该资格。
- 服务端预约模型新增持久 bool prePayCancelEligible，历史缺字段默认 false（不可取消）。新格式创建置 true；同 request 重试和新 request 复用两个 Prepare 分支均先持久化 false，再回 Ack。保存失败不得返回可用的复用授权。取消处理对不合格/来源不明 token 保留现有参数错误；不新增错误码。
- 该字段记录创建/复用资格，**不是已实现服务端支付状态机，不证明平台无在途订单**。本轮不处理恶意客户端绕过流程，不对未知平台结果自动返券。
- 新字段位于服务端主程序集的 CSShared 持久模型；服务端主程序集和 Hotfix 需匹配构建，不能仅向旧主程序集替换 Hotfix DLL。本轮仅 WT 编译与源码提交，未部署/热更。
- 新建未交支付入口的窗口关闭/销毁/原页退出、4075 Ack 时页面已退仍走原取消路径；上游 CheckCanPrepareGiftCoupon、实际付款余额/券/限购、0b6e718 的20秒限制和结算幂等不放宽。GP仅Web实际依赖 !6102（merge a8a6d135214），保留其界面行为。
- Yuanchao Yao / akedia：上一轮 GiftCouponPackPrepareGuardStructureTest 仅把生命周期顺序断言中的 ReqBuyGift 调用从3参数更新为 request.canContinue 的4参数；本轮A未再修改该守护测试，29项重跑。作者通知由leader转达，未使用@。

## 本轮离线验证

两条分支生产补丁和QA文件一致。各自客户端 GameMainLogic csc 0错、服务端 Hotfix 含主程序集引用重编0错；完整构建告警 master195/dev198（含现有分析器/配置锁告警），没有把警告过滤成通过。

每线31/31：原23场景保留，其中2项 SDK 失败用例按A改为“保留预约”；新增8项冷状态丢失/复用/旧回调/历史默认/恢复/保存失败/token绑定。上游守护每线29/29，未改断言。测试宿主首跑定位/稀疏输入失败日志保留，修正准备后全绿。

GPT原 extra_probe 按原样复制到独立目录复跑，两个固定旧head均观察到原风险（该脚本 exit0 表示成功观察到风险，不是修复通过）。新版 ConservativeCases 断言：冷状态丢失+复用T+关窗不发取消；直接补发旧proof服务端也拒绝；B返回1010064；A通过原样晚到券检查，边界模拟扣券/幂等发货一次。

范围：真实生产客户端路由、完整服务端Cancel/复用保存helper、原样预约模型和晚到券检查参与；Prepare资格/快照、DB、SDK、扣券发奖提交为明确边界替身。JSON恢复不是Mongo重启，宿主冷状态模拟不是真Android重启/扣款，不能据此宣称完整付费事务已实机通过。测试源码与提交字节已关联（仅换行标准化）。

## 已知残留与待验证

- 超过20秒再关窗仍可能锁券；20000ms接受、20001ms拒绝保持。
- 旧token/复用/Meta重建或冷启动/丢包丢Ack，以及进入支付入口后的SDK取消、缺PayToken，即便实际没扣款也可能保留券；这是A批准的保守边界，不宣称“所有锁券已修好”。
- 真实Android、Web收银台、SDK取消/失败/扣款及晚到平台回调交QA。没有据外部收银台关闭返券。
- 本轮共享Unity尚未放行，未调用桥/叠主仓。上轮127秒仅Web视频、88秒双选项视频均不能证明本轮A/冷状态场景；等leader派GPT复审无阻断，再放行后补测、连续实录与逐字节还原。
- TTL仅后续建议：需支付平台权威查单/关单与可验证释放策略，不能按年龄盲目返券；B握手/阶段本轮不做。

## 证据与下一步

当前离线入口：D:/CodexWork/X3NEW-4078_20261123/official_lock_2043/conservative_A_1124/README.md
原GPT红基线：同目录 gpt-original-red/baseline-run.log、baseline-binding.json
两线测试/构建：同目录 master/ 与 dev/（results.json、regression/、guard-results/guard.trx）
上轮录屏与还原（历史）：C:/ADHD_agent/KB/产出-验证报告/X3NEW-4078_官方残留锁券_20261123/仅Web新基线_2236/

下一步由leader派GPT复审；无阻断后另行放行共享Unity，不合并、不去WIP、不部署。
