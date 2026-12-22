# 钓鱼大师网页 · 唯一接手入口

> **当前范围：只展示钓鱼大师。** 已隐藏兑换／战令／每日补给／拼图入口，代码素材保留；[收窄版交付、154项验证和新干净录屏](reports/master-only/收窄交付.md)。大师内排行、礼包、目标、鱼篓、猪、结算保留，天气修复和批准结算保持。

> **最新实机对齐盘点未通过整体还原结论。** 大师内排行、礼包、目标刷新等仍有13项已核差异；隐藏活动不再计入；旧104项仅网页实现范围。具体已交付不等于全部实机一致；按[只读差异详表](reports/master-only/大师范围差异.md)重新排优先级，原3–5小时总收尾估算已撤回。

**当前整体网页为评审版；其中咬钩→收线的约0.17秒短溶解，已于2026-11-12 11:30由用户定稿。** 保留X3摆钩、待机/咬钩/收线/提竿拉线四段视频、真实稀有度演出与顶部GM。短溶解作为正式选定做法，不再列为未达标；整体其他美术的评审状态不由此扩大。

打开 [index.html](index.html)。图片、字体、视频全部内嵌，单文件可转发。当前收线为leader指定V7c原片（24fps/57帧/2.375秒），详见[本轮V7c交接与标注录像](reports/v7c-swap/交接报告.md)。此前实现与审查保留在[上一轮报告](reports/fidelity-v4/实现与验收.md)。

最新鱼篓修正：[改前/改后与连续录像、Unity照抄参数](reports/basket-grounding/交接报告.md)。鱼篓随背景、接触横木板，容器放大1.3倍，篮口/飞鱼/+N/弹跳共锚点。

最新储蓄罐修正：[正式A来源、入口/弹窗并排对比、客户端粉河豚核对与Claude复核](reports/piggy-audit/问题说明与交接.md)。入口用既有木金底托和名称，弹窗补正式底座，未生新图。

当前提竿为正式 **AminaSternCatchV7d（无视频鱼）**：35帧/1.458秒，第26帧从量得线头(755,392)出本竿图鉴鱼，沿连续弧线落篓，片尾不再叠加溶解。[普通2＋传说1干净连续录屏、切换时间与接入参数](reports/catch-v7d/接入与干净录屏交接.md)。NoFishPrefix12占位和含银鱼V7c出鱼段均为历史。

**用户已确认且已接入的收获结算**：[普通/传奇/条件NEW真实流程、104项验证与干净录屏时间](reports/reward-runtime-v1/接入与录屏交接.md)。背景暂停、卡片归档飞向鱼篓、奖励数量绑定实际结果；静态after.png为用户批准参考。

## 当前目录与状态

| 文件 | 用途 |
|---|---|
| index.html | 当前正式无鱼拉线V7d单文件交付；37,464,992字节 |
| revision-v2/native.js、native.css、reward.js、reward_modules.py、app_v2.html、build_v2.py | 当前唯一活跃源码；目录名沿用历史 |
| revision-v2/motion-approved.json | h1_c短溶解、收线V7c、正式无鱼拉线V7d原片绑定 |
| reports/master-only/ | 当前仅大师范围，154项验证＋新干净三竿＋大师内13项差异 |
| reports/legend-weather-fix/ | 上一轮天气专项，历史录像仍含旧五活动页签 |
| reports/reward-runtime-v1/ | 结算初次接入历史，已由新天气版刷新证据 |
| reports/reward-static-v1/ | 用户已确认的after.png/NEW静态来源；旧静态验收指纹仅属当时版本 |
| reports/catch-v7d/ | 当前正式无鱼拉线、实际量点、连续弧线、三竿干净录像及48项验证 |
| reports/catch-no-fish/ | 历史NoFishPrefix12占位，已由正式V7d替代 |
| reports/catch-v7c/ | 历史含银鱼出水版，已被13:50无视频鱼要求替代 |
| reports/rod-lift-slot/ | 历史缺口取证/接口预留，已由catch-v7c真实素材接入替代 |
| reports/piggy-audit/ | 储蓄罐入口/弹窗前后对比、A资源/客户端核对、手机/状态验收 |
| reports/basket-grounding/ | 鱼篓落板、同帧对比、连续入篓、坐标JSON、Claude复核及指纹 |
| reports/v7c-swap/ | V7c绑定、此前连续四竿、溶解时间点与原件SHA |
| reports/fidelity-v4/ | 上一轮完整52项GM及31项业务验证、Claude三审整改与历史指纹 |
| claude-review/review-v4-final.md | 真实Claude第三次复核：旧P1闭环，无新P0/P1；不是用户美术定稿 |
| reports/performance-v3/ | 上一轮纯技术优化历史，不代表当前视频版 |
| revision-v2/index-v2.html、旧qa及UNITY_HANDOFF.md | 历史候选/行为映射；最新视频和GM口径以本入口为准 |
| app_source.html、根build.py、revision-v2/v1-rejected* | 被否定V1历史，保留复盘，不能重建当前页 |

重建：`python -X utf8 revision-v2/build_v2.py --only-delivery`。本地键沿用 `x3-fishing-runtime-look-v2`，顶部GM可重置。所有交易为本地演示。

## 按模块的决策

- 用户确认保留X3摆钩，复制竞品的连贯性和演出，不改圆环连点。
- 视频采用已确认V7待机、原制作方h1_c、leader指定V7c原片。h2生成被拒后停止，未重复烧生成；用户已定稿保留4帧约0.17秒短溶解，不再生成真实过渡动作；c6游戏用咬钩V7c交付后经leader转交替换。沿用原制作方全帧目标对齐，不另改人物比例，不接被否掉V7b。
- 鱼在抛竿前确定，同一真实批次驱动稀有度、海螺、目标、积分、奖励。最高稀有度鱼做奖励主图，数量与实际批次一致。
- 先预解码，切换前就绪；hook/reel离开后隐藏归零，下一次等待seek完成。至少连续六竿自验。提鱼入篓保持背景活动。
- UI复用现役完整模块和原生字体。GM在原生游戏安全区之外，手机全部按钮换行；演示走真实本地结算，设置结束/刷新后恢复。
- 游戏画面不是设计草图；功能通过不能代替用户视觉定稿。真实Claude两次发现P1后整改，第三次只读复核已闭环。

## 换皮与Unity迁移

保留：状态机、pendingCatch真实ID、余额/积分分账、首次/目标/里程碑幂等、单批×1/5/10、视频首帧与多竿归零。替换：完整UI模块、四段同构图视频、鱼图、鱼配置、主题文案。原生视频已带人物/竿/水花，不重复叠角色或水花。

Unity将本地存档、模拟交易、顺序掉落替换为服务端状态/回执/真实掉落；四段视频采用正式动画回调。GM不进玩家包。未修改共享Unity或客户端代码。

## 仍需对齐的观感

抛竿只有待机与落点反馈；提竿段已补正式无鱼V7d；待机切咬钩仍为硬切。源视频24fps，不能用UI的60Hz rAF指标宣称角色60fps。此前v4曾有约67ms峰值，历史性能对比见fidelity-v4；本轮V7c未重复量整页帧率。

SHA256：`efde818bafaf60a99d66f8eb32a19f0b69c5eba1ddbeed487fff822f21ef4a12`。原v2.1接管文档已保存在 reports/fidelity-v4/before/README-v2.1.md。
