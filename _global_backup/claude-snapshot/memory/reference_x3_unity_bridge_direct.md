---
name: reference_x3_unity_bridge_direct
description: "不靠 Claude 的 MCP 通道直连 Unity Editor（TCP bridge）——任何会话/任何 cwd 都能驱动 Unity 跑 C#、改 prefab、出截图；含 prefab 落地八个致命坑"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9e48adde-17dd-4515-ab8d-de76383a0228
  modified: 2026-09-21T12:37:40.952Z
---

# 直连 Unity MCP bridge（2026-09-21 纪念卡预览落地实战）

## 为什么需要

`UnityMCP` 的工具**运行中挂不上** —— cc 只在启动时加载 MCP。2026-09-22 起它已注册成 **user scope**（任意 cwd 可见，见 [[reference_x3_unity_mcp]]），但那只对**下一个新会话**生效；当前会话要驱 Unity，桥仍是唯一手段。
但 Editor 侧的 bridge 就是个本地 TCP 服务，协议极简，直接连即可 —— 等于自己长出一套 MCP。

## 工具

`KB\方法论\tools\unity_bridge.py`（已固化，自带断线重连）

```bash
python unity_bridge.py ping
python unity_bridge.py call execute_code '{"action":"execute","code":"...","safety_checks":false}'
python unity_bridge.py call execute_menu_item '{"menu_path":"Tools/UI 截图/Shot UI Prefabs"}'
python unity_bridge.py batch cmds.json     # 吃 gen_batch.py 的输出格式
```

协议（读自 `com.coplaydev.unity-mcp/Editor/Services/Transport/Transports/StdioBridgeHost.cs`）：
握手一行 `WELCOME UNITY-MCP 1 FRAMING=1\n` → 之后每帧 = **8 字节大端长度 + UTF-8 JSON**，
请求体 `{"type":"<命令>","params":{...}}`。端口 127.0.0.1:6400 起，占用则顺延（本机是 **6401**）。
命令名 = `Editor/Tools/` 下各类的 `McpForUnityTool` 名：`execute_code` / `manage_gameobject` /
`manage_components` / `manage_prefabs` / `execute_menu_item` / `read_console` / `refresh_unity` / `manage_editor`…

☠ **`refresh_unity` 会触发域重载，bridge 当场断开**，正在进行的 call 抛 `ConnectionResetError`。
工具已内建 `call(retries=2)` 自动重连 + `wait_ready()` 轮询 ping，别裸调。

☠ `execute_code` 是 statement 模式：`using` 写不进去（会被当表达式），一律用**全限定名**
`UnityEngine.Object` / `UnityEditor.PrefabUtility`；字符串里也别出现真换行。

## 出界面截图：走 skill 的 `_UIShot`，别手拍

`.claude/skills/html-to-ugui/assets/_UIShot/` 拷进 `client/Assets/Editor/_UIShot/`，
改 `shot-config.json`（prefab 清单 / 1080×1920 / outDir 指工程外 / i18nMap），
`refresh_unity` → 等编译 → `execute_menu_item("Tools/UI 截图/Shot UI Prefabs")`，**出完图把目录删掉**。
🔑 必须喂 i18n json：`TFWText.languageKey` 在 edit mode 下解析不出，空字在图里是隐形的＝这块根本没审到。

## ☠ 离线/自动落 prefab 的八个致命坑（都在本次一次性踩全）

1. **VerticalLayoutGroup 与 HorizontalLayoutGroup 的序列化字段完全一样**（`m_Spacing`/`m_ChildAlignment`/`m_ChildForceExpand*` 都来自共同基类）。
   靠「块里有哪些字段」认组件类型 **必然认错** —— 本次把 VLG（`59f8146938fff824cb5fd77236b75775`）当成 HLG 抄进 Content，
   结果整条横向列表被竖排、流程带视觉下沉半个身位，而 verify **全绿**（它不校验 LayoutGroup 的具体类型）。
   **HLG 真 guid = `30649d3a9faa99c48a7b1166b86bf2a0`**。取 guid 只能从「确认是该类型」的节点上拿（AddComponent 后回读）。
2. **嵌套 prefab 实例的 RT 是 stripped**：没有 `m_GameObject`/`m_Father`；更坑的是**实例名与源 prefab 根节点同名时 Unity 不写 `m_Name` override**，
   于是 verify / 自写解析全都判「这个节点不存在」→ 脚本会**再建一个空壳同名节点**（本次 BtnGoGet 被建重）。
   判据：拿 Unity 侧 `PrefabUtility.IsPartOfPrefabInstance` 复核，别信纯文本解析；这类节点干脆不进 spec，位置在 Unity 里定稿。
3. **子节点不会跟着父节点缩**：把 `CardFrame` 从 620×934 改成 296×444，它的子 `Poster` 仍自持 620×934 → 图溢出两倍压住旁边的字。
   改容器尺寸时**必须连它的图层子节点一起改**（或把子节点改成 stretch 铺满父）。
4. **改了容器 rect ≠ 改了里面的 Grid**：`MaxLevelSummary` 从 820 宽收到 533，内部 `GridLayoutGroup` 的 cellSize 还是老的 → 格子溢出右边界。


