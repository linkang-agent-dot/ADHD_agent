# 钓鱼 Unity 对齐网页 · 接管入口

goal：正式客户端钓鱼大师的场景、主界面、三档存钱罐、结果及子界面能与当前网页逐模块并排验收，leader 通过后交连续干净实机录像。

- **当前共享环境已还原dev并登记交回e9：local/dev-20261112 @00a162717e2，唯一Unity39988正常32448登录。** 7548原快照路径零字节差异，原20WIP、原index及四份ProtoGen集合一致。日间UI与3h/1h榜单预览已验，当前[Draft MR !5566](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5566)源7e769316604e（37客户端文件+1Reward TSV），未自行合入。以[日间最终还原回执](reports/日间复看_最终还原回执_20261113.md)及[最终接管入口](收获卡框与收线锁态_20261113/接管入口.md)为准；!5516已合、!5532及下面06:37记录均为历史。

- leader：Claude linkang-64；执行会话：01a1d024-3462-7fc0-bbdc-7165948503c0。
- 独立稀疏 WT：`E:/x3p-wt-fishing-web-restore-20261112`，分支 `feature/fishing-web-restore-df-20261112`，仅提 df MR，不自己合。
- 网页真源：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/README.md` 与其 `revision-v2` 最新源码；网页另一窗口仍会更新，验收时重新记录指纹。
- 本轮分工：main_layout 仅 UIActivityFishGame 各 partial；piggy 仅 UIMonopolyPigBanck/UIFishPiggyBank；results 仅 UiFishingResult/UiFishGet/新增收获表现类；root 负责整合、其他子页核对、共享环境、实机和 MR。
- 历史交付状态（11-13 06:37；!5516后于09:52已合入，以下为当时回执）：原dev@00a162已完成还原并交回e9。7526原像/20WIP/原index+status/ProtoGen四份均一致；原三服新Success+banner、唯一Unity29472重编0错/协议2670+原MD5、32448正常登录已验。PlayerPrefs登录前7486项原像相等，登录后4新增11正常缓存变化单列。FINAL4片leader已通过；最终source-only单提交5f2a122（74文件，17导表产物已排除）已核远端hash。唯一[MR !5516](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5516)目标dev_festival，已close→reopen，机器人AI审查已完成无问题（仅diff，跳过37文件），未合并。不再动共享环境。
- GUI 账本：本目录 `gui-evidence.json`；排查与阶段报告：`reports/`。
- 共享环境切换审批：[切换与还原方案](reports/共享主仓切换方案_待leader批.md)。已按leader批准进入执行，批文见reports/leader批准_20261113_0141.md。

## 已定决策

保留既有 V7 场景，用户取消待机至咬钩新演出；已定短溶解仅覆盖咬钩至收线。网页演示领取记录与延时不移植，正式用 ACK/协议/支付。猪三档读服务端配置，不再硬编码单档 4903076。用语“传说鱼/普通鱼”。不改原图、原视频和玩法数值。

## 产物目录

`reports/main`、`reports/piggy`、`reports/results` 为各模块本轮排查/改动与未验项；`reports/` 顶层整合报告为当前状态。旧案子历史证据不能代替本轮源指纹和实机验证。

## 本轮审图与接管

- [11组并排](reports/并排_最终第二批/index.html)、[结果补充](reports/并排_结果补充/README.md)；leader05:06批文已批准结构并允许限时小修后录像，批文源在CodexDispatch/delivered/01a1d024...050612。
- [模块决策](_决策记录_按模块.md)、[换皮清单](_换皮清单.md)、[MR准备](reports/MR准备_464722bf.md)。
- 新增QA32661用于59→60现场礼包绑定与本地正式发货录像；qa-piggy-rec.json仅存私有临时目录，不发布UDID。

- [还原回执](reports/逐字节还原回执_20261113.md) · [FINAL录像](reports/FINAL录屏清单.md) · [leader最终验收](reports/leader最终验收与MR范围_20261113_0558.md)。

- [最终提交与MR回执](reports/最终提交与MR回执_20261113.md)。

- 收工独立验收：7/7通过，无阻断项；[JSON及人工边界](reports/最终独立验收_20261113.json)。已向leader回报，MR保持未合并。


## 2026-11-13 日间复看（当前状态）

最新入口：[日间最终还原回执](reports/日间复看_最终还原回执_20261113.md)。UI23状态和真实手竿连续片已验；e9交窗后已受控套缓存，世界榜原生预览与横拖确认3h主规格、1h零头。加速配置在!5566中保留，鲸鱼奖项不改；未验服务端榜单结算。原dev及正常32448登录已验证，owner登记交回e9，Codex后续仅离线维护MR，禁止重跑restore。
