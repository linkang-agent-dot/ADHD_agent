## 现象（11-16 用户实机截图）
在鉴藏册主页看到：
1. 下排黑金牌章节名是黑字，几乎看不见；上排橙牌字对比也弱。
2. 标题「金秋黑金鉴藏册」折成两行。
3. 倒计时条直接显示 key `LC_ui_card_collection_endtime`。
4. 点大奖「黑金鉴藏家」弹出道具使用窗（数量 0 + 使用按钮）。

## 根因
- 截图底栏是「藏品宝箱 / 互赠 / 回收」，说明这是**普通册界面 UICardBookEntrance**，不是节日册界面 UICardBookFestival。入口在玩家信息 → 集卡册（`UIPlayerInfo.OnBtnCardBookTrigger`），它调 `CardMgr.GetCardBookIdAuto()`，新册排在最前，于是自动选中节日册 1081002，用普通册界面打开。普通册的章节字样式、标题框、大奖位都是按常驻册做的，所以出现 1、2、4。节日册界面里同一位置已经是白色粗体加棕投影，大奖和奖励格走的是 UISkinPreview。
- 3 是另一个问题，普通册自己也有：两个 prefab 的 `TimeRoot/layout/Text.languageKey` 写成大写 `LC_ui_card_collection_endtime`，Text 表只有小写那一行，`LocalizationMgr.Get` 区分大小写，所以显示 key。这个写法由 X3NEW-825（2c607f771eb）引入，节日 prefab 克隆时带了过来。
- 截图里「头衔」的叫法已由 !5635（48e5d012359）改成「铭牌」。截图环境比那次提交旧。

## 改动（client，3 个文件）
- `UICardBookEntrance.cs`
  - 新增节日册判断 `IsFestivalBook`：`CardGallaryBook.RecycleCoin > 0`，判据和 `UIActvCardBookFestivalEntry.ResolveFestivalBookId` 一致。
  - 自动选册（OnShown 和 CardBookChange 里的重新选册）改用 `ResolveAutoBookId`：跳过节日册，取排序后的第一本普通册；只剩节日册时才返回节日册。
  - 选到节日册时（切换列表选中、传参指定、或只剩节日册）调 `TryRedirectToFestival`：关闭本界面，打开 `UICardBookFestival`。
  - 大奖位点击从 `UIHelper.ShowItemDetailInfoByCfgID`（UIItemInfo，带数量和使用按钮）改为 `UIBubbleTip.ShowItemTips`。路由和奖励格 ItemUnitView 相同：铭牌、头衔、皮肤、头像框进 UISkinPreview，其他道具弹气泡。
- `UICardBookEntrance.prefab` / `UICardBookFestival.prefab`：`LC_ui_card_collection_endtime` 改为小写 `lc_ui_card_collection_endtime`，各 1 行。
- 没有改普通册 prefab 的章节字色和标题：改完分流后，普通册界面不会再显示节日册。

## 被否方案
- 普通册 prefab 按册切换字色、标题字号：要给普通册加按册换样式的逻辑，等于重做一遍节日界面已有的样式。
- 普通册入口遇到节日册就直接转节日界面，不跳过：节日期间玩家信息里的集卡册会永远进节日册，普通册没有入口（节日界面没有切换按钮）。

## 验证
- 客户端离线全量编译：exit 0，0 错误（7627 个源文件，x3_client_offline_compile.py）。
- 实机待做（找 leader 排 Unity）：
  - 节日册在期时，从玩家信息 → 集卡册进的是普通册。
  - 在普通册里点切换，选节日册，会转到节日界面。
  - 普通册倒计时显示「收集结束时间」。
  - 普通册大奖点开是预览，不是使用窗。
  - 节日界面正常。

## 发布方式
- 服务端：不涉及。
- 客户端：只改 UI 代码（Assets/Scripts/UI）和 2 个 prefab。能不能只发 DLC 未核（没跑 x3_dlc_eligibility_check）。
- 不涉及协议，MESSAGE_VERSION 不用升。