5. **`LoopHorizontalScrollRect` 不是「横向 ScrollRect」的意思**：它靠 `prefabSource` + `totalCount` **自己生成并复用 item**。
   手工 `Instantiate` 进 Content 它完全不认 ⇒ **列表在、内容也画出来了，但一点都滑不动**，而 verify 全绿。
   判据：item 数量少（<10）且每个内容不同 → 用普通 `UnityEngine.UI.ScrollRect`（guid `1aa08ab6e0800fa44ae55d278d1423e3`），
   记得接 `content` / `viewport` / `horizontal=true,vertical=false`。真要用 Loop 版就得实现 `LoopScrollPrefabSource`。
   代码侧取组件类型也跟着变：Loop 版继承 TFW 的 `ScrollRectExtend`，普通版就是 `UnityEngine.UI.ScrollRect`，抓错恒为 null。


6. **UGUI 拖拽/点击必须先命中一个 `raycastTarget=true` 的 Graphic**，事件才冒泡给 ScrollRect / Button。
   离线建节点时图默认 `raycastTarget=false`（spec 没标 clickable/button 就关），于是**整块区域一个都吃不到事件**：
   ScrollRect 接线全对、content 也比 viewport 宽，就是**一动不动**。实测判据（跑在运行时）：
   `list.GetComponentsInChildren<Graphic>(true).Count(g => g.raycastTarget)` —— 为 0 就是它。
   解法：给滚动容器自己铺一层近透明 Image（alpha 0.004）+ `raycastTarget=true` 当接收面。
   反过来，**不想被拖的装饰件（进度条/指示器）要主动关掉 raycast 并拆掉 EventTriggerListener**。


7. **同一界面里锚点未必一致，摆位前先读 anchorMin/Max**。本次 `BtnGoGet` 是 **底部锚点 (0.5, 0)**，
   它的 `anchoredPosition.y` 是「**距屏幕底多少**」，而同页其他块都是中心锚点（y 以屏幕中心为原点）。
   照中心锚点去算，同一个按钮连错三次位置（落到进度轨上 / 跨过流程带上缘 / 压住滑动提示）。
   **正确做法**：改位置前先 dump 目标节点及邻居的 `anchorMin/anchorMax + sizeDelta + anchoredPosition`，
   把所有块换算成同一坐标系的上下缘，再挑空当 —— 底部锚点换算式 `屏幕坐标 y = anchoredPosition.y - 960`（1920 高）。

8. **两态资源优于单图染色**。进度站点原来用一张 `Icon_circle` 靠 color 分明暗，观感差；
   换成现役成对件 `ui_battlepass_point_1/2`（战令进度节点，金/暗两张）后靠切显隐表达，明暗关系是美术给的。
   找成对件的诀窍：**去翻功能相近的现役模块**（进度条节点找战令/VIP，锁找 BP，选中框找 Common 的 Xuanzhong）。

## 配套

落地链路与 spec 格式四个坑见 `.claude/skills/html-to-ugui/SKILL.md` §0.1；
离线写 prefab = `scripts/apply_spec_offline.py`；独立复核范式 = `AIDocs/memorial-card-preview-flow/audit_prefab.py`。
关联 [[reference_x3_unity_mcp]] · [[reference_unity_editor_stuck_diagnosis]] · [[feedback_config_finding_check_referrers_first]]

9. **prefab 落地文档必须能反向校验，否则一定漂。** 2026-09-22 复盘：纪念卡预览的落地执行单
   点名了 **13 个 prefab 里已不存在的节点**（`RailHandle` `StatPower` `TxtNodeNeed` `ImgRailIcon`…），
   照它去拼的人会找不到节点。更阴的是文档**内部自相矛盾**——用户逐轮反馈的「已删清单」更新了，
   但同一份文档的**节点树和尺寸清单没跟着改**，看起来像还在维护，实际早分叉。
   **收工守门（一条命令，必跑）**：把文档节点树代码块里的名字全抽出来，
   对照 `grep -o "m_Name: .*" <prefab>` 的实有集合，差集必须为空；尺寸清单同办。
   写法见本次脚本（正则去掉 `(...)` 注解与 `数字×数字` 尺寸再抽标识符）。

☠ **告警核对要先分清「实现缺陷」和「文档漂移」**。本次机器人报「进度轨没接拖拽事件」，
核下来代码确实只有一处 `onValueChanged.AddListener`、零 Drag/Click——但这不是 BUG：
作者后来把轨道**重新定性成只读进度条**（判据＝`RefreshRailProgress` 上方注释），
prefab 里连 `Slider`/`EventTrigger`/`RailHandle` 都没建。机器人比的是旧文档。
⇒ 只看 diff 的机器人会把「规格没跟上实现」报成「实现缺了功能」；
**定性前先拉全文看作者注释**，再决定是改代码还是改文档（本次选后者，零代码改动）。

## spec 与 prefab 谁是真源：**永远是 prefab**（2026-09-22 定稿案例）

