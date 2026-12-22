# M4 基础接线与现金罐缺口

接手者关心：配置可引用什么、源码哪些已接上、哪些还不能验收或上线。**M4仍在推进，现金罐和产品运行验收尚未完成；M3也未拿到原生截图。** 11-25 基础接线时 Unity 由转盘 R6 使用，11-26 接管遵守不进 Unity、不动共享主仓的派单范围。

## 11-26 接管状态

- **!6206 审查成立，修复已推并核验。** 从 `c3e9cd4cf2f` 复现持续 Retry 后玩家 Gate 不释放。`fb2892ad50380e07c92f3350b0cb1a4e819d7bde` 把每次显式保存限制为 3 次尝试，耗尽抛 `TimeoutException`，既不确认成功也不撤销内存回执，由既有 `finally` 释放 Gate。客户端仍可按原超时流程重发相同请求，存储恢复后不重新扣骰、发奖或执行规则。旧版回归在 2 秒监控点失败，新版 8 组 62 断言通过，build/run exit 0。远端分支和 `refs/merge-requests/6206/head` 均回读为同 SHA。真实 Mongo、单次存储调用永不返回、运行时资产通知未在本轮验证。
- **现金罐继续开发，但仍不可上架。** 同一 D 盘 worktree 中本地新增 `MonsterMonopolyBankCashPrepareService` 及 3 组测试，保留在未提交工作区，未进入 !6206。Prepare 与投骰共用玩家门，以玩家/活动期次/档位/购买窗限制预留，保存成功才返回 token，相同请求补存同一凭证。累计 11 组 84 断言通过，其中现金部分是测试账本，不是生产 BSON/实际订单。生产 Host、消息协议、SDK/Web、可靠发货和真实订单联验仍未接。既有 cash 禁用开关不变。
- 复跑入口为 `server/Tests/MonsterMonopoly/ProgressIntegration/run.ps1`。旧红、新绿回执和源码快照在 `D:/CodexEvidence/MonsterMonopoly_20261125/M4_Retry6206_20261126/{red,green}`，现金核心在 `D:/CodexEvidence/MonsterMonopoly_20261125/M4_CashPrepare_20261126/prepare-core`。只使用自有 worktree，未进入 Unity、未写共享主仓、未部署或合并。

## 已写入的产品代码

| 模块 | 行为与入口 | 边界 |
|---|---|---|
| 累计伤害档位 | 新OtherReward表/主表组引用，成功命令同事务写finishSubItems，type510 Condition接公共领奖；总完成看本组finished且received | 不等于BOSS四段自动奖；真实多档领取和期末补发仍需运行联验 |
| 累计击杀礼包 | UnlockType5、TriggerType14+AO.ID、精确本期startTime；新建与已有同一期重登均追补 | 不用Voyage的3，不新增通用TaskType；真实Gift通知仍未实机 |
| 榜分 | RankScoreType可选伤害/击杀/动作数，持久确认后向主RankID提交绝对累计值 | 默认0禁用；业务榜口径未拍板，不把测试排名当生产榜 |
| 银行非现金底座 | 独立计数/已购集/UTC窗；gift.activityId隔离，本地购买与Roll共用玩家门、journal/消息batch/保存确认；非510 owner旁路 | 不接管disabled占位引用的Voyage包；未做产品端口购买/重登运行验收 |
| 银行现金 | Reader/创建与本地预检不允许现金罐启用，保留Mode0 | 真机/Web绕BuyGiftReq，付款前持久授权token和订单兑现尚未实现，不能宣称现金支持 |
| 状态/重试 | State追加tag17～20；Coordinator按协议codec深拷贝，银行快照带lastRequestId | 不增加投骰、不重扣；深拷贝红绿已测，后续实际网络仍需联验 |

配置实际字段见[v0.5](../M4_配置字段协议_v0.5.md)。此前[v0.4七问](../M2_配置字段协议.md)保留为当时的现状澄清，不再把其“M4未实现”段落当最新代码状态。配置线138行未被本窗修改。

## 验证分层

本轮官方ExportTable、GenCSharp、copy_numeric与协议生成均exit0。导表会所/纪念卡资源存在既有稀疏资源缺失跳过警告，不能算DK闭包通过。主表十列追加末尾，旧22列保持顺序，全部占位开关仍0；MD5清单只更新本轮两张表条目，不夹带其它生成表差异。

最终分项结果：进度策略12/435、真实成就policy9/125、银行/配置17/232、真实CommandService测试端口7/53、客户端session13/124，合计58组969断言；核心规则回归9/671，总计67组1640断言，build/run均exit0。[最终机器摘要](verification.json)与evidence目录保存回执，完整DLL及日志留D盘。

- CommandService测试资产为testAssetLedger、完成集合为testFinishSet，不冒充StorageMeta与finishSubItems产品运行。
- 银行测试直接链接实际BankPolicy/ConfigReader，成就测试直接链接实际Gift policy；不执行支付SDK/原生通知。
- ClientState测试显式链接真实helper源码和整包新DTO，重复定义只将已核的CS0436降为可见警告，未NoWarn/未关分析器，其它警告仍按错误处理。
- 旧Coordinator在同一新DTO下精准红测于新字段复制断言；当前codec复制绿测通过。红绿源差异和命令记录留D盘。
- 最终全客户端7795源csc exit0/0错，冻结树cc698b990f49cc110ad99f9261fb0a6b76d6eded与提交客户端.cs无差异；完整Hotfix和常驻服务端build exit0/0错、137警告。

## 独立复核与实际修正

代码只读复核指出并由主线亲验修正四条框架契约：全部伤害档达标后先领一档不能锁其它档；银行推送不能省请求水位；同窗同包不能跨activityId串记；disabled配置不能全局拦现役包。另确认真机/Web现金与Editor模拟路径不同，现金仍为启用前阻断。复核仅源码，未冒称运行通过；完整回执另存。

## 现金罐要决策的范围

详见[现金授权方案](银行现金授权_方案.md)：继续按已授权范围开发现金罐，参考转盘冻结提交90eb9c9ae4fb19e8896a06289156bed1d4e6d9bb的SDK前Prepare、持久token和受控结算，替换银行资格与UTC窗口记账，使用独立token避免转盘路由抢单。是否首期启用、每日复购及生产值仍交用户/数值线。**本轮提交尚未实现现金授权，不上线现金SKU，不在付款后按当前门槛直接拒货。**

其它待定：排行榜口径、罐每日复购、返场卡97/98总量及满级替代。主程序/Hotfix/DLC仍需M6成套评估；Draft !6206只审不合，不部署beta/iGame。

## 当前产物

源码位于D:/X3Worktrees/monster-monopoly-df-20261125，功能分支feature/monster-monopoly-df-20261125，提交c3e9cd4cf2f4d191c4e67ccd3a5922b48900e7b9（正常hooks）。完整DLL/源快照/日志位于D:/CodexEvidence/MonsterMonopoly_20261125/M4/。KB仅保留13903字节分项回执及摘要，未清理旧证据。PUSH-VERIFY自动定位失败后，手动ls-remote确认远端同SHA且origin差集为空；[MR回读](evidence/mr-receipt.json)确认!6206同SHA、Draft=true、自动合并=false，只审不合。
