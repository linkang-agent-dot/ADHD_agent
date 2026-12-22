# 圣诞客户端 MR 二次审核 · 2026-12-21

建议先修典藏回包超时和补齐赛米拉按需清单，再合入。两条 MR 目前均可合并，未设置自动合并。代码审查未发现要求服务器部署或更换母包的变更。合入后需按新打包规则构建客户端热更与 DLC。

| 目标 | 当前分支 | MR | 本次审核提交 | 既有自动评审 |
|---|---|---|---|---|
| dev | 04b01d63964 | [!7913](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7913) | e0fef9711fb | 13:56:52 更新 |
| master | 79c705479b8 | [!7914](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7914) | 55a16f6f222 | 13:57:06 更新 |

两条第二版提交分别在 14:28:01、14:28:29 到达，已有自动评审只覆盖第一版。对照 DF 344f3060245。下列行号按 dev MR 记录。

## 合入前处理

1. **典藏返场丢回包后按钮持续锁定**。该风险来自旧逻辑，DF 的修复未随演出改动迁移。[发请求](https://git.tap4fun.com/x3/x3-project/-/blob/e0fef9711fb/client/Assets/Scripts/UI/CollectionPayGacha/UIPayGachaRerun.cs#L719)后置 mDrawing。没有结果、没有活动刷新也没有重连时，[15 秒超时](https://git.tap4fun.com/x3/x3-project/-/blob/e0fef9711fb/client/Assets/Scripts/UI/CollectionPayGacha/UIPayGachaRerun.cs#L1334)仅解除弹窗守卫。建议单取 59d4e438267 的按钮复位逻辑，保留旧服选奖规则。模拟丢回包、迟回包和重进，确认按钮恢复、没有重复扣费或重复展示。
2. **赛米拉 101711 三张互动图遗漏按需标记**。两条 MR 均包含两张锁态首帧和背景图，未带 [a70674a0745](https://git.tap4fun.com/x3/x3-project/-/commit/a70674a0745) 对 NativeUiOnDemand.txt 的三条新增路径。按 DF 修复记录有约 2 MB 必下增量风险，实际值以构建清单为准。只补三条路径，勿带钓鱼活动字段。

## 发 DLC 前回归

- **大富翁**。37 条路径都在，目标原有 DOWNLOAD 和裸流镜像。新增逐视频拆包。[战斗加载](https://git.tap4fun.com/x3/x3-project/-/blob/e0fef9711fb/client/Assets/Scripts/UI/Actv/MonsterMonopolyVideoStage.cs#L255)和[选角预览](https://git.tap4fun.com/x3/x3-project/-/blob/e0fef9711fb/client/Assets/Scripts/UI/Actv/MonsterMonopolyHunterPreview.cs#L83)的 4.5 秒和 8 秒计时均始于取得路径后。清单等待另有 10 秒上限，提取等待可取消，但没有上述播放计时保护。验证弱网、冷缓存、跳过、快速切人和退出，确认角色不会串片，下载停滞时仍可操作。没有证据表明这就是 [4235](https://jira.tap4fun.com/browse/X3NEW-4235) 的根因。
- **典藏返场**。本批移植专属获得窗去重。普通奖品仍走 OnEndowReward，未带 15d51f293b2 的跳过动画改飘字。确认首次皮肤、已拥有转化、首次纪念卡、普通奖混合和关闭重进。不要把 59d4e438267 中服务端满级判定整笔带入。
- **圣夜号、航迹和皮肤**。上轮两版已检查 17 个映射、22 个视频与 16 个公共引用。本轮 Jira 有[圣诞巡航模型变形](https://jira.tap4fun.com/browse/X3NEW-4238)、[纪念册白块](https://jira.tap4fun.com/browse/X3NEW-4247)和[安卓视频黑屏](https://jira.tap4fun.com/browse/X3NEW-4227)记录。涉及不同资源，不能直接归因为本批次。关注旧母包冷启动、组建船员预览缩放、首帧和重进。

来源为 12 月 14 日以来更新的 X3NEW 缺陷查询、GitLab 两版提交与评审时间、DF 近期修复和本地源码。两条 MR 生效检查均判服务器不动、客户端 DLC。未做新一轮 Unity、旧包联机或真实 DLC 构建。本次只审查，没有修改 MR、合并或部署。
