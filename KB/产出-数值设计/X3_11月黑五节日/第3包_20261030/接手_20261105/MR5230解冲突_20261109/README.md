# !5230 解冲突与多倍券拆出：完成回执

leader关心：新提交是否已到远端、MR是否已无冲突、多倍券是否真正独立摘除，以及验收覆盖范围。

## 2026-11-09 15:59 后续界面分工（leader已指定）

Claude linkang-ed 在 `feature/bf-slot-ui-v5-20261109`（基于 `cb811c2e`）修改界面，MR目标为基座分支 `feature/bf-slot-v1-df-20261105`。本窗口不修改相关 `UISlotMachine*.cs`、Layout JSON、Builder、prefab，范围包含：累计奖励格数量表现参考福箱；币数条改X3通用进度条；抽奖按钮和倍率按钮参考福箱；BP额外页“等级771”显示适配。

本窗口继续负责配置TSV；如配置变动会影响上述显示或绑定，先报leader协调。本条仅登记归属，没有改代码、配置、共享Unity或新建MR。

16:02补充的ed独占清单：`UISlotMachine*.cs`、`Auto_UISlotMachine*.cs`、`SlotMachineGuiLayout.json`、`SlotMachinePrefabBuilder.cs`、`Prefab/SlotMachine/*`。本窗口一律不修改；确有需要时先报leader协调。

**源分支已推，MR无冲突，保持草稿未合。**

| 项目 | 当前结果 |
|---|---|
| MR | [!5230](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5230)，feature/bf-slot-v1-df-20261105 → dev_festival |
| 最终实际提交 | `cb811c2ed504731a20aeaf2cafba4d1725c9805c`，两父真实merge |
| 固定最新目标 | `c45d33f0dd744490d7cd854998bd5d1f0c66ba7a`，推前再次fetch仍相同 |
| 远端核验 | ls-remote精确SHA等于本地；PUSH-VERIFY ✅。目标dev_festival尚不含本提交 |
| MR回读 | merge_status=can_be_merged，has_conflicts=false |
| 草稿状态 | draft=true／work_in_progress=true；detailed_merge_status=draft_status是草稿闸，不是代码冲突 |
| 协议 | 官方生成2669，MD5 C177D7248A251C48802BF3B51D34B683 |
| 工作区 | clean；共享Unity不占用，未做beta/prod部署或MR合入 |

依据：[远端源分支与MR回读](远端源分支与MR核验.json)、[实际提交](最终实际提交.json)、[最终候选与父提交](最终候选.json)。旧在途合流先落为ba491b8cbc3bf11f101ccd73196c1c1afca8b0ce，再合c45；没有TSV cherry-pick、stash pop或整边覆盖。

## 验证结果

| 验证 | 结果与准确口径 |
|---|---|
| 完整本地导表 | ExportTable exit0，protoc/i18n/MD5三签名齐；输入为本人WT，输出外置D盘；未触发Jenkins |
| 服务端 | CenterServer.Hotfix、GameServer.Hotfix、MapServer.Hotfix三项编译0错 |
| 客户端 | 因目标更新4份Framework源码，重新编译Framework→LoopScrollRect.Runtime→GameMainLogic→Builder，全部0错，未使用旧Framework冒验 |
| 单测 | 28/28通过；旧44项中的16项券测试随独立功能移除，不能继续报44项 |
| 双向丢行 | 44表零非预期丢失。原始L1仅报明确撤除的ActvGiftCoupon规则表（仅3791，base和target均无） |
| 值级 | 原始L2仅2项Text col0打包key拆组；105587 key×16语有效值逐项三方核对0差异，两父key零丢 |
| 其余审计 | L3零串列、L4 Pack零撞号、目标未改行真变0；4份DK并集0同key冲突/0死链 |
| 独立守门 | 17/20客观项通过，3项来源/范围警告，新增block=0；实际提交与已验候选同树 |

详细：[导表/服务端/单测回执](最终后端与导表回执.json)、[客户端回执](最终客户端编译回执.json)、[TRX](tests/slot_without_coupon.trx)、[协议回执](撤券_协议生成回执.json)、[授权撤表与Text警告归因](最终审计_授权撤表与Text软警告归因.json)、[单key16语校验](Text全量单key16语三方意图校验.json)、[独立守门](独立守门_config.json)。

