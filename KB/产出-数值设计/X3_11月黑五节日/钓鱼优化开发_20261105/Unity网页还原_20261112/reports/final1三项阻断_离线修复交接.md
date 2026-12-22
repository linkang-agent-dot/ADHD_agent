# final1三项阻断：04:38源冻结，等待集中实机

root需要按本轮指纹复制7源，再验证三类残差是否消失。**已写稳并冻结，owned检查通过；未编译、未实机、未提交，不能把final1旧图当作修后通过。** 完整源SHA见 [batch4-owned-source-sha.json](batch4-owned-source-sha.json)。

本轮仍只拥有两页6源加猪partial；实际再次改动仅 `UIFishBasket.FishingGame.cs`、`UiFishSelect.FishingGame.cs`、`UIMonopolyPigBanck.FishingGame.cs`。两原.cs与meta没有额外变化；未改主仓、Unity、bridge、共享控件、配置或其它worker源。

## 为什么这样修

### 猪已购CD：排序改成幂等

final1实读序号证明第1/3档为Bg在Text前、第2档反转，Text本身有真实计时值。无条件把Bg移动到Text当前index，在Bg本已靠前时会再次移到Text之后。

现在仅当 `cdBg.GetSiblingIndex() > text.GetSiblingIndex()` 时才移动背景。第一次排正后，再Refresh不操作顺序。原始Hide恢复仍保留原父链/兄弟序号；未改真实gift.endTime、Timing、购买判断或禁点逻辑。

### 左列表姓名和数量：修文本框，保留屏幕字号

读取当前现役P2Burbank.ttf的真实fontTools指标：unitsPerEm=256、hhea ascent267/descent−68、lineGap0，行高系数335/256≈1.30859。TFWText的实际实现尊重VerticalOverflow.Truncate，之前加大字号但保留原小框，整行无法落入框。

| 文本 | 原框高/字号（模板逻辑单位） | 字体行高约 | 新框高 |
|---|---|---|---|
| 鱼篓名字 | 50 / 42 | 54.96 | 64 |
| 鱼篓数量 | 44 / 60 | 78.52 | 88 |
| 选鱼名字 | 40 / 38 | 49.73 | 58 |

保持原cell缩放0.4/0.45和屏幕字号。数量框在真实卡图内锚定右下，保留x与真实数量；名字/数量按网页单行nowrap表现使用横向Overflow，纵向仍Truncate且框足够，不用纵向溢出遮丑。只改本窗模板，池在Init前复制这些值，共享鱼卡/图鉴未改。

### 按钮：把尺寸交回实际owner

已读ButtonScale.cs与两prefab真字段：OnEnable会写 `localScale=normal`，所有本批按钮controlTarget均null；Close/Help normal1，三召唤按钮normal0.624。因此上一版只写transform缩放会在启用时丢失。

本轮让原点击根Rect直接采用目标尺寸：Close64×64、Help32×32、三个召唤/确认252×56。原文字/费用图标/子命中区移入本页私有Contents，保留原尺寸并在内部等比缩放，背景根为真目标范围，不拉伸文字来凑宽高。ButtonScale实例normal置1，pressed按原pressed/normal换算，保留按压比例、事件及声音设置。一次清理本target残留Tween；没有禁用共享ButtonScale，没有每帧覆盖。

已读StatefulText.FindFirstAncestorButtonScale，确实逐级向上查找，因此插入私有Contents不打断原灰态订阅。原Auto引用、费用图标引用、Eligible/Submit/SelectionCallback均不变。Help顶边由Close.bottom+8求出，确保两个目标根框不相交，未按截图反复试坐标。

## 检查与下一步

- 新观测文件 [basket-select-piggy-repair-inspection.json](basket-select-piggy-repair-inspection.json) 包含99条final1真实节点、序号/框/文字及绑定、owner实现引用和字体实读指标。
- [repair账本](basket-select-piggy-repair-manifest.json) inspect passed=true/errors=[]；7源owned diffcheck exit0，新增/已有源逐行空白检查通过。
- 静态复核：资格/协议/真实进度/UTC/支付/保留鱼量与callback未改；StatefulText祖先订阅可以穿过新Contents。
- 下一批必须看：三档反复切换1→2→3→1及隐藏重开后CD均可见；名字/数量实际出字并随真实选择更新；按钮常态BBox正确、按下松开后恢复、Help/Close均可点；真实召唤/无海螺/已选换选与订单确认仍走原协议。
- 本轮没有新实机或动态falseclick轨迹；这些不能写为通过。root集中编译及实机后再更新结论。
