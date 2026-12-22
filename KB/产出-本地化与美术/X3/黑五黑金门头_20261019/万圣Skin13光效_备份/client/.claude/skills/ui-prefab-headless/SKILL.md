---
name: ui-prefab-headless
description: >-
  X3 客户端造 UI prefab / 按效果图做界面 / 还原设计稿 / 做视觉稿必用。
  覆盖：无头生成 UI、新建界面 prefab、给 prefab 补页签/宝箱/按钮/滚动列表等逻辑组件、
  补状态节点、锚定适配审查、多语言文本属性(Alignment/Overflow/BestFit)审查。
  prefab 上组件或节点配错导致的行为异常同样走这里，不限于新造：页签或按钮点了没反应、
  ButtonState / gridRoot / 序列化引用报 null、LoopScrollRect 列表 item 全叠在原点排不开、
  互斥状态节点显隐不对、文本溢出或被截断、异形屏上锚定错位。
  改完 prefab 想确认有没有多改 / 审 prefab 的 diff / 排查界面元素凭空消失（文字或图标不显示、
  组件被误禁用 m_Enabled=0、节点位置被改乱）/ 改了属性却"没反应"/ 追查 prefab 落盘副作用时，
  用本 skill 的 scripts/check_prefab_diff.py（§1 步骤 4「落盘即验」）。
  **改完 prefab 要交付之前**（尤其动了位置/尺寸/字号/配色/图标、或增删了可见节点）走
  §1 步骤 5.5「视觉交付自审」：scripts/check_prefab_visual.py 机检文本重叠 / 越界 / 字号过小，
  再按人判清单看渲染图（图标语义、冗余件、唯一重点、可读性、零值空态、素材配色），
  最后把渲染图用 Read 贴进对话框才算交付（给路径不算）——
  这一步专治「改完就交付、由用户来挑错」。
  在 Assets/_XxxGen/Editor/ 下写一次性 Builder 脚手架、或接手别人留下的这类脚手架时也务必先读。
  遇到 CS0246 业务类型找不到 / recompile 假成功 / domain reload 连接拒
  (WinError 10061) 等无头造 prefab 特有错误时，先查本 skill §4 索引定位到组、再查 references/troubleshooting.md。
  不用于：UI 特效(见 fx-prefab-headless)、DisplayKey 登记(见 displaykey)、
  界面观感与交互体验评审 / 弹窗调度与红点等框架接入规则(见 client-ui-common-rules)、
  集卡业务(见 cardbook)、XCharts 图表(见 xcharts-feature)、UPM 包发布(见 unity-package-creator)、
  纯业务逻辑代码(UIBase / EventMgr 用法)、X2 客户端、服务端代码。
---

# X3 无头造 UI prefab（先例契约驱动）

> **定位**：方法论 + 契约索引 + 工具链 + 错误表。
>
> **参考实现** —— 脚手架按 §1 步骤 6 在合 dev 前删除，所以**工作区里找不到它们是正常的，去 commit 里看**（锚点用 commit hash 不用路径，路径一次清理就失效）：
> - `_WSGen/`（X3NEW-1546 UIWeekSpecialPack）—— commit `7698f18b988`
> - UICombinationPack（X3NEW-1388）—— commit `2e717ec5fa0`
> - `_RPGen/`（X3NEW-2316 UIReturnPlayerWelcome）—— commit `184e978da8c`。**UISaveData + CustomTemplateRunner 全流程 codegen 的完整示范**，两个 Builder 拆开看：`UIReturnPlayerWelcomeBuilder` 造 prefab、`UIReturnPlayerWelcomeSaveDataBuilder` 生成 `.asset` + 调 `Runner.GeneCode` 覆盖 Auto 类
>
> ⚠️ **被删的只有脚手架本身 —— 产物留在工作区，解剖先例优先读活的那份。** 业务 `.cs` / `Auto_*.cs` / `.prefab` / `UISaveData.asset` 都不会被删：`UIWeekSpecialPack` 的 6 个 `.cs` + prefab + SaveData 现在都在（复核：`git ls-files '*UIWeekSpecialPack*'` 有命中，而 `git ls-files 'client/Assets/_WSGen/*'` 是 0）。**只有想看「当初是怎么用脚手架建出来的」才需要翻 commit**；想知道「这类界面的节点树与业务结构长什么样」，直接读工作区里的产物更快也更准（2026-08-27 eval 实证：被测 agent 因为找到活产物，把计划从「抽象套契约」变成了「具体抄结构」）。
>
> 拿历史 commit 里的脚手架当范本读：`git show <commit>:client/Assets/_XxxGen/Editor/<Builder>.cs`。**不要为了「留个参考」把脚手架留在 dev** —— 2026-08-25 一次性清掉过 9 个这样的残留（72 文件 8880 行），它们每个都是独立 asmdef、都参与全项目编译，任一编译失败会全域封锁 domain reload（见 [troubleshooting.md](references/troubleshooting.md) §A 该条）。
>
> **禁止 CLI 直改 prefab YAML**（reimport 报错、隐式 Editor 不变量丢失）—— 一律走 Editor 脚本生成。

## 1. 方法论：先例契约驱动六步（含收尾）

> **先分场景。这六步是为「从零造一个界面」设计的，但实测 95.7% 的使用是「改既有界面」** —— 近半年 300 个 prefab 提交里 **287 个含改既有、仅 13 个纯新建**；改既有的典型规模是 **78 行**（中位数，38% 不超过 20 行），且 **71% 根本不用脚手架**（150 个抽样里仅 43 个带 `_XxxGen/`）。复核：`git log --no-merges --since=<半年前> --diff-filter=M -- 'client/Assets/Res/UI/Prefab/*.prefab'`。
>
> | 场景 | ①解剖先例 | ②确认嵌入框架 | ③脚手架 | ④验证 | ⑤交付自查 | ⑤·⑤视觉自审 | ⑥收尾 |
> |---|---|---|---|---|---|---|---|
> | **改既有**（主场景） | 仅当要**加新元素** | 通常已定，仅当改动涉及整层布局才重新确认 | 多数不需要，先过 §3.0 判据 | **必做** | 只过触及的项 | **改动会影响观感就必做** | **必做** |
> | 新建 prefab | 必做 | 必做 | 必做 | **必做** | 全过 | **必做** | **必做** |
>
> ⚠️ **别因为「这六步对我这个 78 行的小改动太重」就整体跳过** —— 那会把步骤 ④ 一起跳掉，而三起线上事故（TxtCount / Tips / Title）**全部发生在改既有场景，且全部能被步骤 ④ 的 `check_prefab_diff.py` 拦住**。**④ 和 ⑥ 与场景、与改动大小都无关，任何落盘都要做**；该表只豁免 ①②③⑤ 中与本次无关的部分，不豁免验证。
> 　**⑤·⑤（视觉自审）的豁免线是「改动会不会影响观感」而不是改动大小** —— 挪一个节点 2px 不用走，
> 　但凡动到位置 / 尺寸 / 字号 / 配色 / 图标 / 增删可见节点，都要走完那个闭环再交付。

