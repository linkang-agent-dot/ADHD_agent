⚠ 未经 leader/用户确认禁止合并

目标 master；本轮追加 9dd055b814d33999967a76c1cebd7412d788951d，父 48e70bc0f329f2e88e74156154105c3a940dbfc7；保留同一源分支与历史，无强推。

## A 保守止血：包含旧客户端 SDK 结果拒绝（11-24 11:02）

修复两条已付款晚到风险：冷启动丢本地锁后复用token再关窗；旧官方客户端与新服并存时，新建未复用token已交SDK，旧端发送SDK取消仍被服务端接受。保持A“宁可锁券不可误放”，不做B、握手、强制DLC门禁或TTL。

本轮生产代码仅收紧服务端 OnCancelGiftCouponReq 入口：只允许 client_aborted_before_pay（PrePayAbortedCancelProof），再检查 prePayCancelEligible、创建请求token格式和preparedAt起20秒。IAS_ERROR_PAYMENT_IS_CANCEL、missing_pay_token等SDK结果proof不论新旧端、token是否新建、是否超过20秒，一律拒绝；错误码沿用现有参数错误。共享历史proof识别/时间helper保持原定义，但不能单凭helper判服务端接受：实际入口先做此单一proof过滤。因此所有可释放请求均经过20秒窗口。

## 完整 MR 的改动

- token沿用现有字符串字段，cp1:requestID:唯一ID，最长56≤64；本Meta匹配当前Prepare的token才登记未交支付入口资格。调用SdkBuyProduct前及Meta清理时撤销；冷状态丢失、恢复、复用、未知来源不发取消。
- 服务端预约模型新增持久bool prePayCancelEligible；历史缺字段=false，新格式创建=true，两处Prepare复用先持久false再回Ack。旧端即便发复用token取消，服务端仍拒绝。本轮再堵住旧端对尚未复用新token发送SDK proof的路径。
- 20秒是付款前proof接受窗口，不是TTL。新建未交SDK时选择窗关闭/隐藏/销毁/复用、原券页退出、4075 Ack时原页已退保留；实际付款券/余额/限购、冻结快照、终态及晚到结算检查不放宽。
- 保留Yuanchao Yao的CheckCanPrepareGiftCoupon、akedia的4075/专用1010064及0b6e718窗口语义；GP仅Web实际依赖!6102。本轮未改UI、协议、配置或客户端源码。
- 上一轮GiftCouponPackPrepareGuardStructureTest仅将ReqBuyGift精确调用串从3参数改为透传request.canContinue的4参数；本次SDK入口修复未再改该守护断言，29项原样重跑。作者知情由leader转达，未使用@。

## 本轮验证

每线：原31/31回归、上游29/29、另8/8混版本正向检查均通过。唯一生产改动为Hotfix服务端入口；本轮Hotfix编译0错/135告警，引用A初版已经匹配构建的主程序集。客户端相对上轮0错csc的源码完全未变，源字节/提交关系已核，不把未重新编译的客户端说成本轮新编译。

GPT原 LegacyReviewCases.cs 保持原字节：搭配官方base旧客户端两份完整生产GiftCoupon/WebPay源码和A初版服务端，红基线两线复现风险；搭配修复后的生产服务端方法，原风险探针在“服务端接受SDK取消”的断言处预期非0退出，且没有OBSERVED风险输出。该原始非0不是“测试绿”：驱动必须严格识别这个断言，再运行正向8项，整体exit0才通过。

正向8项：两类SDK proof在age0/20000/99000（now=100000）均拒绝；B仍1010064、无法获得预约；A原样晚到券guard通过、边界结算重复仍只扣一券/发一次。真实旧客户端确实发送请求，不走新版Fresh本地拦截。另验证prepay proof在20000接受、20001拒绝。

范围：真实客户端方法、完整服务端Cancel/复用保存helper、实际model及原样晚到检查参与；Prepare业务资格/快照、SDK、数据库、扣券发奖提交是明确替身。JSON恢复不是Mongo重启，边界发货一次不代表实服整笔支付已验。原31与29断言未为本轮兼容修复删改。

GPT正式A复审6108_A.md/6109_A.md已读；其P1针对父提交，本次按建议1补入口，等待leader派GPT对新head复审。该报告额外BSON5项属于GPT补证，不冒称本窗口/本轮重跑。

## 生效与已知残留

完整A仍需匹配的新GameServer主程序集＋Hotfix部署重启；新增模型字段不能仅向旧主程序集推Hotfix。客户端本MR均GameMainLogic热更代码，可发DLC，无本MR强制整包项；就11:02这次增量而言仅改服务端Hotfix，若先前A主程序集已部署则可按配套版本做Hotfix更新，本窗口没有执行过部署。

本修复下，新服对旧官方客户端的SDK结果proof和复用token取消均拒绝；不以强制DLC门禁来排除旧端。建议同窗先配套服、后DLC，客户端DLC仍负责新版客户端资格/选择窗退出行为。协议字段/消息号不变。

已知残留：SDK取消/支付失败/缺PayToken后券仍可能锁住；超20秒、旧/复用/来源未知、丢包/丢Ack/崩溃均可能残留。用户接受A的保守取舍，不宣称所有锁券消失；B/TTL/支付查单释放未实现。真实Android、收银台、SDK扣款与晚到回调交QA。

## 证据与门禁

当前证据：D:/CodexWork/X3NEW-4078_20261123/official_lock_2043/conservative_A_1124/legacy_guard_1102/README.md
31/29/Hotfix/混版本：同目录 master/ 与 dev/；原样红基线 red-master/、red-dev/；原文绑定 original-probe-binding.json。
上一轮127秒仅Web片和88秒双选项片为历史，不证明本轮SDK/混版本修复。共享Unity未放行，本轮没有桥/叠主仓/实机/部署/热更/iGame操作。

保持单一WIP:、API draft=false按用户选择，首行禁止合并；下一步leader派GPT复审，无阻断后另行放行Unity，不合并。
