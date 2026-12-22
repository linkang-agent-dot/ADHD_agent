import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
for iid in (6108, 6109):
    label = f'{iid}_A2'
    m = json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8'))
    base = m['diff_refs']['base_sha']
    report = f'''# !{iid} 4078 A 第 2 轮复审

**结论：可进实机补测。** 本 head 无阻断 P1；上一轮混版本 P1 及更早冷启动复用 P1 均未再复现。

- 2026-11-24；head `{m['head']}`；target `{m['target_branch']}`；官方旧客户端取 base `{base}`。
- 这是指定 head 的代码结论。15:36 leader 告知作者正在合并目标分支解冲突；本轮查询两个 MR 均为 conflict，尚未取得新 head。合并后的代码须单独复审，不继承本结论。
- 用户已定 A：允许保守锁券，不做 B 阶段持久化/握手；超 20 秒关窗锁券不阻断。只读项目，无 MR 评论、提交或合并。

## 1. 原字节风险探针和 extra_probe

| 本轮执行 | 结果 | 证据 |
|---|---|---|
| 原 LegacyReviewCases + 旧 A 服务端 + 官方 base 客户端 | 红基线重新输出 OBSERVED，证明原探针仍可复现旧缺陷 | [{label}_extra_checks/LegacyReviewCases_red_run.log]({label}_extra_checks/LegacyReviewCases_red_run.log) |
| 同一个 LegacyReviewCases 原字节 + 新服务端 + 官方 base 客户端 | 在「服务器接受旧 SDK 取消」这一条风险断言处预期非零退出；无 OBSERVED | [{label}_extra_checks/LegacyReviewCases_run.log]({label}_extra_checks/LegacyReviewCases_run.log) |
| 上轮 ReviewCases / extra_probe 原字节 | 4 项通过：重复取消、已结算不取消、同进程保护、冷状态丢失后不再释放旧 token | [{label}_extra_checks/ReviewCases_run.log]({label}_extra_checks/ReviewCases_run.log) |
| 官方旧客户端混版本正向断言 | 8/8：两种 SDK proof 各 age=0/20000/99000ms 拒绝；pre-pay proof 20000ms 接受、20001ms 拒绝；B 不可抢券，A 原晚到 guard 通过 | [{label}_extra_checks/LegacyProtectionCases_run.log]({label}_extra_checks/LegacyProtectionCases_run.log) |
| 原生直达 / quick-Web 额外探针原字节 | 2 项通过，交平台后旧回调不再释放 | [{label}_extra_checks/RouteReviewCases_run.log]({label}_extra_checks/RouteReviewCases_run.log) |
| 作者原回归 | 本轮重新执行 31/31 | [{label}_checks/run.log]({label}_checks/run.log) |

字节证据：[本轮原文件/复跑文件 SHA、退出码、fixture/head 记录]({label}_extra_checks/evidence.json)。Legacy 原历史文件 SHA256 为 `285e6bcd97bbb68929901eaf02ef5ae7fae68b44b49e4337cbc60c38f7825d58`，实际编译副本 SHA 相同。作者提交的副本经 Git 变成 LF，与历史 CRLF 文件**文本相同、字节不同**；本轮使用历史原字节，未修改断言来转绿。

原 Legacy 的非零退出是指定风险断言不再成立的证据，不能单独称为测试全绿。正向 8 项补证了服务器确实拒绝请求、保留券、阻止另一 SKU，原晚到付款检查仍可通过。奖励/DB 提交及 SDK 回调为边界替身，没有真实扣款。作者自报的额外上游 29 项未在本窗口重跑，不计入本轮实测数。

## 2. 唯一取消路径与 20 秒窗口

`server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs:149–157`：新增精确 proof 判断先于 token 查询。只有 `PrePayAbortedCancelProof` 能继续；`IAS_ERROR_PAYMENT_IS_CANCEL`、`missing_pay_token` 即使仍被共享 `IsValidCancelProof` 识别，也在实际服务端入口直接返回，age 无法绕过。

继续执行还须满足：持久 `prePayCancelEligible=true`、token 绑定创建 requestID（第 153–154 行），以及 `CanAcceptCancelProof`（第 156 行）。共享 policy 第 64–66 行对这个唯一允许的 proof 要求 preparedAt>0、now>=preparedAt、差值<=20000ms。因此窗口在**所有实际可释放请求**上生效。正向混版本边界确认 20000 接受、20001 拒绝。

重复取消仍是终态幂等；已 settled 不改 cancelled。Prepare/Cancel/结算均持同一个玩家 gate。两处 Prepare 复用仍先持久化资格=false，再回授权（第 53、73、117–121 行）；本轮仅加严取消 proof，没有改变发奖、扣券或落单逻辑。

## 3. 官方旧客户端还有没有误放路径

**对指定官方 base 的正常调用链，未发现能释放已交 SDK 预约的剩余路径。**

- 旧 `GiftMeta.GiftCoupon.cs:207/283/290` 三处 pre-pay proof 分别是：Ack 后余额变化回退不足弹窗、Ack 到达时原页已退出、现金路由配置缺失。这些调用在把授权交 SDK 前发生，取消后直接返回或重新走 Prepare。
- 旧 `TgsHelper.Pay.cs:564/682–684` 在缺 pay token/SDK 取消时才发送两种 SDK proof，现在均被服务端拒绝。正常 Web/原生/quick 交 SDK 后的结果不能再释放。
- 旧客户端重复 Prepare、同请求重放、冷启动再点同 SKU，会在服务器把旧 token 的资格持久化为 false；之后即便旧活窗口发 pre-pay proof 也被拒绝。重复 Ack 的原客户端请求已移除，不会再次处理为新授权。
- 接管了取消链路的 Activity/Receipts/Refund/Outbox 相关源码也作了核对：未支付预约 revision=0 不可归档，活动结束不自动取消；正常结算/已付款退款处理不形成新的付款前释放入口。没有给 pending 添加 TTL。

判断范围为官方旧客户端与新服务端组合的代码调用，不将客户端字符串 proof 称为平台签名，也不宣称实现了 B 的服务端付款阶段证明。

## 4. BSON、历史默认值与主程序集兼容

本轮在新 master head 上重新编译实际 model + 项目固定自带 BSON 3.4.7，并运行 **5/5**：[运行日志](6108_A2_bson_checks/run.log)、[包/DLL/head SHA](6108_A2_bson_checks/evidence.json)。两边及上一轮 A 的 8 个相关输入文件逐字节相同：[绑定记录](6108_A2_bson_binding.json)。

1. 历史 BSON 缺 `prePayCancelEligible` → false，旧记录不获得取消资格。
2. 新预约 true 经真实父级 DB 字典序列化/反序列化仍为 true。
3. 复用设 false 后，在真实 IgnoreIfDefault convention 下省略字段，读回仍 false。
4. `couponPackPurchases` 标记 DB-only，不进入客户端序列化。
5. 项目 IgnoreExtraElements convention 允许旧 reader 读取未知新字段；回退可能丢弃资格，结果为保守锁券。

该 bool 位于 `[BsonModel]` 的已有 `GiftCouponPackPurchase`，无 true 初始化；未引入新容器/泛型。已有 BSON 泛型保活可复用。`SaveGiftCouponPackUntilDurableAsync(full:true)` 追到 EntityModule `ReplaceAsync`/Mongo `ReplaceOneAsync`；false 被省略时替换完整文档，旧 true 不会因单纯 `$set` 留下。

上轮实际 BSON 5 项已完成，本轮是新 head 的重跑，并非拿 JSON 测试当 BSON 验证。主程序集/Hotfix 匹配仍需部署确认：`server/MakeLink.py:17` 将 model 纳入 GameServer 主程序集，仅换旧主程序集之上的 Hotfix DLL不能增加字段。未运行完整主程序集构建、旧程序集加载、真实 Mongo 重启或 IL2CPP 真机。

## 5. 两 MR 一致性与建议

**17/17 个代码文件的补丁增删行完全相同；16/17 个完整文件字节相同。** 唯一完整文件差异仍为 GiftMeta.cs 基线已有生日注册/累充刷新，未进入本补丁。与上一轮 A 比，生产逻辑只有服务端取消入口新增精确 proof 限制。[一致性记录](6108_A2_comparison.json)。

非阻断建议保留两项：

1. 实机补测使用匹配的 GameServer 主程序集、Hotfix/DLC，验实际存盘重载和晚到付款完整发奖幂等；宿主的一次计数不替代整笔支付验收。
2. 按 A 口径记录锁券残留：SDK 缺 token/取消、超过 20 秒、未交平台但复用或丢客户端状态可能一直占券。20 秒是取消接受窗口，不是自动释放 TTL；后续正常结算或人工处理，不能为体验擅自恢复不确定预约的取消资格。

合并冲突后的新 head 出来后，须检查新增差异并复跑本轮关键探针；本报告保留指定 head 的结论，不据此标记未来提交已审。
'''
    (root / (label + '.md')).write_text(report, encoding='utf-8')
    evidence = {'iid':iid, 'head':m['head'], 'blocking':0, 'suggestions':2, 'verdict':'可进实机补测',
        'author_cases':31, 'original_extra':4, 'legacy_positive':8, 'route_extra':2,
        'original_legacy_case_risk_reproduces':False, 'bson_common_cases':5,
        'pending_merge_conflict_head':True,
        'report_sha256':hashlib.sha256((root / (label + '.md')).read_bytes()).hexdigest()}
    (root / (label + '_review_evidence.json')).write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
    print(label, '可进实机补测；P1=0；结论绑定指定head，待解冲突后复审')
