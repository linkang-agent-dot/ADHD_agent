# 关卡BP + 星际穿越主城套装 · 代码与配置备份（2026-10-11）

改动全在主仓 `C:\x3-project` 分支 `local/regatta-hw-20261010` 的工作区，**未提交**（该分支是远航赛在途分支，不往上提交）。这里是防丢备份，提 MR 时按此搬到新分支。

## 文件
| 文件 | 内容 | 恢复 |
|---|---|---|
| `stage_bp_clean_files.patch` | 18 个改动前干净的文件（服务端/客户端代码、导表白名单、tsv） | `git -C C:\x3-project apply <patch>`（基于 df 新分支时先 `--check`） |
| `UIActvBattlePassStage.cs(.meta)` / `.prefab(.meta)` | 新界面类 + prefab | 拷回 `client/Assets/Scripts/UI/Actv/` 与 `client/Assets/Res/UI/Prefab/Activity/` |
| `shared_table_my_rows_only.txt` | ActvOnline / Reward / Text 三张**共享脏表**里只属于本案的 29 行 | 逐行插回（这三张表工作区里有别人的在途改动，不能整表 patch） |

## 设计要点（为什么这么改）
- **复制现成三轨 BP**（ActvType 22 / UIActvBattlePassScore）而非星光集结：后者多一层全服集结奖励。界面靠 `ActvOnline.UIOverride=UIActvBattlePassStage` 分流，不新增 ActvType，另外 59 个 BP 不受影响（基类只把列表顶边距抽成 `GetContentTopOffset` 虚方法）。
- **进度 = 挖孔已通关最高主线关**：BP 直接模式（ScoreMode=1，newScore=progress）+ 新 TaskType 1431 `DigKeysStageReached`，在挖孔通关成就礼包解锁处 `SetTriggerData`（只升不降，奖励关/循环关不计）。档位 Count=2 ⇒ 每 2 关一档，20 档到第 40 关。
- **顶部 = 城外全套 3D 预览**（用户 10-11 定，不做视频，参考海妖预览）：prefab 新节点 `Root/SuitModel`（抄 UISkinPreview 的 CityModel），代码从本 BP 三轨奖励里找主城套装部件 → 显示套装合体皮肤模型 + 翅膀/炮台/特效节点全开。换套装只改奖励，零配置。
- **星际穿越 = 恢复** zhangli 09-10 `6cbcbb9fd38` 删掉的 25 行（CitySuit 1001 / Skin 1019-1021·4001·5001·6001 / Item 81161-81178），资源一直在仓里。行军版 ShipSkinSuit 1001 保留（用户 10-11：跟 leader 对齐后再定）。
- **投放（用户 10-11 定）**：初级主城 81161 = BP 免费轨 20 档（92801）；组件 启航之翼 81167 = 高级轨 10 档（92802）、巡航炮 81171 = 高级轨 20 档（92803）；特效 能量环流 81175 = 至尊轨 20 档（92804）；高级主城 81164 = 猜酒杯排行榜 106030 前 3 名（92805）。
- **猜酒杯排行榜 106030**：ActvType 6，ActvScore 6030，任务 2352 = 每耗 1 朗姆酒券（TaskType 440 道具消耗，零代码），RankCfg 2095；TC=0 走 iGame ⇒ 已加进导表 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`。

## ID 一览（四分支 dev/df/df_10/qa/master 均已查空）
TaskType 1431 · ActvScoreTask 2351/2352 · BattlePassScore 2280 · 奖励组 180（行 18001-18020）· Pack 130092($9.99)/130093($19.99) · ActvOnline 102280/106030 · ActvScore 6030 · ScoreGroup 行 726201-726205 · RankCfg 2095 · RankRewardSlot 1009501-1009506 · Reward 92801-92805

## 未完 / 占位
- 关卡BP 与排行榜的 ActvIcon/ActvImg 借巡游 BP / 猜酒杯；排行榜 4 名以后奖励、积分目标借海妖榜。
- 新文案 12 条已写 16 语种（状态 AI），未走校对。
- 本地未实测「真挖通关 → BP 进度」「真倒酒 → 排行榜积分」（GM 猜杯不走倒酒扣券）。
- 客户端 `tableResInfo.txt` 仅本地替换（导表产物，jolt 会重出），不提交。

## 坑（已回写 memory project_x3_festival_8_10_requirements）
- 被删配置恢复后，Editor 白名单 `tableResInfo.txt` 没有它的模型 DK ⇒ 模型静默不加载；本地要手搬导表产出的白名单。
- `manage_camera screenshot` 不含 UI 相机；用 `ScreenCapture.CaptureScreenshot`。活动窗挂在 UIActvMainPanel 里，页签多时要调面板 `OnClickActivityTab(index)`。
- 本地喂 i18n：`AllTableDataMd5.txt` 里的键是 `i18n/cn.bytes`（正斜杠）。