原始审计日志完整保留，不把预期授权删除伪写成工具原始exit0。旧合流L2的100652白名单与Item1230.ObtainID两项，也已按双方成员增删公式证明完整保留，见[机器复核](旧合流_L2两项语义融合_机器复核.json)。

## 多倍券拆除边界与决策

- 无超时GiftCouponGate及4处WaitAsync均属于3740券功能；老虎机运行模块零依赖，故按用户要求整体移出，未仅贴一个锁超时补丁。
- 已撤：准备/取消/支付/退款旁路、永久收据/热日志、SDK选券钩子、弹窗、Builder券入口与布局、配置C#、专属schema/规则表、5个网络消息及对应测试。gift字段16保留reserved防复用，团购字段15不动。
- 保留：老虎机主/每日/奖励表和整张兑换表；钓鱼及两类团购支付事务；3715无实际扣除不发退款邮件的新规则。**兑换行3791004是家具154002，绝不按券道具同号误删。**
- 停用券Item3791004、图标和23条文案仍作历史数据保留；没有可执行券功能，不能宣称所有关联数据资源都清空。
- 后续独立窗口从固定历史提交ba491b8c或[撤除原像](撤券原像/)追溯，重新设计限时/持久化与幂等性；不要复用已保留的wire15或reserved16。

[撤除分析](多倍券撤除_只读分析.md)、[执行记录](多倍券撤除_执行记录.md)、[22文件原像与SHA](多倍券撤除_执行清单.json)、[主线程schema/协议改动](撤券_主线程schema协议改动.json)。

## 界面与录屏：来源分开记

此前[9项实机与7段连续录像](../Unity实机_20261109/验收交接_20261109.md)已交leader，基于协议2655。本轮新标题迁现役UIGradient，是提交钩子发现的真实孤儿GUID修复；原金色端点、生产Rect和52号字保留，构造器也补同样清理。

[新标题原生渲染](标题资源原生渲染_v2/主标题_现役原生渐变.png)、[Unity属性读回](标题资源原生渲染_v2/Unity原生资源读回.json)、[还原回执](标题资源原生渲染_v2/回执.json)、[局部GUI台账](gui-guid-evidence.json)：缺脚本0，GUI finish/complete通过。此为**Edit原生资源近照，不是2669完整游戏流程验收**。未再次进入Play、未交换客户端DLL、未写共享C#；临时资产已回滚，共享状态/HEAD恢复。

## 尚未做与既有警告

1. 2669完整实机、真实BP/累充支付、3000/5000皮领取、正式到期回收、跨服榜结算、多分辨率/移动性能未验；旧录像不能替代这些。BP通用模板仍显示原始积分“等级771”，待适配。
2. 目标既有停用AO10072110（502、IsOn0）MailID空，与固定target逐字节相同，未在本单改值。
3. 推送全量i18n检查有历史软警告：29个不规范key、11处显式引用缺译文，均已证明在固定target原有，新增0；见[明细](推送时全量i18n软警告.json)与[逐项目标归因](推送全量i18n软警告_目标归因.json)。不可把静态硬拦0写成“全项目文案无遗留问题”。
4. [静态发布生效检查](发布生效检查.md)识别为**服务端部署 × 客户端DLC，同批发布**，不是仅热更。配置与资源合并后仍需正式导表/发布/活动部署；当前未执行这些操作。
5. 工具输出的TimeCycle=?、beta镜像提示和“老客户端照常登录”不是本轮后台/兼容性实测。五个老虎机AO按节日排期/部署执行；协议2669必须同版验证，不据默认校验开关推断跨版玩法兼容。

## 下一个接手人从哪里继续

先让leader验收本页、MR与原连续录像。通过后由发布owner按服务端部署、客户端DLC、导表及活动排期同批安排；当前MR保持Draft。补实机时以cb811c2e为新基点，重建本轮共享原像，禁止复用旧2655叠加脚本直接覆盖共享主仓。没有新增数值决策，不重新调整已定3000/5000门槛或返还率。

标题补验结束时已删除本窗临时资产并校验共享426状态与HEAD一致。后续共享Unity已被另一窗口接走，本窗没有再次探桥、改启动参数或抢占。当前使用者以共享owner登记为准，不能把较早的“本窗已释放”解读为“现在无人使用”。