1. **解剖先例**（⚠️ 若手上是**效果图 + 切图包**，先做一步分诊 —— 元素抽取后的残留图看着像设计稿，实则只有坐标可信、美术全被抽走了，照拼会把纯白残留当底色：见 [references/precedent-mockup-triage.md](references/precedent-mockup-triage.md)）：动手前找 1-2 个同类界面 prefab（python 解析 YAML 取层级+组件+anchor+序列化值，GUID 反查脚本名），产出契约清单 —— **命名与子节点顺序是契约不是风格**：决定 codegen 绑定字段名、组件 fallback 查找（如 `ButtonState.OnInit` 按名 `Find("Select")`）、业务代码可搬运性、渲染层序（uGUI 兄弟顺序 = 绘制顺序）。**"要建什么元素"来源是 PRD，"元素怎么建"契约来源是先例**：私自照 native prefab 加 PRD 未列元素（如从 UIActvDiamondRebate 抄 btn_info 加到无说明按钮需求的界面）= 加私货，违反 CLAUDE.md「先查再建」。
2. **确认嵌入框架**：先问"这个界面嵌在什么框架里"（独立全屏窗 vs 商城内嵌页），决定顶底让位与背景归属 —— 嵌入方式返工是整层布局重排。
3. **生成**：临时脚手架 `Assets/_X/Editor/`（asmdef + Builder + Dump），helper 化（Node / Rect / Stretch / Img / Txt / SliderNode…），复杂组件别手搓 —— `PrefabUtility.InstantiatePrefab` 复用现成按钮 / 模板 prefab。拉伸带框底图先算不透明内缩（PIL 逐列测 alpha 取有效边界），按可视尺寸定 rect 会让边缘元素落进透明带。
4. **双重验证**：运行时 dump（层级 / 组件 / 坐标 / sprite / 文本）+ prefab YAML python 解析（anchor 向量、m_IsActive、languageKey、序列化引用、m_BestFit 分布）—— dump 看不到的都在 YAML。需要像素级比对效果图时加第三通道：无头渲染（临时正交 Camera + RenderTexture 1080×1920 + EncodeToPNG 落盘读图）。

   **落盘即验 —— 每次写盘后立刻跑，不要留到步骤 6**：

   ```
   python client/.claude/skills/ui-prefab-headless/scripts/check_prefab_diff.py
   ```

   输出两部分：

   1. **高危专项 —— 新增的组件禁用**（`m_Enabled→0`，含嵌套实例覆盖与直接改两种形态）。这是已发生三次的线上事故共同形态 —— `cf5d27d007c` UIManufacture/**TxtCount** 食材数字全丢、`dfd3aad4412` UITownMain/**Tips** 倒计时**线上不显示 11 天**、`9ebe941ff9e` UIIdleWeaponList/**Title** 标题消失。三次的毒药都只有 1~5 行，而所在 diff 的规模从 **149 行**跨到 **47978 行**（2026-08-27 基线；复核：`git show <hash> -- '*.prefab' | grep -c '^[+-]'`），**commit message 全都一个字没提** —— 大小两端都漏得掉，「这次改动小」不构成免检理由。
   2. **节点清单 —— 本次触及的所有既有节点**及其被改属性。这是本步骤「审 diff」要求的**可执行版本**：它不判断改得对不对，只回答**「这是不是你要改的节点」**，因此覆盖全部副作用形态（位置错位、`m_Material` 被换、层级变动），不需要为每种形态写语义规则。

   **它已挂进 `.githooks/pre-commit` 第 5 道闸，暂存 UI prefab 时自动跑，不必记得发起。** 它**不判定对错，只让人知道并由人选** —— 禁用组件本身完全合法，合法与否取决于意图、机器判不了。没有可见组件被禁用时它完全静默；检出时人在终端会问一句（只有答 `n` 才中止），agent 场景不中止但要求你把清单转告用户。

   命中后：确认是有意的就在 commit message 里写明禁用了什么、为什么 —— **到此为止，不用改任何东西**。想看被折叠的明细加 `--verbose`，想连新建件一起查加 `--include-new`；关掉用 `SKIP_PREFAB_NOTICE=1 git commit ...` —— ⚠️ **这一个变量同时关掉第 5、6 两道闸**（复核：`grep -n SKIP_PREFAB_NOTICE .githooks/pre-commit` 应命中两个函数体），跳过禁用组件提示的同时也会静默失去下面那道 SaveData 校验。

   ⚠️ **命中后最容易犯的错是「拿模板节点的 rect 推断克隆体不可见」从而判它无害** —— 实测比漏检更危险，因为它输出的是安全结论。判定前先读 [references/prefab-diff-check.md](references/prefab-diff-check.md) §5。

   > 该脚本**为什么这样设计**（为何只能靠清单不能靠规则、为何给断言不给提醒）、**打扰率实测**、**三条降噪规则**、以及**它看不到的两类盲区** → 同上 [references/prefab-diff-check.md](references/prefab-diff-check.md)。动手时不必读，只在你想跳过这一步、或要改这个脚本时读。

   **动过节点位置就再跑第二个脚本**（`SetParent` / 调层级 / 改了父节点名之后 —— 上面那个查不到这类）：

   ```
   python client/.claude/skills/ui-prefab-headless/scripts/check_savedata_paths.py <界面名>
   ```

   查 UISaveData 登记的 `Path` 与 prefab 当前层级是否还对得上。**它已挂进 `.githooks/pre-commit` 第 6 道闸**，只查本次暂存涉及的界面（单界面几百毫秒；不带界面名是全量扫，慢得多，别随手跑）。**它从不中止提交**，所以输出得自己看。

   ⚠️ **它报出来的多半不是你造成的** —— 全工程有 **72 条存量不一致**，而单次改动通常只产出 0~2 条（2026-08-28 实证基线：扫 1038 组，一致 10388 / 不一致 72 / 无法判定 2829；复核：不带参数全量跑一次，约 70s）。**先判别再动手**：`git stash` 后重跑同一界面，仍报 = 存量，与本次无关，别去"顺手修好"（那是独立改动，见根 [`CLAUDE.md`](../../../../CLAUDE.md) §7 与编辑纪律「只动需要动的」）。只有 stash 后不报的才是本次改出来的。

   ⚠️ **「不一致 0」≠ 没问题** —— 嵌套 prefab 实例的内部节点名在外层 `m_Modifications` 里，脚本判不了，全归进「无法判定」那一栏（脚本自己会打这句提醒）。**这一栏不是边角：实测 2829 条，占全部条目约两成**，意味着每五条登记就有一条根本没被检查。这与 [prefab-diff-check.md](references/prefab-diff-check.md) §5 同族：**给出安全结论的假阴性，比漏报更容易让人收手**。

   **是本次改出来的**要立刻处理：无头 codegen 会按旧 `Path` 生成 `FindByFullPath`，运行时打 `AddListener child is null!`；而人工打开一次 prefab 虽会自愈 `Path`，却可能把整条组件记录**静默删掉**。成因与修法（含"必须在同一个脚手架里同步 SaveData"的完整步骤）见 [troubleshooting.md](references/troubleshooting.md) **C 组「`SetParent` 移动了已导出的节点」** —— 此处只给入口，不复制一份。

5. **交付前自查清单**（主动过一遍，别等评审逐轮追问；与 §4 错误表**互补**：本清单主动走一遍防漏、§4 遇到具体错误时反查规避）：
   - [ ] 状态节点：命名/顺序对齐先例？互斥显隐的静态 m_IsActive 正确？
   - [ ] 逻辑组件：容器控制器（gridRoot 等引用显式赋值）？点击热区+监听？序列化引用非空？
   - [ ] 锚定：顶层区块按先例锚顶/锚底/stretch？嵌入框架的顶底 inset 留了？临时背景 stretch？非全屏 UI 元素放在 `Root [UISafeArea]` 下让位刘海屏？
   - [ ] 按钮：prefab 上 **`EventTriggerListener` + `ButtonScale` 两个都挂了**？—— `ButtonScale` 提供音效与按压反馈；`EventTriggerListener` 虽然运行时会被 `AddListener` 自动补挂，**但设计期必须挂**：`CheckAndFixData` 拿 SaveData 登记的 `Type` 去节点上 `GetComponent`，取不到就**删掉整条导出记录** → codegen 不再生成 `mBtnXxx` → 按钮失效，且**延迟到下一个打开该 prefab 的人才发作**（机制与活体案例见 [references/precedent-button-interaction.md](references/precedent-button-interaction.md)）。UISaveData 里 `Type: EventTriggerListener` 触发 codegen 生成 `mBtnXxx: GameObject` + `UIHelper.AddListener(..., OnBtnXxxTrigger, out mBtnXxx)` + 业务主类实现 `OnBtnXxxTrigger` 桩？
   - [ ] 文本：Wrap+Truncate+BestFit(max=设计字号)？languageKey 全挂且复用既有 key？Alignment 对位效果图？
   - [ ] 预留位：红点占位节点？特效挂点？已领取/置灰等业务态节点？
   - [ ] 素材：新导 PNG 的 `textureType=Sprite`（非默认 Texture）？否则 `LoadAssetAtPath<Sprite>` 返回 null。
   - [ ] 生效判定：`unity_reflect search <新类>` 命中新 assembly？`editor_state.last_domain_reload_after_unix_ms` 晚于源文件编辑时间？两者都命中才算 domain 真正加载新代码。
   - [ ] 元素来源核对 PRD 列表：新增的每个节点都能在 PRD 里找到对应描述？没找到 = 私加，删。
   - [ ] LoopScrollRect（Horizontal/Vertical/Grid）的 Content 节点上挂了对应 `HorizontalLayoutGroup` / `VerticalLayoutGroup` / `GridLayoutGroup`？缺 LayoutGroup → item 全叠原点，见 [references/precedent-loop-scroll.md](references/precedent-loop-scroll.md)。

   ⚠️ **上面这些查的全是「结构对不对」，查不了「看着行不行」** —— 视觉交付另走下面的 5.5，两者缺一不可。

5.5. **视觉交付自审 —— 渲染、逐项过、改完再渲染一次，然后才能交付**

   **这一步的存在理由**：2026-09-22 猜酒杯窖藏窗一轮迭代里，用户逐条挑出 8 个问题 ——
   *进度条用了绿色素材靠染色压不住 · 数字与单位名重叠 · 图标用了别的项目残留的手套 ·
   两个图标长宽比差太多 · 顶部装饰图冗余 · 字号 22 在手机上读不出 · 零值态按钮照常高亮 ·
   五行文字权重一样没有唯一重点* —— **步骤 5 那份清单一条都捕获不到**，而每一条都是渲染后
   扫一眼就能发现的。用户当时的原话：「每次都是我在给你审核」。

   **流程是闭环的，不是「渲染看一眼」**：

   ```
   BuildAll → 渲染 → 机检脚本 → 人判清单 → 有发现就改 → 【回到 BuildAll 重来】
                                                    ↓ 全清
                                    Read 渲染图贴进对话框 → 才算交付
   ```

   **① 机检**（能从序列化值算出来的部分）：

   ```
   python client/.claude/skills/ui-prefab-headless/scripts/check_prefab_visual.py <界面名>
   ```

   查四类：同层文本重叠、子节点超出父容器、字号低于下限（默认 24）、被 LayoutGroup 接管而无法判定的比例。
   它**不判好看不好看**，只回答"有没有一眼能看出的低级问题"。能力边界与 rect 算法写在脚本头部
   docstring 里（尤其：`0 发现` ≠ 没问题，必须继续走 ②）。

   **② 渲染**：`UIPrefabShot.Shot`（配置走 `client/.uishot.json`，零重编译）。
   ⚠️ **`texts[]` 必须覆写成真实长度的文案** —— prefab 里存的是 languageKey，不覆写就是拿
   `TXT_Xxx` 的长度在审版式，与实机完全不同。

   **③ 人判清单**（机器判不了的，看着渲染图逐条回答，**不是默念而是写出来**）：

   - [ ] **图标语义**：这张图画的东西 = 它代表的东西吗？是**本项目**的素材，还是换皮搬运时残留的别家资源？
         （实证：`151105530` 在猜酒杯里被当"消耗币"用了两处，它其实是 P2 的**白色厨师手套**）
   - [ ] **冗余件**：有没有两个元素在说同一件事？删掉其中一个，信息会少吗？不会就删。
         （实证：窗口顶部放装饰酒桶、下面的产出物图标也是酒桶 → 玩家反而读不出产出的是什么）
   - [ ] **唯一重点**：眯眼看，视线第一个落在哪？那是玩家最关心的东西吗？
         主体与次级、脚注之间**字号是否拉开三档**？（层级靠字号**差**，不是靠把次级压到看不清）
   - [ ] **可读性**：最小字号在手机上读得出吗？文字压在**深浅交界**上吗（进度条填充与凹槽的分界是最糊的位置）？
         深色字压深底、浅色字压浅底？
   - [ ] **零值 / 空态**：数量为 0、列表为空、未解锁、已领完 —— 各长什么样？按钮该不该置灰？
         （实证：可领 0 时「领取」照常高亮，点下去只换来一句"时长不足"）
   - [ ] **素材配色**：这张图原本是为哪个色系画的？`TFWImage.color` 是**乘法**，压不住原图色相 ——
         绿色件染成琥珀只会得到暗绿，得换图不是染色。
   - [ ] **同屏图标长宽比**：几个图标的长宽比差多少？差太多时同样的方框里一个显高一个显扁。
   - [ ] **留白**：相邻块的间距是否有节奏（同组紧、异组松）？有没有大片说不出理由的空白？

   **④ 有任何一条不过 → 改 → 回到 BuildAll 重新渲染**，直到机检与人判都全清。

   **⑤ 把最终那张渲染图用 `Read` 工具贴进对话框** —— 这一步是**交付的一部分，不是可选的附赠**。

   ⚠️ **给文件路径不算数**（「图已生成在 `D:/X3/uishots/xxx.png`」）。用户看不到路径背后的东西，
   等于你改完 prefab 什么都没交付。必须 `Read` 那张 PNG，让图**直接出现在对话里**。

   > 用户 2026-09-22 原话：「改完截图放对话框给我看，这一步加到 skill」。同一轮里还说过
   > 「每次都是我在给你审核」「你做完 prefab 一定要截图，一定要审核」—— **三句说的是同一件事**：
   > 自审（③）与贴图（⑤）缺任何一个，结果都是让用户替你当第一道眼睛。

   贴图时一并说清三件事，否则用户会把占位当成品：
   - **哪些内容是渲染时覆写的**（`texts[]` 填的假数据），实机取自配置 / 服务端；
   - **哪些是占位**（运行时会被 DK 或业务覆盖的图标），实机长什么样；
   - **哪些态静态图里根本看不到**（置灰、空列表、红点、动效），要进游戏才验得了。

   裁剪建议：面板类界面按面板范围裁一刀再贴，整屏 1080×1920 里面板只占中间一块，直接贴会看不清细节。

6. **收尾 checklist**（逐项打勾，缺一不算收尾）：
   - [ ] **审一遍 `git diff`，把每一行归到三堆之一** —— 「整体看一遍」会漏，分堆不会：① **本次预期产物** → 留；② **我自己的临时改动**（染色诊断、关 `CanvasScaler` 取布局真值、改 `textureType` 试加载…）→ 恢复；③ **我没碰过的**（Unity 自动收进 `.spriteatlas` 的 sprite、别人未提交的改动）→ 默认不带走，逐个判断。判据：**diff 里每一处你都能说出它属于哪一堆**，说不出的就是工具副作用，查清楚再决定。第 ③ 堆是 `git add -A` 的唯一受害者，也是唯一你回想不起来的一堆 —— **因为你确实什么都没做**（成因清单见 [references/troubleshooting.md](references/troubleshooting.md) §G，落盘前也该主动过一遍）。⚠️ 代价不对称：这一步几秒钟，漏掉的代价见 2026-08-14 X3NEW-2739 实证 —— 边缘气泡的脚手架顺带在 `UITownMain.prefab` 上写了 3 条与需求无关的覆写，其中 `Root/Tips(TFWText).m_Enabled=0` 让建造队列第二格的倒计时**在线上不显示了 11 天**，最后靠另一个人排查才发现（成因见 §3「改现有 prefab 的落盘方式」）。⚠️ **这条是人工目检，已实证会漏 —— 别把它当唯一防线**：本条 2026-08-25 入档，**08-26 就复发了同类**（`9ebe941` 禁掉 `UIIdleWeaponList/Title` 的 TFWText，而那次 diff 只有 149 行、人工完全审得过来）。所以「禁用组件」这一类改走**步骤 4 的 `check_prefab_diff.py` 做机械兜底**，本条只负责脚本覆盖不到的其余两堆（临时改动、他人改动、图集自动收集）
   - [ ] 提交只 add 成品+脚手架，**别 git add -A**（仓库常有他人未提交改动）；脚手架随功能分支提交便于迭代，合入 dev 前删除
   - [ ] **删脚手架前先抢救它注释里的坑** —— 判据一句话：**这条注释描述的问题，脚手架删掉后还会不会继续存在？** 会 → 迁进 [troubleshooting.md](references/troubleshooting.md) 对应组再删。实证：`_MOGen/MealGalleryEntryMovePatcher.cs` 用 4 行注释警告「prefab 里有两个同名 `BtnMealGallery`，按名字搜会改中残留那个 —— 表现就是『改了没反应』（2026-08-26 踩到过一次：连着两次都改在残留节点上）」。**警告写在待删文件里，而它警告的孤儿节点永久留在 prefab 里** —— 知识与问题的寿命错配，删脚手架等于销毁经验
   - [ ] **回写本 skill**（详见 [references/skill-maintenance.md](references/skill-maintenance.md)）：本次新解剖的契约 → `references/precedent-*.md`；新踩的坑 → [references/troubleshooting.md](references/troubleshooting.md) 对应组（不属于现有 6 组则新开一组，并同步 §4 索引表）；新自查项 → 步骤 5 清单。**没有增量也要显式确认"无增量"**

## 2. 契约清单索引

| 元素类型 | 详情文件 | 先例 | 一句话要点 |
|---|---|---|---|
| 页签（Tab） | [references/precedent-tab.md](references/precedent-tab.md) | UIRecharge.UIRechargeTab | 容器 gridRoot 显式赋值 + 子节点顺序 Normal→Select→Red + tab 三件套 |
| 进度宝箱条 | [references/precedent-chest.md](references/precedent-chest.md) | UIActvDailyRank.ClassBoxItem | 三态刷新 effectroot/box_close/box_open + EffectDisplay 勿手建 EffectRoot |
| 文本属性 | [references/precedent-text.md](references/precedent-text.md) | 三个 prefab 扫描，绝大多数同构 | 基线 Wrap+Truncate+BestFit（max=设计字号） |
| 锚定与嵌入让位 | [references/precedent-anchor.md](references/precedent-anchor.md) | UIRecharge 顶层 | 商城嵌入页顶 inset 112 / 底 inset 212 |
| 按钮与文案复用 | [references/button-catalog.md](references/button-catalog.md) | UIBtnPurchase / UIBtnPriceGreen | 296×100 价格系；文案 key 先查再新增 |
| 安全区 Root | [references/precedent-safearea.md](references/precedent-safearea.md) | UIActvDiamondRebate + 14+ Activity | 顶层 immediate child `Root` 挂 `TFW.UISafeArea`，非全屏 UI 元素放 Root 下让位刘海屏 |
| 按钮交互三件套 | [references/precedent-button-interaction.md](references/precedent-button-interaction.md) | UICombinationPack.BtnBuyAll | Btn 节点挂 `EventTriggerListener` + `ButtonScale`（前者运行时会自动补挂，**但设计期必挂** —— 不挂会被 `CheckAndFixData` 删掉导出记录）；UISaveData `Type: EventTriggerListener` → codegen 生成 `mBtnXxx: GameObject` + `UIHelper.AddListener(..., OnBtnXxxTrigger, out mBtnXxx)` + 业务实现 `OnBtnXxxTrigger` |
| LoopScrollRect 列表 | [references/precedent-loop-scroll.md](references/precedent-loop-scroll.md) | ActvTaskTemplate + 10+ Activity | Content 必挂 `Horizontal/Vertical/GridLayoutGroup`（LoopLayoutAdapter 依赖）；template 优先复用 `UIItemTemplate.prefab` `PrefabUtility.InstantiatePrefab` + SetActive(false) + `mLoopScroll.Create<UIItemTemplate>(mGo..., ProvideData, WidgetContainer)`；namespace 在 `UnityEngine.UI` 非 `Extensions` |
| 一键全购横幅 | [references/precedent-buyall-banner.md](references/precedent-buyall-banner.md) | UICombinationPack / UIMultiTierPack / UIMemoryCardTierPack / UIRechargeDailyPack | **先判机制再选做法**：`isBuyAll`（链式礼包）必须自建按钮，`dailyPackIds`（每日特惠）才可复用 `UIBtnPurchase` —— 全购包 `Content` 为空、只有服务端 BuyAll 分支才逐档发奖，不带 `isBuyAll` 下单会**付款零到账** |

| **效果图性质分诊**（非元素契约，是**动手拼之前**的前置步骤） | [references/precedent-mockup-triage.md](references/precedent-mockup-triage.md) | UIWonderGoddessGallery（X3NEW-619） | 拿到「效果图 + 切图包」先跑像素分诊（背景众数色 + 非背景像素占比），判断它是**照拼美术的依据**还是**只取坐标的骨架** —— 别把元素抽取后的纯白残留图当设计底色拼进 prefab |

新元素类型的契约先按 [references/skill-maintenance.md](references/skill-maintenance.md) 判据决定是否沉淀；沉淀后追加到本表。**追加不是可选项**：`precedent-mockup-triage.md` 曾长期不在本表且全仓 0 处引用，只能靠 `ls references/` 才撞得见；`scripts/check_savedata_paths.py` 同病 —— 它已挂进 pre-commit 自动跑，却在本文 0 提及。**孤儿脚本比孤儿文档更糟：它是一份"已实现、在跑、但没人知道"的能力。** 复核（在本 skill 目录下跑，应无输出）：

```bash
for f in references/*.md scripts/*.py; do
  [ "$(grep -c "$(basename "$f")" SKILL.md)" = 0 ] && echo "孤儿: $f"
done
```

## 3. 无头工具链

### 3.0 先选传输层：动 Unity 就走 UnityMCP，别默认写脚手架

**判据（动手前先过）**：

| 要做的事 | 走什么 |
|---|---|
| **改** Unity 内的任何东西（建节点、改组件、存 prefab、跑 codegen、登记 DK、导特效） | **UnityMCP** |
| 读**布局结果**：rect / position / LayoutGroup 排布 / ContentSizeFitter 撑开后的尺寸 / BestFit 实际字号 / 渲染结果 | **UnityMCP**（或实例化后取，见 §4 对应行）—— 这些**不在序列化里**，YAML 读不到 |
| 读**静态序列化值**：节点树与命名、`m_SizeDelta` / `m_Anchor*` / `m_Pivot` 原始值、颜色、字号、sprite / font 引用、粒子参数 | 本地解析 YAML 可靠（`dump_fx_prefab.py` 即走这条），但**结构名必须与 Unity 侧交叉核对一次**（prefab 是活文件，见 §4） |
| 只是产预览 HTML / 出图 / 写文档，**且不要求与 Unity 内一致**（⚠️ 给工程内已有界面 / 场景做动效预览**不属于**这一行，见下方铁律） | 不需要 Unity，本地做 |
| 预览 HTML **要求与 prefab 1:1 对位** | 坐标走「布局结果」那一行取真值，颜色 / 字号 / sprite 可走静态值 |

#### 🔴 铁律：给工程内已有界面 / 场景加动效，第一优先级是复刻真实界面

**只要动效的宿主是工程里已经存在的界面或场景**（哪怕只给其中一个控件加动效），预览就**必须**建立在工程本体之上，没有"先做个简化版看感觉"这一档：

1. **布局走 UnityMCP 取真值** —— 在 Unity 内 `PrefabUtility.InstantiatePrefab` 到 1080×1920 Canvas，`ForceRebuildLayoutImmediate` 后遍历 dump（节点树 / rect / 坐标 / active / sprite 路径 / 文本 / 字号 / 颜色）。⚠️ **坐标用 `localPosition` 链式累加**再按 pivot 换算成中心点，**别用 anchor/pivot 公式手推** —— 那套对 stretch 节点直接算错（实证 2026-09-16：`Root` 被算成 (540,-960)，真值 (0,0)）。
2. **贴图用工程本体的那一张** —— 从 dump 里的 `AssetDatabase.GetAssetPath(img.sprite)` 拿路径读原图内嵌，**不要按名字猜、不要拿"同类通用件"顶替**。实证 2026-09-16：主界面 `BtnChallenge` 虽然嵌套 `ButtonYellowBig.prefab`，但实例**覆写了 sprite** 为 `AbyssMainChallengeBtn.png`；照源 prefab 取到的 `img_ck_anniu_shilian_1.png` 根本不是玩家看到的那张。
3. **整个界面都要摆出来，不能只摆动效那一个控件** —— 动效好不好看取决于它在**完整画面**里的份量：同屏还有什么在动、周围元素多密、按钮在整屏里占多大。只给一个孤立控件配自绘背景，等于把 `ui-ux-review` A.1（同屏同时运动元素 ≤2）这类判据架空了。
4. **运行时才生成的内容按代码规则补齐** —— 列表 / 循环格子 prefab 里通常只有一个模板（如关卡条 `LevelUnit`），要照业务代码的窗口规则铺够（深渊关卡条：`WINDOW_NUM=7`、格 116 + 间距 30、以 `DisplayLevel` 为中心）。
5. **复刻不到的部分显式列出来** —— 别让人误以为预览是全貌。典型漏项：另一个界面负责的顶部资源条、2D 场景层、工程自定义字体、shader 效果。

**判据一句话**：预览页里出现了任何**我自己编的**位置、尺寸或图片，而工程里其实有对应物 —— 就是没做到位，退回第 1 步。

**这张表的分界线就是本次翻车点**：我把「布局结果」当成「静态序列化值」，在 prefab asset 上读 `RectTransform`
并手推 anchor/pivot，结果坐标差 100~300px，还据此误报了四处不存在的版面冲突。
`m_SizeDelta` 是**序列化输入**，`rect` 是**布局输出**，两者不是一回事。

**但「YAML 全不可信」是过度简化 —— 分维度看**（2026-08-27 Unity 实测 `UIRecharge.prefab`，同一批节点在 asset 上读 vs `InstantiatePrefab` 后读）：

| 维度类型 | asset 上的 `rect` | 实例化后的 `rect` | 结论 |
|---|---|---|---|
| **拉伸维度**（`anchorMin.x != anchorMax.x`） | `Top.width=0`、`TabScroll.width=-200` | `Top.width=1080`、`TabScroll.width=880` | **完全失真**，必须走 Unity |
| **点锚定维度**（`anchorMin.y == anchorMax.y`） | `Top.height=112`、`BgDown.height=140` | `112` / `140`（**一致**） | YAML 可直接用 |
| `m_SizeDelta`（任何维度） | `(0,112)` / `(-200,200)` | 与 asset **逐字相同** | 它是输入，不随布局变 |

即：**拉伸维度上 `rect = 父级尺寸 + sizeDelta`**（`TabScroll` 实测 `1080 + (-200) = 880` 精确吻合），而 asset 状态下父级尺寸为 0，所以读到的就是 `sizeDelta` 本身。**判据：先看 `anchorMin/Max` 该维度是否相等 —— 相等就能从 YAML 直接读，不等就必须实例化。** 根节点两个维度都失真（`rect` 全 0、`position` 全 0），这是 §4-E 那条「asset 上读到的值不可信」的来源，但它**只对根节点与拉伸维度成立**。

⚠️ **这张表只管 `rect`，别推广到 `position`** —— 实例化能修好 `rect`，**修不好 transform 位置**：§4-E 有一条实测记载「EditMode 实例上 `GetWorldCorners` 四角全 0 / `rt.position` 所有节点都返回 canvas 中心，而同一趟里 `rect.width/height` 是正确值」。**要尺寸就读 `rect`，要位置真值得让用户 Play 一次**（该条另给了两条替代路径与自验要求）。

本工程两个 MCP 桥都在 `client/Packages/manifest.json` 里（实证 2026-08-10）：
`com.coplaydev.unity-mcp`（MCPForUnity，提供 `manage_gameobject` / `manage_prefabs` / `manage_asset` /
`execute_menu_item` / `unity_reflect` / `mcpforunity://editor/state` 这类工具）与
`com.tfw.unity-editor-debug-mcp`（HTTP，`client.py` 的 `invoke` / `invoke-chain` / `recompile`）。

**UnityMCP 工具没出现在会话里时，先让用户接上，不要默默退化。** Unity 侧包装好 ≠ Claude 侧已注册 ——
`.mcp.json` / `~/.claude.json` 的 `mcpServers` 里没有它就是没注册。让用户在 Unity 的 MCP for Unity 窗口点
**Auto Configure**（按当前包版本写正确的 `uvx --from <git-url> mcp-for-unity`），比手写 `.mcp.json` 稳，
且 `.mcp.json` 是提交进仓库的共享配置、该由用户决定。

**用户明确要求“不调用 MCP”时，禁止擅自改用 Computer Use / 桌面自动化。** 只按用户明确指定的本地
编辑或提交流程执行；若目标修改尚未落盘，先说明事实，再在用户授权范围内完成最小仓库修改。

**为什么这条是硬判据**（2026-08-10 实证的代价）：退化成"写一次性 Editor 脚本 + `client.py` 驱动"要付
asmdef GUID 引用、编译等待、domain reload 连接拒、`ExecuteMenuItem` 找不到菜单、脚手架反复加删这一整套成本；
而 `client.py` 的 `invoke-chain` 每次只能取一个标量，拿一棵 25 节点的树要 ~50 次往返，
`eval` 更只是个表达式解析器（`1+1` 都报 `无法识别字符 '+'`）。同一件事用 UnityMCP 是几次工具调用。

**只有 UnityMCP 确实不可用、且用户明确要求继续**时，才走下面的脚手架路线。

- **脚手架结构**：`Assets/_X/Editor/{X.Editor.asmdef, XBuilder.cs, XResDump.cs}`。asmdef 引用必须走 GUID（**写程序集名字符串不解析 → CS0246**），常用 GUID 见 [references/asmdef-guids.md](references/asmdef-guids.md)。
- **改现有 prefab 的落盘方式 —— ⛔ 别默认用全量 load-save**（分界线：**改属性有替代，加结构没有** —— 对应下面第 1 条与第 4 条，别把两者混为一谈）：`PrefabUtility.LoadPrefabContents(path)` 会把整个界面实例化到临时场景，组件的 `Awake` / `OnEnable` / `OnValidate` **真的会执行**（工程内 `UIParticle` 就带 `[ExecuteAlways]`）。但那是个**残缺环境** —— 没有 Canvas 布局、没加载语言表、没有运行时初始化顺序，组件据此算出的值会直接写进序列化字段（`TFWText.Awake()` 就直接改 `m_Text`，`Slider.UpdateVisuals()` 会重算 fillRect 的 anchor）。紧跟着的 `SaveAsPrefabAsset` 保存的**不是「你改了什么」而是「此刻内存里是什么样」**，于是你没打算碰的节点也被按运行态覆盖了 —— 这个差集就是误伤面。按场景选：
  - **只改少数属性** → 在 asset 上直接改（`LoadAssetAtPath` + `SetDirty`），或用 `PrefabUtility.RevertPropertyOverride` 定点回滚，**全程不实例化**。实证对比：同一处修复走 load-save 得到 `+11/-1`（多出的 `m_AnchorMax` 来自 `Slider.UpdateVisuals` 重算 `UIPirateInvasionWarning` 的 fillRect），走 asset 直改是干净的 `0 增 5 删`
  - **新建 prefab** → 从零 `new GameObject` 造出 root 再 `SaveAsPrefabAsset` 到**新路径**是安全的，因为 root 里没有别人的东西（`Assets/Editor/FxBuilder/FxBuilder.cs` 即走这条）
  - **确实需要整棵树的编辑上下文** → 回到 §3.0 第一行的判据，走 UnityMCP `manage_prefabs` / `manage_gameobject`
  - **往现有 prefab 加新节点树**（结构新增，且 UnityMCP 不可用）→ **本工程目前没有安全替代，此处不是「禁止」而是「允许但必须配三条约束」**。在 `LoadAssetAtPath` 拿到的 asset 图上直接建结构未经本工程验证；工程惯例就是 load-save —— 实证先例 `client/Assets/GameMainLogicEditor/Tools/SirenTracking/Editor/SirenTrackingPrefabBuilder.cs` 的 **5 处结构新增全走这条**，且每处都配齐 `LoadPrefabContents` → 改 → `SaveAsPrefabAsset` → `UnloadPrefabContents`（2026-08-27 基线；复核：`grep -c "LoadPrefabContents" <该文件>`）。三条约束：① Builder 里只允许 `new GameObject` / `SetParent` 建**自己的**子树，**一个既有节点的字段都不碰**；② 落盘后**立刻**跑 §1 步骤 4 的 `check_prefab_diff.py`；③ 人工**点名**核对同 prefab 内既有的可见 `TFWText` / `TFWImage` 有没有被顺带改写 —— 三起事故禁的全是这类。**少任何一条，这条路就退回「禁止」**：约束才是它与上面那条禁令的区别，不是场景特殊就自动豁免。
  - 无论走哪条，落盘后**都要对 diff**（走 §1 步骤 4 的 `check_prefab_diff.py`，别留到步骤 6 靠肉眼）。工程内 `LoadPrefabContents` 与 `SaveAsPrefabAsset` 都是**大面积既有用法**（复核：`grep -rl "LoadPrefabContents" client/Assets --include=*.cs | wc -l`，另一个同理），别因为「大家都这么写」就默认它对你的场景也安全
  - ⚠️ **选对手段 ≠ 作用域受控 —— 这是两层不同的约束，上面那几条只管第一层**。本节的禁令防的是「工具自身会坏事」（残缺环境算出的值被回存）；防不了「工具做的事比你想的多」。实证：`9ebe941` 用的是本节推荐的 `RevertObjectOverride`（完全正确的手段），照样顺带禁掉了 `UIIdleWeaponList/Title` 的 TFWText，让标题在界面上消失。**所以手段选对之后，作用域仍然必须单独验一遍**（§1 步骤 4）
- **驱动**：`python .claude/skills/DebugUtils/scripts/client.py --port <port> invoke --type "XBuilder, X.Editor" --member BuildAll --kind call`（静态方法直调；ExecuteMenuItem 无头不可靠；**独立 asmdef 的类型必须带程序集限定名**，裸类型名 ResolveType 解析不到）。
- **时序铁律**：
  - `recompile` 报"编译成功 ~3s" = 旧快照假成功（真编译 ~26s）；Edit 落盘后首次 recompile 常拿旧集合，**再跑一次以真编译耗时为准**。
  - recompile 后立刻 invoke 常撞 domain reload（连接拒 WinError 10061 / 跑旧程序集生成旧结构）→ **等 30s+，失败自动重试一次** 的调用模式。
  - Editor.log 是累积的，判定当前编译错误用「先记行数，recompile 后只看新增」。
  - **domain reload 是否发生 ≠ dll 是否更新**：dll mtime 只证明编译；判定 domain 是否加载新代码用两条 ——（1）`unity_reflect search <新类>` 命中新 assembly；（2）`ReadMcpResourceTool mcpforunity://editor/state → last_domain_reload_after_unix_ms` 晚于源文件编辑时间。
  - **触发 domain reload 术**：`refresh_unity` 只请求刷新不保证 reload。可靠触发法：改 asmdef 内容（改 references 或加 dummy 键如 `_touch: v1`）→ Unity 认为 assembly 结构变了强制 relink；次之 touch 源 script 加空注释；`compile: request` 只是提交编译请求，reload 由 Unity 生命周期决定。
  - **全域封锁**：项目中任一 assembly 编译失败 → Unity 跳过全域 domain reload → 你的新 assembly 即使编好了也不加载 → `[MenuItem]` 未注册。**开工前必先 `read_console types=error` 扫全项目 error**，别等自己 Menu 失败了才回头查。⛔ **定位到阻塞源后只修自己引入的那部分**：若挡路的是别人的脚手架或别人未提交的改动，把情况报给用户由他处置，或先把自己的脚手架撤出来绕开 —— **不要替他补 asmdef reference、不要给他的主类加空 stub**。他 working tree 里的每一行都可能是有意准备的中间产物，你改了他不会知道（根 [`CLAUDE.md`](../../../../CLAUDE.md) §7）。撤自己的东西可逆，改别人的不可逆。
- **验证双通道**：XResDump 运行时 dump（层级 / 组件 / sizeDelta / anchoredPosition / sprite / 文本）＋ prefab YAML python 解析（`--- !u!<class> &<fileID>` 切块 → anchor 向量 / m_IsActive / languageKey / 序列化引用 / 嵌套 prefab 的 m_Modifications）。**嵌套 prefab 实例的名字在 modifications 里，纯 grep `m_Name` 看不到**（X3NEW-1388 曾因此误判列内没按钮而重复添加）。
- **UI codegen 衔接**（完整流程见 UICombinationPack 参考实现）：`Auto_*.cs` 由 UISaveData + CustomTemplateRunner 生成，`[Identifier]` = Name 含子目录前缀的 unchecked int32 哈希；EventTriggerListener 类型在 Assembly-CSharp-Editor 引不到，按钮点击走 GameObject 导出 + 业务 OnLoad 手挂；**`UISaveData.Save()` 有两个全表副作用，改任何共享 SaveData 前必须知道**（2026-08-05 UIMain 实证）：① `CheckRepeatedName()` 会**改写 `compData.Name` 并持久化**（重名的加 `_Index` 后缀，会累积：`Txt0` → `Txt00`）；② 会把**全表过期 LocalID 矫正成 prefab 当前真实 fileID**——UIMain 实测一次 Save 矫正了 **20 条**漂移（漂移集中在嵌套 prefab 实例内部节点，嵌套 prefab 更新时其 fileID 重分配）。**LocalID 漂移不影响运行时**（`GeneCode` 产物用相对路径 `FindByFullPath` 查找，不用 LocalID；LocalID 只供 `CheckAndFixData` 追踪节点移动），所以矫正是净收益，但**它会让你的 diff 里出现大量与本次任务无关的 LocalID 变动**。→ **审 SaveData 的 diff 必须看 `LocalID` 行，别只 grep `Name:` 或只看 `--stat`**（否则会像本次一样，20 条改动从第一次 codegen 起就存在却一直没被发现）。对账方法：Editor 内遍历 prefab 导出「相对路径 → `TryGetGUIDAndLocalFileIdentifier`」清单，与 SaveData 的 (Path, LocalID) 逐条比对。

**`UISaveData.Save` 仅文件不存在时 CreateAsset**，改导出须先删旧 .asset 再 Save。**例外——给已存在的多 Part 共享 SaveData（如 UIMain.asset，60+ 条目）做增量导出时禁止 delete-recreate**：`LoadAssetAtPath<UISaveData>` → `AllData.Insert(新 UINodeData)` → `data.Save()` 即完成落盘 + 全量 codegen（2026-08-05 GTGen 宝山龟 HUD 入口实证：3 条插入，Auto 产物 diff 精确零涟漪；`LocalID` = 节点 **RectTransform** 的 fileID，取自已保存的 prefab asset 而非 LoadPrefabContents 实例）。
- **新窗口 codegen 后必跑 UI 类型注册**：`Auto_*.cs` 生成只解决编译，`WndMgr` 侧的 `Identifier→Type` 映射在 `Assets/Scripts/AutoScan/UITypeAutoRegisterGen.cs`，要跑 `invoke --type "AutoScan.AutoScanner, GameMainLogic.Editor" --member ScanAndGen`（等价菜单 `Tools/AutoScan/ScanAndGen`）才会追加 `{<Identifier>, typeof(UI.UIXxx)}`。它同时会重写 `BsonAutoRegisterGen.cs` / `TypeAutoRegisterGen.cs` —— 这三个都是**全项目扫描产物**（各数百行，**随项目增长持续变大，别记也别信具体行数** —— 旧版写死的 700 / 730 / 312 已经漂了），内容取决于你本地工作区当时有什么。**跑完对一遍 diff：只应出现与本次改动相关的条目**；多出来的类型说明工作区带了别人的东西（未删的他人脚手架、刚 merge 进来的分支），别顺手一起提交上去。

## 4. 常见错误 —— 分类索引

具体的「错误 → 规避」条目**全部**下沉到 **[references/troubleshooting.md](references/troubleshooting.md)**，本节只留分组索引。撞到问题时按下表定位到组，**再去查那一组** —— 一次任务通常只会撞 2~3 条，把全部条目放主文件等于每次都为用不上的几十条付 token。

> ⚠️ **回写纪律：新坑只加进 `troubleshooting.md` 对应组，别往本节表格里塞具体条目** —— 本节曾因此长期携带 **60 条**与 reference 重复的内容（2026-08-27 清理）。「条数」列是快照，复核命令见 reference 头部。

| 组 | 什么时候查它 | 条数 |
|---|---|---|
| **A. 工具链与时序** | 编译 / domain reload / invoke 相关的一切失败：CS0246 找不到类型、recompile 假成功与假失败、`WinError 10061` 连接拒、`TypeAccessException`、`[MenuItem]` 没注册、Unity 失焦挂起、protogen | 24 |
| **B. 契约与元素来源** | 拿不准「这节点该叫什么 / 排第几个 / 该不该存在」—— 命名与兄弟顺序是契约不是风格，元素来源是 PRD 不是先例 | 5 |
| **C. codegen 与 UISaveData** | `Auto_*.cs` 没生成、字段名带数字后缀、`[Identifier(0)]` 死窗口、给现有窗口追加导出条目、手改 Auto 类 | 15 |
| **D. 组件与视觉** | 建好了但画面不对：整个节点不渲染、字体缺失、文本溢出、渐变方向错、描边变光环、LayoutGroup 缺失、贴图导入设置 | 20 |
| **E. 验证方法论** | 「我读到的值到底可不可信」—— 自制 YAML 解析、布局真值、EditMode 位置失真、多 worktree、双通道复核、自查脚本假阴性 | 17 |
| **F. 动效与 HTML 预览** | DOTween vs AnimationClip 选型、无头环境动画不推进、缓动 t 未 clamp 致元素翻转、按钮态截不到、动效累积偏移、预览页粒子残留 | 7 |
| **G. 落盘与共享文件污染** | **这组不是出了问题才查，是落盘前主动过一遍** —— 问「这次操作会不会碰到无关文件」：`SaveAssets` 全局落盘、Apply 写回源 prefab、Play 模式改 ScriptableObject 不回滚、新导 png 被图集自动收集、LFS pointer 被覆盖、**组件被顺带禁用**（本组唯一会直接坑到线上玩家的一条，已连发三次，有脚本可查见 §1 步骤 4） | 7 |

**症状横跨两组时先查 E** —— 「读到的值不可信」会伪装成其他任何一类故障（误判「节点不存在」、误报 anchor 落盘被改写、自查脚本报无问题而产物一行没执行，E 组里都有实证），据错值去「修」问题会连续空转好几轮。

**G 组和其他组的用法不同**：A~F 是「撞到症状 → 反查规避」，G 是「动手前 → 预防」。它对应的症状只有一个 —— `git diff` 里出现你没打算改的东西 —— 所以它天然配对 §1 步骤 6 的第一项（审 diff 分三堆：我的产物 / 我的临时改动 / 我没碰过的）。

## 5. 持续沉淀

每次用本 skill 造完一个界面，收尾时按 [references/skill-maintenance.md](references/skill-maintenance.md) 回写增量：契约进 `references/precedent-*.md`（并追加到 §2 索引），坑进 [references/troubleshooting.md](references/troubleshooting.md) 对应组（新开组要同步 §4 索引），工具链新判别进 §3；**无增量也显式声明"本次无新增"**。
