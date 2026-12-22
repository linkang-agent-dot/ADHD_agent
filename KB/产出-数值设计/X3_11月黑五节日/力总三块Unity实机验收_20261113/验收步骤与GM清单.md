# 力总（zhangli）黑五三块 · Unity 实机验收步骤 + GM 清单（11-13 e9 准备，待 Unity 空出执行）

依据（df 上读）：`AIDocs/Black-Friday-Acceptance/01-Acceptance-20261109.html`（力总 11-09 本地服 220 实拍）、`AIDocs/Black-Friday-Saving-Card/04-test-cases.md`（SC-001~023）、`README.md`；联盟团购无独立文档，按代码 `ActivityMeta.UnionRechargeBargain*.cs` + 表 `ActvUnionRechargeBargain*` 整理。

## 0. 环境与约束
- 用主仓当前「钓鱼复看」分支（基于最新 df，含三块）；本地服 Game 3080 + Center 65；**不碰 32448、不调服务器时间**（3080 已有 +13h13m 偏移，照用）。
- 测试号：**新开一个号**（新设备 ID 登录 3080），保证省省卡「未买卡」初始态；联盟团购要它先建/入联盟。
- 现金模式：Editor 下 `SdkBuyProduct` 走 `BuyGiftReq` 模拟到账，**不付钱、按设计不计团购积分** → 团购积分用 GM 白名单投递加。
- 玩家 GM：`python KB\方法论\tools\x3_gm.py --sid 3080 "!gm @<uid> <cmd>"`；Center GM：`--sid 65`（Center 实例 GM 第 1 参是 activityId）。GM 名＝方法名小写。
- 开活动会建服务器级实例（32448 也能看到，但不对它执行任何 GM）。收尾：验完用 `GMRemoveServerActivityByCfgId` 下掉本次开的活动、Center 实例 `gmdo*endnow` + `gmforceremoveglobalactivity`。

## 1. 黑五省省卡 ActvOnline 100691（ActvType 5，UIOverride=UIActvSavingCard）
卡 130195 $4.99 → 发省省券 1277 ×4；礼包 130196 黑金至尊号 $99.99→$49.99 / 130197 黑金航迹 $49.99→$19.99 / 130198 黑五钥匙 $19.99→$9.99 / 130199 黑五表情 $4.99→$2.99；阶段奖 TaskType 904（买 1/3/4 个包）；累充积分走 100652。

| # | 步骤 | 预期 / 截图 | GM |
|---|---|---|---|
| S0 | 开 100652 黑五累充 + 100691（1440 分钟） | 活动中心「黑五」组出现省省卡入口 | `GMAddServerActivityByCfgId 100652 1440`、`... 100691 1440` |
| S1 | 新号打开省省卡 | 卡 $4.99；4 包原价；「购卡后仅需」$49.99/$19.99/$9.99/$2.99，角标 -50/-60/-50/-40%；按钮下积分 卡50、包 1000/500/200/50；阶段 0/4 置灰 **[截图]** | `GMShowSavingCardState 100691`（券=0，应付=原价档） |
| S2 | 未买卡点任一礼包购买 → 先取消 | 弹「尚未购买黑五省省卡，确定以原价购买吗？」；取消不扣费 **[截图]** | |
| S3 | 界面内直接买卡（不关界面） | 卡「已购买」；券 ×4 到账；4 包立即切折扣价（原价划线），积分变 500/200/100/30 **[截图]** | 状态 GM：券=4 |
| S4 | 折扣买 130196 | 灰色「已购买」、角标隐藏；券 4→3；阶段 1/4，第 1 档可领有红点 **[截图]** | 状态 GM：904=1 |
| S5 | 领第 1 档；依次买 130197/130198/130199 | 券→0；阶段 3、4 档依次可领；4 包全售罄 **[截图：全售罄+阶段]** | 状态 GM |
| S6 | 累充积分 | 黑五累充 100652 积分按**折扣价档**加（130196 加 500 不是 1000） **[截图累充界面]** | |
| S7 | 回归：重登 | 已购、券数、阶段进度不丢 | |
| 已知待定 | 卡片顶部积分气泡压金边（力总待确认 #3） | 看是否仍在，截图记录 | |

## 2. 黑五服务器团购 150501（ActvType 505，跨服；用户 11-11 定暂不上线，本次仍过）
档位积分 5,000/35K/80K/200K/430K → -50/-70/-80/-85/-90%；礼盒原价 $99.99；计分白名单含省省卡 5 包（130195 1,250 / 130196 25,000 / 130197 12,500 / 130198 5,000 / 130199 1,250）。

