---
name: feedback-gui-split-code-vs-prefab
description: GUI 调整的固定分工——AI 只管代码关联，人手调 prefab；AI 不再写界面 prefab
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 6ec05174-fb7f-413e-9957-4fd69242891e
  modified: 2026-08-05T06:06:55.016Z
---

> 🔄 **2026-10-08 用户放宽**（MR !3073 皮肤预览加按钮）：「这个应该不需要人手拼prefab 你拼就行了」⇒ **结构性的小改**（复制现成按钮、加布局组件、加节点、改名/文案 key/默认显隐）AI 直接改 YAML；**视觉调参**（尺寸、换图、位置微调）仍按下文交给人。做法见 KB `X3客户端GUI知识.md`「复制一个同款按钮」。

**用户定的分工（2026-08-05，X3 限时抢购换皮期间）：**
> 「这种 GUI 调整你负责代码关联，我负责手调 prefab」

**Why**：AI 反复改 prefab 的收益极低、成本极高。实测代价：
- **视觉判断 AI 做不了**：按钮大小/图对不对，我猜了 5 轮（`button_Payment` 选成 X2 残留件、
  灰钮换了两个不同件、尺寸 472/684/260 各异），用户一句「price 就是对的图」直接终结。
- **写 prefab 会撞人工编辑**：用户开着 Prefab 模式时 AI 从桥写盘 ⇒ 弹
  `Prefab Has Been Changed on Disk`，Keep/Discard **两个选项都静默丢一边改动**，无合并选项。
  我触发过两次。
- **属性会被组件抢**：`ButtonScale.OnEnable` 里 `localScale = normal`，手改 Transform.Scale 必被覆盖；
  改 Width/Height 又只缩矩形不缩字。这些坑人在 Inspector 里试两下就知道，AI 靠日志绕半天。

**AI 的交付物 = 一份「照着做就行」的操作说明书**（用户 2026-08-05 追认：
「后面类似你写说明书我来做这种感觉」）。不是节点清单，是**分步操作指南**，必须含这几段：

1. **前置**（如"先退出 Play"——Play 期间改 prefab 退出时全丢，Ctrl+S 也存不住）
2. **怎么让目标看得见**（如 `BtnBuy` 默认 `active=0`，得临时打勾；**并提醒调完取消**）
3. **每种改动走哪条路，以及哪条路是错的** —— 这是说明书最值钱的部分。范例：
   | 想改大小 | 结果 |
   |---|---|
   | Transform 的 Scale | ❌ 白改，`ButtonScale.OnEnable` 里 `localScale = normal` 会覆盖 |
   | Rect 的 Width/Height | ⚠️ 只缩矩形、**字号不跟着缩** ⇒ 字和钮打架 |
   | `Button Scale` 组件里的缩放值 | ✅ 正解，整体等比、字跟着缩 |
4. **哪些随便改**（位置/锚点/Pivot/层级顺序/加装饰节点）
5. **🔴 红线**（改了会**静默失效**：节点名、父子关系、嵌套件内部结构、把件换掉）
   —— 必须点明"框架对路径错静默容错，碰了红线不报错、只会界面空白 + Console 干净"
6. **哪一项别手点、报个数给我批量刷** —— 例：`ButtonScale` 不支持多选编辑
   （`Multi-object editing not supported`），9 格要点 9 次 ⇒ 这种属于 AI 该接的批量活
7. **存盘后告我一声，我跑运行时校验**（嵌套件内部绑定只能运行时验，YAML 断言看不进去）

**How to apply**：
1. **AI 不再写界面 prefab**（不发 `RunHeadless*` 那类改 prefab 的桥调用），除非是
   "手点不现实的批量"（27 个钮统一换件、9 格统一改 `ButtonScale.normal`）。
   要写之前**先问一句「Prefab 模式退了吗」**。
2. 说明书里同时给**节点契约**：代码绑了哪些节点名 + 相对路径，哪些能改哪些不能动。
3. **用户改完 prefab 后，AI 负责跟上代码**：补/删绑定、跑运行时校验（嵌套件的子节点
   **只能运行时验**，YAML 断言看不进去，见 [[reference_x3_client_new_ui_workflow]]）。
4. 批量工具留着当"人手点不现实"时的后手：
   `KB\方法论\活动程序开发\X3_X2按钮换成X3标准件_操作说明书.md`（5 个无头入口）。

配套踩坑详见 `KB\方法论\活动程序开发\X3客户端GUI知识.md`
（★判据：公共目录混装 / ★范式：多状态钮同件+SetGray / ButtonScale 三连坑 / Prefab 模式写入冲突）。
