# 黑金礼包 + 每日礼包一键全购 dev 实机反馈修正（2026-11-05）

状态：代码与 prefab 已改、离线编译通过；**未实机、未录屏**（共享 Unity 被用户占用，由 leader 排期）。

- 分支 / WT：`fix/blackgold-pack-dailypack-polish-dev-20261105` @ `C:\x3p-wt-bg-polish-dev-20261105`（稀疏），基线 origin/dev `54ec0135d12`
- 发布方式：两份 .cs 属 GameMainLogic（热更）+ 一份 prefab（AB 资源）⇒ **客户端 DLC**，不需要整包；无新图、无配置（`x3_dlc_eligibility_check.py` 结论）。
- 编译证据：`D:\X3BGPolishDev_20261105\`（FrameworkConfig → Framework → GameMainLogic 三层冻结源码离线编译）

## 每处根因与改法（为什么这么改）

| # | 现象 | 根因 | 改法 |
|---|---|---|---|
| A1 | 标题下倒计时那条「缝隙粗糙」 | `UIBlackGoldSkinPack.cs` `Apply()` 把 `Root/Top/Time` 写死 500×52@-177：比视频金框(≈671)窄，上距标题横幅、下距视频框各留一道露底图的缝；另外底图 `BackdropHolder` 四边统一缩 22，但外框贴图 `festival_cover_bg` 实测透明边是 左右21/上33/下36，上下各有 11~14px 底图露在金线外 | 倒计时改成和视频金框同宽的通栏，顶贴横幅底(154)、底压视频顶 2px；钟表+文字按真实译文宽度整组居中(`CenterClock`)；底图上下按实测金线缩(34/37) |
| A2 | 底部「500」角标压出面板底边 | 「500」是 `UIBtnPurchase` 的累充积分角标(TaskType900/902，价×10)，不是 VIP；按钮中心距底 114，角标底仅距底 ~33，弹窗底金线在 36~41 | 购买块整体上移 20（`PurchaseCenterFromBottom=134`，上方赠品/视频跟着让）：角标底距底 ~53 |
| A3 | 皮肤视频只播一次 | `LoadMediaAsync` 里 `m_IsLoop = false` | 改 `true`（与 UIActvCumRecharge.RankShow 等现役用法一致），封面仍先出 |
| B | 一键全购「纯图挂着」 | `UICardBookDailyPack.prefab` `Root/Middle/BuyAll`：外层只有 `OfferBackdrop` 纯色矩形，现成的金框黑金底 `BlackGoldPanel`(festival_daily_blackgold_rect) Image 组件被关；黑金模式下折扣章被代码隐藏、且章本身没有底图 | 打开 BlackGoldPanel(九宫格 PPU×2，金边≈15)，黑金模式隐藏纯色底；折扣章复用三档卡同款红章 `img_gift_bg_Discount`，挂到购买按钮左上角（右上角留给锁），文案 `-40%`（按普通/黑金价现算，不依赖语种）；划线原价 32→28、改灰米色并上移，与按钮里的现价拉开层级 |

没有新美术：全部复用现役件（黑金框 `festival_daily_blackgold_rect`、红折扣章 `img_gift_bg_Discount`、时钟条 `img_gift_bg_4`）。

## 待实机验收步骤（leader 排 Unity 后执行）

1. 本地服切到本分支客户端代码（或 WT 内容覆盖到共享 client 前先问用户/记录还原点），确认编译 0 错。
2. **黑金礼包·弹窗**：GM 开黑金礼包活动 → 触发自动弹窗。看：① 标题→倒计时通栏→视频三段之间无露底缝，通栏左右与视频金框齐；② 弹窗上下沿底图不再露在金线外；③ 「500」角标整体在底部金线以内；④ 视频播完自动从头循环（至少看 2 遍，28 秒片看到 ~60 秒）。
3. **黑金礼包·节日页签**：同上 ①③④，另看角标与底部页签栏不重叠。
4. 切 DE / RU 各看一次倒计时通栏（长文本单行、居中、不溢出）。
5. **节日集卡册 → 每日礼包**：
   - 无黑金鉴赏证：一键全购条为金框黑金底、左黑字牌文案、按钮左上红章「-40%」、按钮右上锁、划线 $4.99 灰米色在按钮上方。
   - 有鉴赏证：同上但无锁；点击走权益价购买（只看到确认/支付弹出即可，不真实扣款）。
   - 三档任一买过后一键全购条整条隐藏（原逻辑不变）。
6. 连续录屏一条，左游戏右说明；跑 `gui_sop.py check --phase finish`。
