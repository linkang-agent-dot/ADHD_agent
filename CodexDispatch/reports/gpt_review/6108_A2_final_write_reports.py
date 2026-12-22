import hashlib
import json
from pathlib import Path

root=Path(__file__).parent
for iid in (6108,6109):
    label=f'{iid}_A2_final'
    m=json.loads((root/(label+'_snapshot.json')).read_text(encoding='utf-8'))
    merge=json.loads((root/(label+'_merge_evidence.json')).read_text(encoding='utf-8'))
    target=m['diff_refs']['base_sha']
    text=f'''# !{iid} 4078 A2 最终复审（解冲突后）

**结论：可进实机补测。** 本 head 未发现阻断 P1；原冷启动复用、旧客户端 SDK 结果误放两条风险均未再复现。

- 2026-11-24；最终 head `{m['head']}`；target `{m['target_branch']}`；合入目标 `{target}`。
- merge parents：`{merge['parents'][0]}`、`{merge['parents'][1]}`。GitLab 本轮回读为 mergeable；收口回执会再次核 head。
- 本报告取代同名文件的冲突前结论。旧报告保留在 [{iid}_A2_before_merge.md]({iid}_A2_before_merge.md)，旧 head `{merge['prior_review_head']}` 的历史证据未覆盖。
- 用户采用 A：宁可锁券，不做 B 阶段持久化/握手。只读源码与报告目录内回归；未改项目、评论 MR、合并、部署或操作共享 Unity。

## 1. merge 碰到了哪些支付路径

已读 MR 描述中的冲突说明，并对照 Git 三组差异：上轮 head→最终 head、最终 merge 的第一父提交→最终 head、当前 target→最终 head。[合并取证]({label}_merge_evidence.json)、[相对上轮支付路径差异]({label}_since_review.diff)、[相对最新 target 差异]({label}_over_upstream.diff)。

| 路径 | 上游变化及本轮核验 |
|---|---|
| `UITokenPayWebSelect.cs` | 上游 !6112 恢复 GP 原生/Web 双选项、1120 高度及记住上次选择。第 74/88 行保留该业务变化；A 的捕获取消回调、owner guard、Hide/Destroy/替换窗口一次性取消、确认后清回调仍在（83、90–91、118–140、166–175 行）。旧「GP 仅 Web」断言不再适用；当前两选项关闭测试通过。 |
| `GiftMeta.CouponPack.cs` / policy | 上游 d3580a395b5 刷新复用预约 preparedAt，并用活动结束+1h判断是否仍占券。两处刷新后都 await A helper（61–62、87–88 行），helper仍先置持久资格=false再存盘（132–136 行），之后才 Ack；不是恢复可取消资格。 |
| 付款后无法结算 | 上游新增 PaidUnsettled 持久转人工：额度冲突、无券、旧订单冲突不再无限重试。未改变 A 的付款前 proof 过滤；本轮核对实际晚到 guard 与无冲突/有冲突分支，见下文。 |
| `PayMeta.cs` | 上游调整 Web 门控：双端常规等级/注册天数限制，国际 GP 有金砖余额时可豁免该门槛。最终增量 merge 在支付路径仅带入这一项（两线均12增4删）；没有改 A 取消资格。第382–385行固定券包仍进入专用付款结算。 |
| 本地购买/活动礼包 | master 上游引入 ResolveBuyReqCfgID，统一成就档/全买/链包路由；活动绑定周期补建也有变化。固定券包仍由 OnBuyGiftReq 的券包/授权条件优先路由，实际本地结算仍检查金砖模式、余额/购买资格（券包文件第300行）。这些服务端上游文件相对当前 target 无本 MR 额外改动。 |

客户端 `GiftMeta.GiftCoupon.cs`、`GiftMeta.WebPay.cs` 相对冲突前 A2 **字节未变**：本 Meta 新 token 才入 Fresh 集合，交 SDK 前移除；各现金/Web/quick 入口共用该判断。model 新 bool 也未变。未发现 merge 冲掉 A 的逻辑。

## 2. 单一取消 proof 与刷新时间的配合

实际服务端 `GiftMeta.CouponPack.cs:165–171` 仍只接受 `PrePayAbortedCancelProof`，再检查持久资格、token 创建请求绑定以及 preparedAt→now 的20秒窗口。两类 SDK 结果 proof 在查询 token 前直接拒绝；共享 IsValidCancelProof 仍认识它们，不等于服务器放行。

上游刷新 preparedAt 后，复用预约的资格已在同一 gate 内持久撤销；即使时间重新落入20秒也不能取消。新增上游组合用例在31000ms刷新后，实跑服务端取消方法，确认请求被拒、B仍返回1010064。旧客户端 SDK proof在0/20000/99000ms均被拒；付款前 proof在20000ms接受、20001ms拒绝。

Prepare/Cancel/结算共享玩家 gate；重复取消、已结算后取消及冷状态丢失的原探针通过。Prepare 余额放宽仍只在准备资格方法，实际付款/本地结算校验没有随 merge 放宽。

## 3. 原 Legacy / extra_probe 本轮新鲜证据

| 执行 | 结果/证据 |
|---|---|
| 当前宿主回归 | **34/34**，原31项加3个上游组合场景；[run.log]({label}_checks/run.log) |
| 历史 LegacyReviewCases 原字节，旧 A 红基线 | 重新复现 OBSERVED；[红基线日志]({label}_extra_checks/LegacyReviewCases_red_run.log) |
| 同一 Legacy 原字节，最终 head | 在「服务器接受旧SDK取消」风险断言处预期非0退出，无 OBSERVED；[新head日志]({label}_extra_checks/LegacyReviewCases_run.log) |
| 历史 ReviewCases / extra_probe 原字节 | **4项通过**，冷进程状态丢失后券保留、B不可抢、实际晚到guard通过；[日志]({label}_extra_checks/ReviewCases_run.log) |
| 混版本正向 | **8/8**，旧客户端真实取消方法发送，新服务器拒绝SDK proof，A晚到通过；[日志]({label}_extra_checks/LegacyProtectionCases_run.log) |
| 原生直达/quick-Web | **2项通过**；[日志]({label}_extra_checks/RouteReviewCases_run.log) |

[原字节 SHA/退出码/fixture绑定]({label}_extra_checks/evidence.json)；[当前生产源码及宿主 SHA]({label}_checks/manifest.json)。Legacy 原文件 SHA=`285e6bcd97bbb68929901eaf02ef5ae7fae68b44b49e4337cbc60c38f7825d58`。作者入库副本仅经 Git 归一换行，本轮仍编译历史原字节，未改风险断言。预期非0本身不是全绿证明，另由正向8项确认预约保留。

混版本复跑使用**当前 target 的官方客户端**；更早官方 base 的组合已有冲突前 A2 证据，客户端新旧入口判断未发生 A 保护回退。

## 4. 上游宽限期与 PaidUnsettled 的实际含义

当前版本不再是旧 A2 的「未付款永远计入预约」。`GiftCouponPackHotfixPolicy.cs:19–29`：只要未取消/未结算且 now < activityEndTime+1h，才计入预占；**正好达到活动结束+1h就不再计数**。这按活动结束时间计算，与20秒 pre-pay proof窗口是两件事。

`GiftMeta.CouponPack.cs:281–299` 对已失去预约保护的晚到订单重新检查其他预约与库存：有空闲券且无同SKU冲突可以继续结算；否则转 PaidUnsettled，不扣另一预约的券、不发奖。34项中两种宽限期后场景均通过：有冲突转人工且库存不减，无冲突晚到边界结算一次。

实际持久接管代码为 `GiftMeta.CouponPack.PaidUnsettled.cs:29–55`：先插入以玩家+orderKey为ID的记录，成功/已存在才返回；DB错误抛出保留原重试。结算入口第239行先识别已接管订单。此路径及价格校验从上游原样带入，本 MR 相对当前 target未改这些方法；本轮宿主的人工接管DB是替身，不把列表计数等同真库验收。该上游行为不是本 MR 新增 B 或自行决定释放策略，也没有自动发货/退款承诺。

## 5. 两 MR 一致性、BSON及实机建议

**18/18 个代码文件的补丁增删行完全相同；17/18 个完整文件字节相同。** 唯一完整文件差异仍是客户端 GiftMeta.cs 基线生日注册/累充页签刷新，不属于本补丁。[比较记录](6108_A2_final_comparison.json)。券包服务端、policy、客户端券流程、WebPay、选择窗、QA源码都一致。

在最终 master head 上再次编译实际 model＋固定的项目 BSON3.4.7，**5/5通过**：[日志](6108_A2_final_bson_checks/run.log)、[head/包/DLL SHA](6108_A2_final_bson_checks/evidence.json)。两 MR、旧 A 的8个相关model/序列化/完整存盘输入字节相同：[绑定](6108_A2_final_bson_binding.json)。历史缺bool默认false，true往返可保存，复用false省略后仍读false；DB-only不下发客户端，完整Replace不会留下旧true。主程序集/Hotfix配套部署要求不变。

无阻断；保留两项实机验收建议：

1. 用匹配 GameServer 主程序集、Hotfix/DLC，补真实Mongo重载、冷启动、SDK/收银台退出与晚到付款完整发奖幂等；本窗口仅重跑轻量宿主，未重做作者自报的完整主程序集/客户端构建及29/11项上游测试。
2. 补活动结束+1h边界和真库人工接管：有券无冲突正常结算、有冲突不扣券且产生持久记录、DB写入失败仍可重试。不能把锁券解除视为已查单，也不能承诺自动退款。20秒后的保守锁券残留仍按用户A口径处理。

本轮结论仅绑定开头最终 head；新证据统一位于 `{label}_*`，冲突前产物保留历史。
'''
    report=root/f'{iid}_A2.md'
    report.write_text(text,encoding='utf-8')
    ev={'iid':iid,'head':m['head'],'blocking':0,'suggestions':2,'verdict':'可进实机补测',
        'report_file':report.name,'author_cases':34,'original_extra':4,'legacy_positive':8,'route_extra':2,
        'bson_common_cases':5,'pending_merge_conflict_head':False,
        'verification_summary':'34/34、原probe4项、混版本8/8、路由2项、共用实际BSON5项通过；原Legacy旧A红基线复现/最终head精确风险断言预期失败无OBSERVED。',
        'closing_note':'解冲突最终复审收口；上游双选项/门控、刷新+宽限期/转人工均保留，A保护未冲掉。只读，未操作项目/MR/Unity。',
        'report_sha256':hashlib.sha256(report.read_bytes()).hexdigest()}
    (root/(label+'_review_evidence.json')).write_text(json.dumps(ev,ensure_ascii=False,indent=2),encoding='utf-8')
    print(report.name,m['head'],'P1=0 可进实机补测')