| # | 步骤 | 预期 / 截图 | GM |
|---|---|---|---|
| G0 | Center 部署实例（7 天，计分服 3080） | 活动中心出现团购 | Center：`!gm gmdeployasarkbycfgid 150501 10080 3080`（先查有无旧实例；有则 `gmdoserverrechargebargainendnow <旧id>` → `gmforceremoveglobalactivity <旧id>`） |
| G1 | 加分到 26,250 | 主界面已达第 1 档 -50%，「再攒 8,750 → -70%」，$49.99，福利「未解锁」 **[截图]** | 玩家：`gmserverrechargebargainscore 130195 1 k1`、`... 130196 1 k2` |
| G2 | 排行榜 → 奖励预览 | 4 档排名奖励、我的排名 **[截图]** | |
| G3 | 查看福利 | 达标 3 项 / 最先达标 4 项，第 4 行「—」占位（设计如此，待确认 #1） **[截图]** | |
| G4 | 加满到 ≥430K | 5 档全亮 $9.99（-90%）、福利「已生效」，最先达标服高亮盖章 **[截图×2]** | `gmserverrechargebargainscore 4920063 17 k3`（17×25,000） |
| G5 | 进购买期 | 购买按钮 $9.99、原价划线、倒计时 **[截图]** | `gmserverrechargebargainsetwindow <activityId> 600` |
| G6 | 现金购买 | 「已购买」居中 + 「本期已购买」；BuyGiftAck errCode 0 **[截图]** | `gmserverrechargebargainshow` 核购买/投递 |
| G7 | 结束发榜（可选） | 服务器榜邮件发奖 | Center：`gmdoserverrechargebargainendnow <id>` → `gmshowserverrechargebargainrankrewards <id>` |

## 3. 联盟团购 150301（ActvType 503，跨服；10-27 新增，11-09 放开现金）
档位 0/20,000/120,000/400,000/800,000 → 原价 $99.99 / -50% $49.99 / -70% $29.99 / -80% $19.99 / -82% $17.99（礼盒 5030101~105）；计分白名单组 2（4903063~4903079 等）；首次进活动按**当前所在联盟绑定**，无联盟不能参与。

| # | 步骤 | 预期 / 截图 | GM |
|---|---|---|---|
| U0 | 测试号建联盟 | 有联盟 | `GMCreateTestUnion`（或客户端建盟） |
| U1 | Center 部署实例（7 天） | 活动中心出现联盟团购 | Center：`!gm gmdeployasarkbycfgid 150301 10080 3080` |
| U2 | 打开主界面 | 绑定本联盟；团购积分 0、当前折扣=原价档；进度条 5 档 **[截图]** | `gmunionrechargebargainshow`（boundUnionId>0、centerReady） |
| U3 | 加分到 25,000 | 积分 25,000、当前折扣 -50% $49.99、下一档提示 **[截图]**（10-27「团购积分与当前折扣展示」） | `gmunionrechargebargainscore 4903069 1 u1` |
| U4 | 加到 ≥800K | 满档 -82% $17.99；联盟福利（达标/最先达标 buff）生效 **[截图]** | `gmunionrechargebargainscore 4903069 32 u2` |
| U5 | 排行（个人榜 2097 / 联盟榜 2098） | 两榜数据与奖励预览 **[截图]** | |
| U6 | 进购买期 → 现金购买 | 现金按钮可点（11-09 放开），到账后「已购买」 **[截图]** | `gmunionrechargebargainsetwindow <activityId> 600`；`gmunionrechargebargainshow` 核购买/投递 |
| U7 | 结束发榜（可选） | 联盟榜邮件 | Center：`gmdounionrechargebargainendnow <id>` → `gmshowunionrechargebargainrankrewards <id>` |

## 4. 交付
每块：关键截图（上表 [截图] 项）+ 通过 / 问题清单；问题附 GM show 输出。产出放本目录。

## 待 leader 确认
1. 测试号：新开号 OK？（不碰 32448）
2. 本地 Center 是 65：Center GM 用 `x3_gm.py --sid 65`；部署计分服填 3080。
3. 开 100652/100691 服务器级实例会让 32448 也看到（不对它 GM）；验完下掉。

## leader 批复（11-13）
1. ✅ 新开测试号。
2. ✅ Center 65 / Game 3080 / Map 3081；Center GM `--sid 65`，计分服 3080。**执行前用进程命令行再核一次**（钓鱼复看期间三服重启过）。
3. ✅ 开服务器级实例可以，验完全部下掉并回读确认：100652、100691、150501 Center 实例、150301 联盟团购实例。☠**别误下钓鱼 Codex 开的钓鱼实例**（AID 记在它的 qa.json）——下掉一律按本次记下的 activityId / cfgId，不批量清。
- 执行时机：钓鱼 Codex 本轮改完、还原 dev 之前，leader 让它暂停并交 Unity 后再开始。

## 实例台账（11-13 执行）
- 下掉（leader 批）：150501 旧实例 7707218830935719936（服内 11-12 22:58 开，Center 已丢实体；非 e9 续开清单）—— Center forceremove + Game GMForceRemoveServerActivity。
- 新开（验完要下）：150501 Center arkActivityId=7707631967344525312 / Game id=7707631967344525313。
- 新开（验完要下）：150301 Center arkActivityId=7707633908669743104 / Game id=7707633908669743105；测试联盟 AutoTest32686 unionID=7707633866510434304（测试号 32686 建，不下）。