html-to-ugui 的默认方向是 `交互稿 --量测--> spec --> prefab`。但只要 prefab 进了 Unity
按反馈改过几轮，这个方向就**必然腐化** —— 交互稿和 spec 没人回头改，prefab 却已经变了。
纪念卡预览实测偏差：`RailStopItem` 53×64→150×96、`RailTrack` 877×64@(41,21)→860×96@(0,28)、
`TxtNodeState` 77×33@(230,367)→108×34@(233,389)、站点圆点 `Dot` 16×16→`DotOff` 38×38 /
`DotOn` 44×44，外加 7 个已删节点还留在 spec 里。**补几个节点救不回来，得换方向。**

⇒ **落地之后把方向倒过来**：`AIDocs/memorial-card-preview-flow/spec_from_prefab.py`
是可复用范式（换 prefab 路径 + 改 SUBTREES 常量就能用到别的界面）。

坐标换算式（与 gen_batch.py 一致，已用 4 个节点反查验证）：

```
size = [w * 父宽, h * 父高]
pos  = [(cx - 0.5) * 父宽, (0.5 - cy) * 父高]
```

反向即 `w = 子宽/父宽`、`cx = 0.5 + pos.x/父宽`、`cy = 0.5 - pos.y/父高`；
顶层节点（parent 为空）的"父"＝design 画布 1080×1920，字段名是 `frac` 不是 `localFrac`。
导出后**必须自校验**：算回去的 size/pos 要等于 prefab 原值（本次 32 节点全对）。

☠ **校验脚本本身也会腐化**。`audit_prefab.py` 的组件期望表还写着
`LoopHorizontalScrollRect` 与 `EventTriggerListener`（都早被换掉/拆掉），
于是对定稿 prefab 报 2 个**假 FAIL**。改期望表时顺手加**反向断言**更值钱：
「退回 LoopHorizontalScrollRect 直接判 FAIL」——把踩过的坑钉死在校验里。

☠ 校验/工具脚本禁止硬编码自机绝对路径，一律 `--prefab` 传参并给相对默认值，
否则换台机器或换 worktree 就跑不了。见 [[feedback_teaching_pack_self_contained]]。

☠ 旧生成器不要只是"不跑"，要**在文件头写明停用原因**（`gen_flow_spec.py` 加了停用横幅、
`batch_commands.txt` 标成历史记录）。只在别处文档里写"别跑这两条"，下一个人照样会跑。


## ☠ 2026-10-16 Unity 编辑器 0.1fps（十几秒一帧）≠ 失焦：先查显示器睡没睡
- 现象：x3_game_rec 两分钟只录到 13~15 帧，画面角 `Fps: 0.1`；Unity 已切到前台、`runInBackground=true`、`vSyncCount=0` 都没用；进程 `Responding=False` 但 CPU 才 8%（主线程在等，不是在算）。
- 🔴根因未定：用户 10-16 说「Unity 卡住了」（编辑器本身卡死），我当时判成显示器睡眠（`Get-CimInstance Win32_DesktopMonitor` 全部 `Availability=8` 离线，未锁屏），DX11 画面提交被卡住。用户走开 / 远程软件没在看画面时就会这样。
- 软件唤醒（mouse_event 微动、SetThreadExecutionState）无效；☠ 别向 HWND_BROADCAST 发 SC_MONITORPOWER（Unity 无响应时 SendMessage 会一直卡住）。⇒ 先问用户 Unity 是不是卡了，卡了就由用户决定重启 Unity（会丢未保存内容，别擅自杀进程），再录。判据：`Time.frameCount` 隔 5 秒取两次，差值应 >100。
- 2026-10-16 二次复现 Unity 低帧：分析器显示每帧 ~450ms 全在 `GameMainLogic Runner.Update`；手动计时（Stopwatch 包 `Logic.GameApp.I.Update(0f)` 等四项）⇒ **GameApp.Update ≈500ms**，其余 0ms；重启 Unity 后 GameApp.Update=1ms、~26fps。🔴嫌疑：同一 ActvOnline 反复下掉/重开十几期后客户端某模块累积（待用截图脚本每场景记 GameApp 耗时验证）。逐模块拆：GameApp 的 `Modules` 是 TFW OrderedDictionary（非泛型枚举器会抛 EnumOpCantHappen，要按 `IEnumerable<Logic.Module>` 枚举），模块本身无 Update(float)，更新走私有 `Updater` 字段。

## Play 中直接弹某个界面给用户看（10-26 集卡册实测）
UnityMCP `execute_code` 反射调 `UI.WndMgr`（在 **Framework** 程序集，不在 GameMainLogic）的非泛型 `Show(System.Type, UIData, ...)`，其余参数填 ParameterInfo.DefaultValue；要 UIData 的界面先 `Activator.CreateInstance(<XxxData>)` 设字段。界面类型在 GameMainLogic（如 `UI.UICardBookEntrance`）。看自己玩家信息 = 反射调 `UI.UIHelper.ShowPlayerInfo(G.PlayerID)`。只开界面不改数据，可放心做；打开后读 console 的 error 看界面自检报错。
