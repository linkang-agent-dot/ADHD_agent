import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
for iid in (6108, 6109):
    label = f'{iid}_A'
    m = json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8'))
    other = 6109 if iid == 6108 else 6108
    head = m['head']
    base = m['diff_refs']['base_sha']
    report = f'''# !{iid} A 方案复审：X3NEW-4078 锁券

结论：**不可进实机补测，存在 1 项 P1 混版本误放风险；原冷启动复用 token 的 P1 已修复。**

- 审查时间：2026-11-24；head `{head}`；target `{m['target_branch']}`；base `{base}`。
- 用户口径：只评 A「宁可锁券不可误放」；不要求 B 持久支付阶段/握手。超过 20 秒关闭后继续锁券是已接受残留，未列阻断。
- 只读源码/运行报告目录内的轻量宿主；未改项目、提交或评论 MR。结论绑定以上 head。

## 阻断 P1：新预约仍接受旧客户端交平台后的 SDK 取消证明

**位置：**`server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs:149–155`，尤其新增 `prePayCancelEligible`/token 来源判断；`client/Assets/Scripts/CSSharedHotfix/Common/Utils/GiftCouponPackHotfixPolicy.cs:50–72`。

新建预约在服务端设 `prePayCancelEligible=true`（服务端文件第 101 行），只在 Prepare 复用时改 false。交给 SDK 时仅新版客户端删除本地 Fresh 集合（`GiftMeta.WebPay.cs:150–155`），服务端仍为 true。取消入口仍允许 `IAS_ERROR_PAYMENT_IS_CANCEL` 和 `missing_pay_token`；这两种证明直接返回 true，不受 20 秒限制。token 绑定创建 requestID 并不能识别客户端版本或是否已进入平台。

官方 base 客户端的 `GiftMeta.GiftCoupon.cs:83` 起 `CancelGiftCoupon` 直接发送请求，没有新版 Fresh 判断。其真实 `TgsHelper.Pay.cs:682–684` 会在 SDK 取消回调发送 `IAS_ERROR_PAYMENT_IS_CANCEL`。服务端这条链路没有新版客户端门禁；本补丁也未增加版本准入。旧客户端使用原来的 Guid requestID 即能从新服务端获得格式正确、可取消的新 token，无需伪造请求。

触发步骤（**旧官方客户端与 A 服务端并存**，且该新 token 尚未被 Prepare 复用）：

1. 只有 1 张券；购买 SKU A，新服务端创建 cp1 token T，eligible=true。
2. 旧客户端将 T 交给平台。SDK 回调取消时，旧版实际取消方法发送上述白名单证明。平台订单若随后才通知已付款，属于本案需保留预约的未知在途情形；原支付代码自身也注明 SDK 失败/取消可能实扣（新版 `GiftMeta.WebPay.cs:165–168`）。
3. 服务端接受取消，T.cancelled=true。探针在 preparedAt=1000、now=100000（相隔 99 秒）仍被接受，故不属于用户接受的「超 20 秒不释放」残留。
4. SKU B 此时可预占唯一的券。A 的晚到付款再次进入真实 `reservedForOthers` 校验（服务端第 237–240 行），因 B 占用而抛 `needs an available coupon`；可靠付款 inbox 被保留，A 不能正常发货。

**本轮证据：**[{label}_extra_checks/LegacyReviewCases_run.log]({label}_extra_checks/LegacyReviewCases_run.log)。探针实际编译各自官方 base 的 GiftCoupon/WebPay 两个文件，搭配新 head 的实际取消方法/晚到校验；旧源码留在 `{label}_extra_checks/official_base_client/`。模拟的是 SDK 取消回调及后续付款边界，未进行真实扣费，也不声称 SDK 每次取消都会实扣。

**处理建议：**A 策略在服务端也拒绝两类 SDK 结果证明，仅保留真正付款前的取消入口；或提供能排除所有旧客户端的强制新版 DLC 准入证据并验证在途会话。前者不需要引入 B 握手。若明确证明本部署不存在旧客户端并存，本项前提可被排除；当前 MR 的代码和已跑用例没有该证据。作者「旧客户端证明被拒绝」用例只测了**已经复用、eligible=false** 的 token，未覆盖此处 fresh=true 的组合。

## 已核未发现：原 P1 与新增持久保护

- **原 extra_probe 复跑：**保留原「SDK 已接收 T → 清 static 锁 → 新 Meta/同玩家 → 同 SKU Prepare → 20 秒内关窗 → B 抢券 → A 晚到」顺序，改变结果断言。新版两边均不再发送取消，服务端 eligible=false，B 被专用锁券错误阻止，实际 A 晚到校验通过；结算替身重复执行只记一次。日志 [{label}_extra_checks/ReviewCases_run.log]({label}_extra_checks/ReviewCases_run.log)。这证明模拟的旧反例消失，不等同真机进程重启/扣费验收。
- 两处复用（相同 requestID 第 53 行、同 SKU 新 requestID 第 73 行）都先 await 实际 `SaveReusedGiftCouponPackAsync`，再返回授权；helper 第 120–121 行先设 false 后全量持久化。失败不返回成功授权，内存 false 保守留券。
- Prepare、Cancel 与结算共享 `Player.GiftCouponPackGate`（服务端第 24、141、208–284 行）；复用资格更新在 gate 内，取消/落单不会交错读写。重复取消不重复修改终态，已 settled 不被取消。未发现这些新增分支引入双发或白嫖。
- bool 定义在原 `[BsonModel] GiftCouponPackPurchase` 的第 52 行，无 true 初始化；历史缺字段默认 false。旧数字 token 不会被当作新请求创建的 token。长度上界 56，小于读取端的 64；没有把 token 解析为原数字 ID 的新依赖。

## 作者新增 8 项是否覆盖

本 head 自带宿主各 **31/31** 通过（原 23 项 + 新 8 项），日志 [{label}_checks/run.log]({label}_checks/run.log)，源码 SHA 见同目录 manifest。

| 新增项 | 实际覆盖与边界 |
|---|---|
| 冷状态丢失 + 复用 + B 被阻 + A 晚到一次 | 编译真实客户端路由、实际复用 helper/取消/晚到 guard；SDK、Prepare 创建、奖励和数据库为替身 |
| 未提交旧 token 复用 | 确认保守锁住，不将未知推断成未付款 |
| 旧活窗口在复用后取消 | 实际服务端拒绝；**不覆盖 P1 的未复用 fresh token** |
| 同 requestID 重放 + 服务端重载 | 实际 helper 将 false 落到 JSON 替身快照，重载仍拒绝 |
| 历史缺字段 | 使用实际 model + JSON，默认 false；本轮另补实际 BSON |
| 清 Meta | Fresh 清空后不推断取消资格 |
| 复用存盘失败 | 实际 helper 传播异常且保守撤销内存资格；未注入真实 Mongo 故障 |
| token 来源/长度 | 拒绝错 requestID、旧数字、非法 GUID；不是付款证明或客户端版本认证 |

## BSON / AOT / 热更

额外用固定提交内的 **项目自带 MongoDB.Bson 3.4.7 包**，编译实际完整 model、BsonModel attribute，注册项目的 convention，执行 **5/5**：历史缺字段=false、父级 DB 字典往返保留 true、复用 false 省略后重读仍 false、DB-only 字典不下发客户端、旧 reader 忽略未知字段。[日志](6108_A_bson_checks/run.log)、[包与 DLL SHA](6108_A_bson_checks/evidence.json)。两 MR 的 model/policy 字节相同，BSON 补证共用一次。

项目启用 IgnoreIfDefault，但本案 `full:true` → EntityModule `ReplaceAsync` → Mongo `ReplaceOneAsync`，false 的省略会从完整文档中消掉旧 true，不是仅 `$set` 留下旧值。证据 `6108_A_context/server/ServerCommon/GameService.cs:49`、`Modules/Entity/EntityModule.Persistent.cs:654–656`、`Modules/DB/DBModuleBase.API.cs:275–294`。

没有新容器/泛型；原 `BsonAutoRegisterGen.cs:538–539` 已保活该 purchase 字典。model 经 `server/MakeLink.py:17` 属 **GameServer 主程序集**，新 Hotfix 直接访问新增字段，不能仅换旧主程序集之上的 Hotfix DLL。未做完整主程序集构建/旧主程序集加载/IL2CPP 真机；部署需匹配主程序集并按工程要求重启，随后实测存盘重载。这是部署/实机验证建议，不将未执行构建冒充已验证。

## 其他入口

| 入口 | 核验结果 |
|---|---|
| GP 仅 Web 选择窗、普通 Web/原生确认 | 作者真实 UI/路由宿主通过；未提交退出调用统一取消，新版交 SDK 前移除 Fresh |
| 无选择窗的原生直达 | 本轮实际路由补探针通过，SDK 后再取消不发请求 |
| quick Web | 本轮调用实际 quick helper/DoPlatformPay 补探针通过，旧选择窗回调不能再释放；完整 ReqBuyGift 上游走线另作静态核对 |
| 金砖不足回退、Ack 时原页已退 | 作者真实客户端方法覆盖；先确认现金才 Prepare，Ack 新来源 token 入 Fresh 后再检查 owner；复用旧 token 不入 Fresh |
| H5 仅 Web 编译分支 | 静态核对 `GiftMeta.WebPay.cs:36–56` 进入同一个 DoPlatformPay；31 项为 UNITY_EDITOR 宿主，没有声称跑过 WebGL 播放器 |
| SDK 失败/取消、Web 收银台关闭、Meta/断线恢复 | 新版进入 SDK 后拒发取消；客户端状态丢失/复用均保守留券。旧客户端例外见 P1 |

本轮额外原生/quick 日志：[{label}_extra_checks/RouteReviewCases_run.log]({label}_extra_checks/RouteReviewCases_run.log)。

## 建议与已接受残留

1. 未交平台但曾 Prepare 复用、清 Meta/重登或 SDK 缺 PayToken，也可能无法自动释放；缺失本地资格不能重建为「安全未付款」。这是 A 的体验代价，建议明确人工/补偿处置路径，不要求 B，也不作为阻断。未结算预约没有自动超时释放；20 秒是 pre-pay 证明接受窗口，不是券 TTL。
2. 发布清单需把主程序集新增字段、匹配 Hotfix/DLC、DB 重载与旧客户端准入一起验收；当前 31 项和新增 8 项不能替代这些部署边界。P1 处理后重点做真机「付款在途退出/冷启动 → 另一 SKU → 晚到发货」与真实 DB 重载。

## 两 MR 一致性与证据边界

与 !{other} A head 对比，**14/14 文件补丁新增/删除行相同**；**13/14 完整文件字节相同**。唯一完整文件差异 GiftMeta.cs 为继承基线的生日注册/累充页签刷新，均不在这两份补丁增删中。[比较记录](6108_A_6109_A_comparison.json)。

本轮共完成每 MR 作者 31 项、原补探针 4 项、原生/quick 2 项；另各复现 1 个混版本风险，共用实际 BSON 5 项。所有 SDK、奖励发放、Prepare 业务资格、数据库网络仍有替身边界；不把「边界结算一次」等同实服整笔支付幂等已验收。旧报告 `{iid}.md` 保留，原冷启动 P1 的状态仅在本 head 更新。最新证据/结论以本报告为准。
'''
    (root / (label + '.md')).write_text(report, encoding='utf-8')
    evidence = {'iid':iid, 'head':head, 'base':base, 'blocking':1, 'suggestions':2,
        'old_cold_start_risk_reproduces':False, 'official_base_client_fresh_sdk_cancel_risk_reproduces':True,
        'author_cases_passed':31, 'original_extra_cases_passed':4, 'extra_routes_passed':2,
        'report_sha256':hashlib.sha256((root / (label + '.md')).read_bytes()).hexdigest()}
    (root / (label + '_review_evidence.json')).write_text(json.dumps(evidence, indent=2), encoding='utf-8')
    print(label, 'report written; P1=1; old cold-state P1 closed for this head')
