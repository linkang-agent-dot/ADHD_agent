---
name: reference_x3_unity_mcp
description: X3 客户端工程的 unity-mcp（Unity 自动化 MCP）现状与 Windows 起法
metadata: 
  node_type: memory
  type: reference
  originSessionId: b2f737cc-3f63-4bec-a64b-fe41d0162e6e
  modified: 2026-07-24T10:17:17.510Z
---

X3 客户端 Unity 工程可用 **unity-mcp**（CoplayDev）做 Unity Editor 自动化，做 X3 客户端 GUI / prefab / 资源类活时可考虑走它。

**现状（2026-06-18 诊断）**：
- 包**已装**：`C:\x3-project\client\Packages\manifest.json` 已有 `com.coplaydev.unity-mcp`（无需再 Package Manager Add）。工程另有内部包 `com.tfw.unity-editor-debug-mcp`。
- **uv 已装**：`C:\Users\linkang\.local\bin\uv.exe`（0.11.21，官方装法 `irm https://astral.sh/uv/install.ps1 | iex`，**Windows 不能用 brew**）。uv 自带独立 Python，本机系统 Python 3.14 不影响。
- Unity 版本 2022.3.61f1c1。

**架构（关键，别被网传 Mac 指引误导）**：包里**只有 Unity C# 侧（Editor/Runtime），不含 Python server**；server 走 `uvx` 从 **PyPI** 现拉现跑（不是 git clone，避免 Windows 长路径）。Unity 窗口的「Register with Claude Code」本质就是跑 `claude mcp add`（见包内 `Editor/Clients/Configurators/ClaudeCodeConfigurator.cs` + `McpClientConfiguratorBase.cs:905`）。cc 要看到 server 只需注册成功，**Unity 不开也能连上**；但要工具真能操作 Unity，必须 Unity 开着且 **Bridge=Running**。

**✅ 已验证可用的注册法（2026-06-18，绕开 Unity 窗口，直接命令行）**：
```powershell
cd C:\x3-project
claude mcp add --scope local --transport stdio UnityMCP -- "C:\Users\linkang\.local\bin\uvx.exe" --prerelease explicit --from "mcpforunityserver>=0.0.0a0" mcp-for-unity
```
- 包名固定 `mcp-for-unity`；`--from` 源由包版本决定：**预发布版(如9.7.2-beta.4)→`--prerelease explicit --from mcpforunityserver>=0.0.0a0`**；正式版→`--from mcpforunityserver==<版本>`（逻辑在 `Editor/Helpers/AssetPathUtility.cs:213 GetMcpServerPackageSource`）。
- `--scope local` 写进 `~\.claude.json` 的 `projects["C:/x3-project"].mcpServers`（绑该工程，非全局）。撤销：`claude mcp remove UnityMCP`（在 `C:\x3-project` 下）。
- 冒烟验证：`uvx ... mcp-for-unity --help` 能输出 usage = PyPI 通+server 启得来。

**用起来 2 步**：
1. **必须在工程根 `C:\x3-project` 起 cc**（local scope 绑这；在 `client` 子目录或 `C:\Users\linkang` 起都看不到）；`/mcp` 应见 UnityMCP。
2. Unity 开 `C:\x3-project\client` 工程即可——**stdio 模式 bridge 自动启动，无需手动开**。

**⚠️ 9.7.2-beta.4 窗口纠正（README 老了，别照它找）**：这版是组件式 UI，**没有「Unity Bridge / Start Bridge」模块/按钮**（那是旧版或 HTTP 模式说法）。stdio 传输 bridge 永远自动起（代码 `McpAdvancedSection.cs:173` "stdio always auto-starts"）。窗口里只看**连接区的状态点+文字**：`No Session`=还没 cc 连上(正常初始态，非故障)、`Session Active(xxx)`=已连、`Resuming...`=重连中。cc 在 `C:\x3-project` 起、`/mcp` 连上的瞬间状态变绿。即「没看到 Bridge 模块」是正常，不是装错。

**✅ 全程实测结论（2026-06-18~19，已跑通到 Connected）**：
- **scope 绑 git 根**：`--scope local` 注册在 `C:\x3-project`，但实际绑的是**git 仓根**，子目录 `client`（Unity 工程真身）里 `claude mcp list` 照样 `✔ Connected`，**无需在 /client 重复注册**（重注册会报 "already exists"）。所以 cc 在 `C:\x3-project` 或 `C:\x3-project\client` 起都能用。
- **红点 No Session = 正常态，不是故障**：Unity 窗口的绿点(`Session Active`)只在**有一个 cc 交互会话正活着连 Unity**时才亮；没开 cc 会话时就是红点 `No Session`。判断装没装好别看这红点，看 `claude mcp list` 出 `✔ Connected` 即成。开个 `claude` 交互会话挂着 → 窗口自动变绿。
- **窗口默认 Transport=HTTPLocal，必须手动切 `Stdio`** 才跟 CLI 注册的 stdio 对齐（切完显示 Unity Socket Port 如 6400；stdio 不用点 Start Session/Start Server）。窗口 Client Configuration 区可无视（CLI 已注册）。

**踩坑**：`.mcp.json`（项目根）只有 gitlab、没 unity；全局/项目 mcpServers 默认全空——「看不到」99% 是**根本没注册成功** + **transport 没对齐(窗口默认HTTP vs 注册stdio)**，不是 Unity 没装。包文件夹名带短 hash（`com.coplaydev.unity-mcp@e6d5df7bd1`）不含 "coplay" 全称，glob 用 `*coplay*` 能中、`*unity-mcp*` 反而中不了。

**📍 起 cc 的目录铁律（每次开新 MCP 会话先做）**：UnityMCP 是 **local scope**，写在 `~\.claude.json` 的 `projects["C:/x3-project"].mcpServers`，绑定 **git 仓根**。所以 `cd C:\x3-project`（或子目录 `C:\x3-project\client`）起 `claude` 都能 `/mcp` 看到 UnityMCP（绑 git 根，两处通用，别重注册=报 already exists）；在 `C:\Users\linkang` 等其他目录起**看不到**。要工具真操作 Unity：Unity 开 `client` 工程 + 窗口 Transport 切 `Stdio`（默认 HTTPLocal 不对齐）；红点 `No Session` 是正常初始态，cc 连上瞬间变绿。

**📸 运行时截图取证手法（验证「UI 真显示」用，2026-06-19 实战沉淀）**：验证某功能弹窗/界面**真显示在屏上**时，eval 读不到「当前已显示窗口集合」（`m_AllShownUI` 是 X2 字段，X3 没有；`WndMgr.Get` 要 Type/泛型，eval 给不了）——此时唯一手段是**截游戏画面**。走 `DebugUtils/scripts/client.py`（脚本已在仓，不依赖任何注册 skill），Bash 直接调：
```bash
cd /c/x3-project/client
python "../.claude/skills/DebugUtils/scripts/client.py" invoke --type UnityEngine.ScreenCapture --member CaptureScreenshot --kind call --args "<输出png路径>"
python "../.claude/skills/DebugUtils/scripts/client.py" eval --code "1+1"   # 空转一帧逼截图刷盘(CaptureScreenshot是帧末异步写文件,不tick一帧文件落不下来)
```
- 这是**单帧 PNG**，不是录屏；在不同状态各截一张串起来看像录屏，实为逐节点取证。
- 取证分两层：① 代码路径跑通(dedup key/flag/日志) ② UI 真显示(截图)。dedup=1 只证明「PushActivityPanel 推了窗入队」，X3 `WndMgr.Push` 是**队列式**，推窗≠立即显示(可能排在引导奖励等弹窗后)，所以截图才是显示层铁证。后来 `x3-feature-test` skill 第7步就是把此法固化。

**⚠️ Edit 模式自测的硬天花板(2026-06-26 派子agent自测220实测)**：DebugUtils 桥能连 Editor、反射求值正常(`Application.isPlaying`/`Time.frameCount` 等只读静态都读得到),但 **Editor 没进 Play 模式时**：①**无运行时**→`NetManager`(`Singleton<NetManager>`)单例**未实例化**,`Instance/RawInstance` 反射 "Member not found"→**读不到客户端连的环境(dev/beta)和 serverId**(连接信息只在运行时 `NetManager._address/_port`);②**无 Game View 渲染**→`ScreenCapture.CaptureScreenshot` 调用返回 ok 但 **PNG 永不落盘**(即便 tick 多帧),截图取证全废;③进不到任何 UI/界面→活动/礼包/奖励类**运行时验证一概够不到**。**结论:要做"某服运行时/界面/奖励"自测,必须先让 Editor 进 Play 并用测试账号登录到目标服(会改现场,需先确认)。光连桥+Edit模式只能验"桥通+是哪个工程",验不了任何服务端/运行时的东西。** 另:eval 表达式解析器**不认算术运算符 `+` 等**(报 FormatException),只能成员访问/属性读/静态方法调用,别写 `1+1`。继承自泛型基类 `Singleton<T>` 的静态 `Instance` 也解析不了(需 invoke-chain 或具体实例字段)。

**✅ Play 模式下 eval 查「连的哪个服/哪个玩家」固定姿势（2026-07-22 源码复核）**：优先读 `Logic.G.ServerID`（当前登录服，`G.cs` 的静态属性）+ `Logic.G.PlayerID`（当前玩家 ID）；先断言 `Logic.G.PlayerID > 0`，否则只代表 Editor/桥在线、玩家尚未登录。G 类必须带 `Logic.` 全限定（裸 `G.Player` 报"无法解析类型起点"）。本会话不在 x3-project 目录起也能用——DebugUtils 桥走 client.py，不依赖 MCP local scope。

**✅ DebugUtils 桥 `recompile` 验代码改动能否编译（不进 Play，2026-07-24 士兵装备服龄门 T2 实测）**：验"某处代码/生成码改动 Unity 整体编译过不过"不用进 Play、不用开第二个 editor——`python "../.claude/skills/DebugUtils/scripts/client.py" recompile --timeout 180` 会触发脚本重编译并等完成，返回 `{success:bool, hasErrors:bool, compilationTime:秒, message}`。手法：把改动落到 .cs（如往 `FunctionType.cs` 插一个枚举成员）→ recompile → 看 `hasErrors:false` = 编译过 → `git checkout` 还原 → 再 recompile 回基线。CSSharedHotfix 这类 hotfix 程序集重编译 ~120s（会超单次 120s 前台超时，跑进后台等通知即可）。纯加法且无引用的枚举成员编译必过,是低风险可逆验证。

**⚠️⚠️ 验"配置分支的运行时/T4"必须对齐基线:开着的 client editor 基线常≠配置分支基线（2026-07-24 血泪）**：X3 配置分支多基于 gdconfig `dev`,但手头开着的 client 工程常在 `dev_festival`（节日线）。二者**分叉极大**——实测 client `dev` vs `dev_festival` **6485 文件不同(5972 在 Assets)** → 把开着的 dev_festival editor 切到 dev 基线 = 近 6000 资源重导入,不现实；且 gdconfig `dev` vs `dev_festival` 的 ActvOnline 差 **391/399 行**,基于 dev 导的 bytes 硬盖 dev_festival 会破坏其节日活动。**结论:dev 基线的配置分支,其运行时/Play-mode(T4)必须在 dev 基线的 client 上跑,不能借用 dev_festival 的 editor**。先例 `talent-awaken-gate-35d`(35天门)的 client 同名分支就是**基于 client `dev`** 建的——这是"配置分支→client 同名分支带配置制品"的标准模式,新配置分支照建。**怎么建+填充(2026-07-24 士兵装备实操)**:① `cd x3-project && git branch <name> origin/dev && git push origin <name>`(只建 ref+push,不 checkout,不碰当前分支/WIP;client 的 ProtoGen .bytes 走 **Git LFS**,别手动塞 bytes) ② 跑 `jolt_verify.py <name>`——它传 `branch=<name> code_branch=<name>` 给 Jenkins「X3导配置」job,**导表会把生成配置(ActvOnline/FunctionUnlock/TimeCycle/i18n×18语 bytes + AllTableDataMd5 + FunctionType.cs)push 到 client 同名分支**(实测 build SUCCESS→client 分支 tip 前进+22文件配置提交)。这一步的 Jenkins SUCCESS 也是导表产物层最权威的 T1 确认(比本地导表硬)。之后 dev 基线出包该 client 分支即可跑 Play-mode/T4。**导表产物层(bytes/枚举/i18n)的验证不受此限**(那是纯数据校验,基线无关,走本地导表+python 解 bytes,见 [[reference_x3_actvonline_serverlist_merged_gate]])。

**✅ Play 模式验「活动/功能门」显隐的实战手法（2026-07-24 士兵装备60天门 T4 实测，一整套跑通）**：
- **进/退 Play**：`client.py invoke --type UnityEditor.EditorApplication --member EnterPlaymode/ExitPlaymode --kind call`。进 Play 触发域重载，桥短暂"连接被拒"，游戏 GameBoot 引导~75s 后自动登录（清库后建新号）。登录成功判据=`Logic.G.PlayerID`>0（服务器日志 `UID[x] OnLogin`+`LoginAck errCode:0`）。
- **🔴 eval/invoke 解析器硬限（踩了一圈）**：①**不支持 `typeof`**（"无法解析字面量 typeof"）②**不支持泛型**（`GetMeta<T>()` 调不了）③**重载歧义**（`GetComponent(Type)` vs `GetComponent(String)` 报"请提供 argTypes"，但 eval 表达式和 invoke-chain 的 step 都没法带 argTypes）④**invoke 返回对象是整体序列化、无实例句柄**（拿不到 instanceId 去 `--target-instance-id` 链式）⑤ Singleton<T>.Instance 解不了。**逃生门=找【静态方法/静态扩展方法】直接调**——玩家 meta 的实例方法够不到时，翻 `UIHelper.*` 等静态包装。
- **✅ 查功能门解锁状态的确定性姿势**：`client.py invoke --type "UI.UIHelper" --member IsUnlock --kind call --args <functionID> false --arg-types "GameCommon.Const.FunctionType" "System.Boolean"` → 返 true/false。`UIHelper.IsUnlock(this FunctionType,bool)` 是**静态扩展方法**（`UI/Tools/UIHelper.FunctionUnlock.cs:8`），绕开了取玩家 FunctionUnlockMeta 实例的所有障碍。这是验 FunctionUnlock 门（如服龄门 RequireFunction→FunctionUnlock→TimeCycle）最干脆的一招。
- **活动渲染位置判定**：`ActvOnline.MainEntrance=空 + Calendar=1` → 活动在**活动日历**（`UIActvMainPanel`/`UIActvCalendar`）里显示，**不在主城 HUD 悬浮**。所以某活动"主城看不到"未必是门关，先查 MainEntrance/Calendar 列判断它本该在哪显示。打开活动中心=静态 `UI.UIHelper.OpenActivityPanel(long activityId, bool)`。日历过滤用 `ActivityMeta.CheckActivityIsUnlock/CheckCanShowActivityErr(cfgId)`（`ActivityMeta.cs:447`，含 RequireFunction→FunctionUnlock 门）。
- **GM 造门测试态**：本地服 GM（`x3_gm.py "!gm @<uid> ..."`）`GMAddServerActivityByCfgId <cfg> <分钟>` 开活动 → `GMSetServerTimeOffset <开服日+N天>` 推服龄过门（**只能前进不能退**；跳时间后原活动窗口若被跨过要 Remove+重开）→ **退登重进** Play 让客户端重新评估门 → `UIHelper.IsUnlock` + 截图取证。dev 基线配置分支的完整实机链=切分支(6000资源重导~90s)→重编 Hotfix→drop_db 清库→起 Game→wait_server_info→起 Map→Play 登号→GM 造态，见 [[reference_x3_local_server_truth]]。


## ✅ 2026-09-22：已改注 **user scope**，任意 cwd 都看得到

上面「必须在 `C:\x3-project` 起 cc」的铁律**已失效**。现已额外注册一份 user scope（local 那份保留，在 x3-project 里 local 优先，不冲突）：

```powershell
claude mcp add --scope user UnityMCP -- "C:\Users\linkang\.local\bin\uvx.exe" --prerelease explicit --from "mcpforunityserver>=0.0.0a0" mcp-for-unity
```
写进 `~\.claude.json` 顶层 `mcpServers`；在 `C:\Users\linkang` 跑 `claude mcp list` 已 `✔ Connected`。

**✅ 已实测新会话真拿得到工具**（2026-09-22，起 headless 会话验的）：`manage_editor` / `read_console` / `manage_gameobject` / `manage_prefabs` / `find_gameobjects` / `refresh_unity` / `unity_docs` / `unity_reflect` / `manage_ui` / `execute_code` 共 10 个。注意它们是 **deferred 工具**，要先 ToolSearch 取 schema 才能调；直接问「你有没有 mcp__UnityMCP 工具」会假阴性答 NONE，探法见 [[reference_headless_claude_cli]]。
☠ **改完当前会话拿不到工具** —— cc 只在**启动时**加载 MCP，运行中补挂不了（这也是 [[reference_x3_unity_bridge_direct]] 存在的理由）。要用 MCP 工具必须**重开一个 cc 会话**；当场要驱 Unity 就走 bridge。

☠ **大批量 `git pull` 后跑 `refresh_unity`：超时不等于失败**（2026-09-22，258 个提交的资源变更）。
`refresh_unity(wait_for_ready=true)` 回 `"success": false / "Refresh triggered but timed out after 60s"`——
**刷新已经触发了，Unity 只是忙到没回心跳**（`editor/state` 报 `blocking_reasons: ["stale_status"]`）。
别重发、别当失败处理。**真就绪判据三条，按顺序走**：
1. 后台等 `%LOCALAPPDATA%\Unity\Editor\Editor.log` **连续 90s 不再增长**（本例 22MB→32MB，约 6 分钟）
2. `mcpforunity://editor/state` 的 `advice.ready_for_tools == true` 且 `compilation.is_compiling == false`
3. `grep -c "error CS" Editor.log` == 0（这才是「能不能看」的硬指标）；
   收尾还会在日志里留 `Asset Pipeline Refresh ... Total: N seconds - Initiated by StopAssetImportingV2(ForceSynchronousImport | ForceDomainReload)`
⚠ **Console 里满屏 `displayKey DK_xxx not found!` 不是本次导入的错**：它们来自
`UnityConsoleLogFactory.cs:114` 的**运行期**取资源，是上一次 Play 的遗留；没进 Play 就不会新产生。
拿它判「拉崩了」是误判，要判就拿第 3 条。

✅ **最省事的探活/认工程**：读 resource `mcpforunity://project/info`（ReadMcpResourceTool，server=`UnityMCP`），直接回 `projectRoot` / `projectName` / `unityVersion` / `platform`，不用 `execute_code`、也不用拼函数体；想顺带看 Editor 有没有报错就 `read_console` 取 3 条。2026-09-22 在 `C:\Users\linkang` 起的新会话实测通，返回 `C:/x3-project/client` + `2022.3.61f1c1` —— 即 user scope 那条路子在家目录会话已闭环。

☠ `execute_code` 是 **Roslyn 函数体**，不是纯 statement：**必须有 `return <表达式>;`**，否则报 `'MCPDynamicCode.Execute()': not all code paths return a value`。光写 `Debug.Log(...)` 编译不过。探活一行式：
```bash
python unity_bridge.py call execute_code '{"action":"execute","code":"return UnityEngine.Application.dataPath + \" | playing=\" + UnityEngine.Application.isPlaying;","safety_checks":false}'
```

相关：[[reference_x3_project_repo]] [[reference_x3_client_new_ui_workflow]] [[reference_x3_actvonline_serverlist_merged_gate]] [[reference_x3_local_server_truth]]

## Unity 官方 CLI：X3 当前定位（2026-07-22 实测）

- 本机已安装官方实验版 `unity.exe 1.0.0-beta.2`：`C:\Users\linkang\AppData\Local\Unity\bin\unity.exe`，用户 PATH 已写入。
- `unity editors -i --format json` 可识别本机三套 Unity 2022.3；X3 工程版本为 `2022.3.61f1c1`。
- CLI 本体可用于编辑器/模块管理、打开项目、批处理 `run`、`build`、EditMode/PlayMode `test`、日志与诊断。
- 官方 `com.unity.pipeline`、`unity command`、`unity status` 连接、官方 `unity mcp` 和实时 C# eval 依赖 Unity 6.0 LTS+；**X3 当前禁止尝试安装 Pipeline**。CLI 帮助里出现这些命令，不代表 Unity 2022 项目侧可用。
- X3 已有构建入口：`TFWEditor.X3Builder.BuildAndroid`、`BuildAndroidAAB`、`BuildExeChoice`。CLI 只负责批处理启动，SDK/签名/资源/HybridCLR/产物路径仍由 X3 构建链负责。
- Codex 托管 PowerShell 可能缺 `ALLUSERSPROFILE`，CLI 会报 `Unable to resolve config folder`；仅对当前进程补 `$env:ALLUSERSPROFILE='C:\ProgramData'`，不要为此改系统级配置。

**固定路由**：编辑器外层生命周期/批处理 → Unity CLI；场景/Prefab/当前 Editor → CoplayDev Unity MCP；Play Mode 玩家状态/截图/运行时取证 → DebugUtils；官方 Pipeline/eval → 仅 Unity 6+。详细执行门见 `C:\Users\linkang\.agents\skills\x3-feature-test\references\unity-cli-routing.md`。


## 🔴 2026-08-26 实查：UnityMCP 被**显式禁用**，不是没注册（推翻"看不到=没注册成功"）

本轮排查「MCP 看不到」，先查 `claude mcp list` 只有 gitlab、`~/.claude.json` 里
`projects["C:/x3-project"].mcpServers` 为空 ⇒ 一度判定"注册已失效"。
重新 `claude mcp add` 之后 list 显示：

    UnityMCP: ...uvx.exe --prerelease explicit --from mcpforunityserver>=0.0.0a0 mcp-for-unity
              - ⊘ Disabled for this project (re-enable via /mcp)

再查同一节点发现真凶：
```json
"disabledMcpServers": ["UnityMCP"]
```
⇒ **它是被显式禁用的**。禁用状态下 `mcpServers` 里那条会被清掉/不生效，所以看起来像"没注册"。

**判据顺序（别只看 mcpServers 空不空）**：
1. `~/.claude.json` → `projects[<仓根>].disabledMcpServers` 有没有它 ← **先查这个**
2. 再看 `mcpServers` 有没有它
3. 再看 `claude mcp list` 的连接态

**重新启用**：在仓根起的会话里走 `/mcp` 启用（这是用户级偏好，agent 不应擅自改 `disabledMcpServers`）。
注册命令本身仍然有效（前置：`uvx.exe` 在 `~/.local/bin`、`client/Packages/manifest.json` 已有
`com.coplaydev.unity-mcp`，本轮两项都实测在位）。

✅ **不影响干活**：`DebugUtils` 桥走 `client.py`，**不依赖 MCP 也不依赖 local scope**，
本轮全部实机取证（截图 / `Logic.G.PlayerID` / `ToDisplayKeyAssetPath` / `LocalizationMgr.Get`
/ 进退 Play / `AssetDatabase.Refresh`）都是靠它完成的。MCP 不通不必卡住。


## ✅ Agent 自己跑 Editor 菜单项，不用让用户点（2026-08-26 实测跑通）
用户说「你导入不就好了，我不操作」时的标准姿势 —— `ExecuteMenuItem` 是**静态方法**，桥能直接调：
```bash
cd /c/x3-project/client
python "../.claude/skills/DebugUtils/scripts/client.py" invoke \
  --type UnityEditor.EditorApplication --member ExecuteMenuItem --kind call \
  --args "Tools/X3/Install Frost Crafting Supreme Preview"
```
返回 `{"ok":true,"result":true}` = 菜单项找到并执行了（`result:false` = 路径不对/条目被禁用）。
本例执行的是 `FrostCraftingFeatureInstaller`（写 prefab + 更新 UITools SaveData），耗时 8.7s。

### 四条配套铁律
1. **改完 .cs 必须先 `recompile`**，否则菜单项跑的还是旧代码（数值不会变）。
2. **`recompile` 后桥会短暂「连接被拒」**（域重载），不是故障 —— 重连成功再调，别当失败放弃。
3. **`hasErrors` 是粘滞标志，不代表你引入了错误**（⚠️**同一天内复现两次**，第二次报「编译失败·耗时 56s」看着极像真错误，日志 delta 一验新增段零 `error CS`、再编一次即 `hasErrors:false` 2.4s ——**别因为耗时长就信它**）：上一次编译失败后它一直挂着，即使别人已经把源文件修好、
   但还没成功编译过一次。本轮连报两次 `hasErrors:true`，源文件里 `grep -c '^<<<<<<<'` 已是 0 ⇒
   第三次重编译就 `hasErrors:false` 了（把粘滞标志清掉）。**判据：看你自己那次跑到 false 没，别看历史。**
4. **不信执行返回值，回头解 prefab 核对**（`result:true` 只说明菜单跑了，不证明写对了）：
   `python KB\方法论\tools\x3_prefab_rect_dump.py --prefab <a.prefab> --expect "父/节点=w,h,x,y"`。

### ☠ Editor.log 有 1.5GB，`tail` / `grep|tail` 会撞到很久以前的旧错误
本轮就被误导一轮：日志里最后一处 `error CS` 距末尾 **40MB**（后面全是某次 Play 的逐帧空引用），
`grep -a 'error CS' | tail` 拿到的是**几小时前**的冲突标记报错，跟当前编译无关。
**正确姿势＝日志 delta 法**：
```bash
BEFORE=$(stat -c %s "$LOG")     # 先记长度
<触发编译/操作>
python - "$BEFORE"              # 只 seek 到 BEFORE 之后读新增段
```
同理：判「Editor 是不是在 Play」别看日志里的 `Main.Runner.Update` 空引用（那可能是旧会话残留），
要 eval `UnityEditor.EditorApplication.isPlaying`；`isCompiling` 为 true 时先等编完再下结论。

## ☠ 错误签名：「无法解析类型起点（最长尝试 N 段标识符均失败）」= **表达式缺命名空间前缀**（2026-09-02 修正）
⛔ **此前把这个错误记成「= 不在 Play 模式」，方向错了**（同日实证推翻：`UnityEditor.EditorApplication.isPlaying`
返回 `true`、`isPaused` 返回 `false`，明明在 Play，`G.PlayerID` 照样报这个错）。

**真因 = 桥的 ExpressionParser 解析不了裸类型名**，它只按「最长 N 段标识符」去凑类型前缀，
凑不出来就抛 `TypeAccessException`。`--usings <命名空间>` **也不管用**（实测给了 `Logic` 仍失败）。
✅ **正解：写全限定名**：
```bash
client.py eval --code "Logic.G.PlayerID"        # ✅ 返回 29002
client.py eval --code "G.PlayerID"              # ❌ 无法解析类型起点
client.py eval --code "G.PlayerID" --usings Logic   # ❌ 照样失败
```
查命名空间：`git grep -n "^namespace" -- <定义该类的文件>`（`G` 在 `client/Assets/Scripts/Global/G.cs`，namespace = **`Logic`**）。
**真要判在不在 Play**，用一定能解析的全限定名：`UnityEditor.EditorApplication.isPlaying` / `.isPaused`。
表达式实在写不出来时走 `invoke`（`--type <类型全名> --member <成员> --kind get|set|call`），绕开 parser。

### 多 Editor 先用 `editors` 确认连的是哪个
`client.py editors` 列 port + project_path。连错 Editor 的症状和"没在 Play"很像，先排除它再查别的。

### client.py 的两个小坑
- **不在 skills 根目录**：实际在 `<某 worktree>/.claude/skills/DebugUtils/scripts/client.py`。
  找法：`find /c/ADHD_agent -name client.py -path "*ebug*"`。
- `eval` 子命令**必须带 `--code`**（`client.py eval "expr"` 直接报 argparse 错，别当成桥挂了）。

### `eval` 不支持赋值，赋值走 `invoke --kind set`
```bash
client.py eval --code "UnityEditor.EditorApplication.isPlaying = false"
# ❌ 位置 40: 无法识别字符 '='
client.py invoke --type "UnityEditor.EditorApplication" --member isPlaying --kind set --args false   # ✅
```
同理 parser 还**不支持泛型**（`GetMeta<GiftMeta>()` → `位置 22: 无法识别字符 '<'`）、不支持 `==`/三元。
⇒ 拿玩家身上的 Meta 只能找**静态入口**（如 `UI.UIHelper.GetPagePackCommonData(cfgID)` 这种 static，实测好用），
或者 `invoke`（但 `--type` **不能带 `, AssemblyName` 后缀**，带了报「无法解析类型」）。

### ☠ Python 子进程调 client.py 必须用 Windows 路径
`subprocess.run([sys.executable, '/c/ADHD_agent/.../client.py', ...])` → **stdout 全空、无报错**，
轮询 14 次全是空值（我据此差点误判成"桥挂了/游戏没起来"）。MSYS 路径 `/c/...` Python 打不开。
✅ 写 `C:/ADHD_agent/.../client.py`，并且**空输出时打 stderr** 才看得见真因。

### 驱动一次完整 Play 重启 + 验证（可直接抄）
```python
CLI=r'C:/ADHD_agent/worktrees/<某worktree>/.claude/skills/DebugUtils/scripts/client.py'
# 1) 导入资源  2) invoke set isPlaying=false  3) Refresh  4) invoke set isPlaying=true
# 5) 轮询直到两个条件同时满足：Logic.G.PlayerID>0 且 你关心的配置值==新值
```
本案实测重进 Play 后 **15 秒**内 `Time.time=15.1 / HeadShowTime=6014 / PlayerID=29002` 全绿，别一上来就等好几分钟。

## ✅ 2026-09-03 实战新增四条（女仆俱乐部专属互动属性徽章）

### ① proto 重生成不用 batchmode，Editor 内走菜单项即可
`make g` / `protogen_cli.sh` 要 Unity batchmode 且**不能与开着的 Editor 争工程**。但同一件事有 Editor 内入口：
```bash
client.py invoke --type UnityEditor.EditorApplication --member ExecuteMenuItem --kind call   --args "Framework/ProtoBuf/Generate ProtoBuf Script"     # 定义在 Assets/TFWCore/Editor/Protogen.cs:27
```
实测 **18.8s** 跑完，`.proto` 加字段后 `Protos/struct.cs` 里字段 + Encode + Decode + Clear 全生成。
⇒ **「本机跑不了 proto 生成」是错的**，只要 Editor 开着就能跑。

**☠ 它是全量重生成，会让 git status 冒出 80+ 个 M** —— 但**只有你改的那个文件是真差异**，其余全是
CRLF 幻影（`git diff --numstat` 全 `0 0`）。判据：
```bash
git diff --numstat -- <生成目录> | awk '$1!="0"||$2!="0"'   # 空 = 全是幻影，无害
```
别看 `git status` 的文件数惊慌，也别 `git checkout` 一把梭（会把真改动一起丢）。→ [[workflow_repo_dirty_triage]]

### ② `Assets/Editor/` 程序集引用不到 UI 类型（TFWText **和** UnityEngine.UI.Text 都不行）
两个都实测 `CS0246: The type or namespace name 'Text'/'TFWText' could not be found`。
✅ **既有姿势**（同目录 `MemoryAvatarPersonalizeTool.cs:621` 早就这么写）：按名字认组件 + SerializedObject 改字段
```csharp
foreach (var comp in go.GetComponents<Component>())
{
    if (comp == null || comp.GetType().Name != "TFWText") continue;
    var so = new SerializedObject(comp);
    so.FindProperty("m_Text").stringValue = "+20%";
    so.FindProperty("m_Alignment").intValue = 4;      // TextAnchor.MiddleCenter
    so.ApplyModifiedPropertiesWithoutUndo();
}
```
`RectTransform` 不受限（那是 UnityEngine 核心，不是 UI 模块），可以照常 `GetComponent<RectTransform>()`。

### ③ ★克隆现成 Text 节点当模板，**必须清 `languageKey`**
克隆 `Txt_Count` 这类现成节点是对的（省掉手搓字体/材质/描边，也不会因字体 GUID 写错显示方块），
但模板带着自己的 `languageKey`，**不清的话 TFWText 会在运行时把你代码赋的 `txt.text` 覆盖回模板那句本地化文本**。
表现是「代码明明赋值了，界面显示的却是另一句」，极难往字体/本地化以外的方向想。
解 prefab 核对时一并查它：`languageKey=''` 才算干净。

### ④ recompile 的 `hasErrors` 粘滞，**但也可能是真错**——只认日志 delta
本轮连报三次 `hasErrors:true`：前两次是真错（我的 Installer CS0246），第三次是粘滞残留。
`compilationTime` 长短**不能**当判据（1.46s / 2.43s / 4.80s 三次里，2.43s 那次是真错、4.80s 那次是干净的）。
唯一判据 = 日志 delta 里有没有新增 `error CS`：
```bash
LOG=~/AppData/Local/Unity/Editor/Editor.log; BEFORE=$(stat -c %s "$LOG")
<触发 recompile>
python - "$LOG" "$BEFORE"   # seek 到 BEFORE 之后再 grep 'error CS'，并 set() 去重（同一错误会重复 6 次）
```
清粘滞标志 = 修好后再编一次直到自己那次 `success:true`。
**⚠️ 每次 recompile / ExecuteMenuItem 后桥都会短暂「WinError 10061 连接被拒」**（域重载），
必须轮询 `UnityEditor.EditorApplication.isCompiling` 等它回来再下一步，别当桥挂了。

## ☠ 读「玩家道具余额」这条路是死的（2026-09-08 实测，别再试）
想用桥查某玩家某道具有多少 —— **三条路全堵**，直接放弃、改问用户或走数仓：
1. **eval/invoke 不支持泛型** ⇒ 客户端唯一入口 `G.Player.GetMeta<StorageMeta>().GetItemNum(itemId)` 调不了
   （这是已知硬限①的具体后果；`StorageEx.GetItemNum` 是 partial class 的**实例**方法，不是静态扩展，没有 `UIHelper.IsUnlock` 那种逃生门）。
2. **服务端 GM 没有查余额指令**：`PlayerMeta/Storage/` 下只有 `GMReduceItems` / `GMDeleteItem` / `GMAddExpireItem` / `GMUseItem` / `GMEndowReward`，
   全是**增删改**，一个读的都没有；telnet `!help` 也不回内容。
3. **界面上不一定有**：货币余额只在对应玩法的商店/兑换界面里渲染，主界面资源条只挂钻石等少数几个
   ⇒ 想看就得点开他正在操作的界面（不该擅自动）。
✅ 能做的：`ScreenCapture` 截当前画面读界面上已显示的数值（进度条/排名/钻石），以及
`Logic.G.PlayerID` / `Logic.G.ServerID` 确认「是哪个号哪个服」。

## ⚠️ 桥会瞬时 10061 拒连，重试 2-3 次即恢复（不是故障）
已知「Refresh/domain reload 期间拒连」之外，**没触发任何编译时也会瞬断**（2026-09-08：连续并列跑 3 个 eval，
第 1 个就断，第 3 次重试恢复，Editor 全程在 Play）。⇒ 桥调用**别并列批量发**，一次一条、失败重试 2-3 次再判故障。

## ☠ `client.py eval` 只吃**单个表达式**，不吃语句（2026-09-08）

`eval --code "var a=...; var b=...; return $"...";"` → `System.FormatException: 位置 5: 无法识别字符 '='`
（`ExpressionParser.Tokenize`）。它是**表达式求值器，不是 C# 脚本宿主**：
没有 `var` / `;` / `return` / 字符串插值。

**能用的姿势**：
```bash
# 一次一个表达式，要取多个字段就循环调（每次 ~10ms，比想办法拼语句快）
client.py --port 21891 eval --code "GameCommon.Cfg.CHeroClubInteract.Instance.Configs[14].IntimateAffixVal"
# 静态方法/属性 → 用 invoke，别用 eval
client.py --port 21891 invoke --type TFW.DisplayKeyExtension --member ToDisplayKeyAssetPath \
  --kind call --args "DK_xxx" --arg-types "System.String"
```
⚠️ `eval` 的参数名是 **`--code`**（不是位置参数）：`eval "<表达式>"` 会报
`the following arguments are required: --code`。
要真跑多语句/构造对象/调私有实例方法，走 `feval` 会话（见 [[reference_x3_i18n_runtime_verify]] L3 段）。

## ✅ 用 MCP/桥「验配置真读到了没」的固定姿势（2026-09-08 月影华裳实测，比看文件可信）

改完配置想确认**运行中的客户端**真拿到了新值：
```bash
cd /c/x3-project/client
python "../.claude/skills/DebugUtils/scripts/client.py" eval --code "GameCommon.Cfg.CHeroSkin.I(103402).DKInteractDrinkVideo"
python "../.claude/skills/DebugUtils/scripts/client.py" eval --code "GameCommon.Cfg.CHeroClubInteract.I(34).WhisperAffixVal"
python "../.claude/skills/DebugUtils/scripts/client.py" eval --code "GameCommon.Cfg.CPack.I(19244).Price"
```
- 表类命名规律：`GameCommon.Cfg.C<表名>.I(<主键>).<字段>`；字段名＝tsv 英文列名**去掉下划线的驼峰**（`DK_InteractDrinkVideo` → `DKInteractDrinkVideo`）。
- 这条在 **Edit 模式**就能用（配置加载不依赖 Play），返回的是真实运行时值 ⇒ 能一次性确认「tsv→导表→proto→C#→客户端加载」整条链通没通。
- ⚠️ 但 **DK→资源路径解析（`ToDisplayKeyAssetPath`）在 Edit 模式是假绿灯**（白名单闸门不激活），那部分必须 Play 模式验。
- ☠ **外部脚本改了 .cs 要先 `invoke UnityEditor.AssetDatabase Refresh`**，否则 recompile 用旧程序集报假错误（详见 [[reference_x3_local_server_truth]] 那条）。


## ✅ Play 态开活动界面 + 截图取证 全套可用调用（2026-09-14 挖孔实测，绕开泛型限制）
- 活动实例 id：`client.py invoke-chain --type Logic.G --steps "Player:get" "GetMeta:call:activity" "GetActivityIdsByCfgID:call:108501"`（`ClientPlayer.GetMeta(string)` 是非泛型入口，key 是 `MetaName.ACTIVITY="activity"` **小写**；传错 key 返 null 后链式会报 "ClientPlayer.GetActivityIdsByCfgID not found"，别被误导）。同 cfg 可能有多个实例，**逐个试，开出来的那个才是活的**。
- 开活动：`invoke --type UI.UIHelper --member OpenActivityPanel --kind call --args <activityId> false --arg-types System.Int64 System.Boolean` → 进 UIActvMainPanel 对应页签（挖孔 UIDigKeys 是 Pages 子页，路径 `UIRoot/UIActvMainPanel/Panel/Pages/UIDigKeys/Root/...`，`GameObject.Find("Root/SlotBar/...")` 能直接命中）。
- 关窗：`invoke --type UI.WndMgr --member Hide --kind call --args "UIActvMainPanel" true --arg-types System.String System.Boolean`（WndMgr 在 `UI` 命名空间、DLL 里；`describe --type UI.WndMgr` 可列全部重载，有 `Hide(String,Boolean)`/`Show(Type,...)`/`GetByTypeName(String)`）。
- 取组件：eval 里 `GetComponent("X")` 会因 3 个重载**静默返 null**；正确姿势 = 先 eval 拿 `GetInstanceID()`，再 `invoke --type UnityEngine.GameObject --member GetComponent --kind call --args TFWText --arg-types System.String --target-instance-id <goId>` → 结果带组件 instanceID，再 `invoke --type TFW.UI.TFWText --member text --kind get --target-instance-id <compId>`。
- 截图：`ScreenCapture.CaptureScreenshot` 后用 `until [ -f 文件 ]; do eval 1+1; done` 逼帧刷盘（Bash 禁 sleep）。
- ☠ 只读+开窗+截图安全；**改组件状态（set enabled）把编辑器挂死了**，见 reference_unity_editor_stuck_diagnosis 情形 F。


## ☠ 桥「进 Play」返回 ok:true 却根本没进 —— 假成功，真因去 Editor.log 捞（2026-09-21 实证）

`client.py invoke --type UnityEditor.EditorApplication --member isPlaying --kind set --args true`
和 `--member EnterPlaymode --kind call` **两条都返回 `{"ok":true}`**，但轮询 4 分钟
`Application.isPlaying` 恒 False，且 `isCompiling/isUpdating/isPlayingOrWillChangePlaymode` 全 False
（看不出任何异常）。

真因在 **Unity Editor.log**：
```
All compiler errors have to be fixed before you can enter playmode!
```
⇒ **判读序固定三步**，别在桥上反复试：
1. `eval UnityEngine.Application.isPlaying` 确认没进；
2. `tail Editor.log`（`%LOCALAPPDATA%\Unity\Editor\Editor.log`）搜 `enter playmode` / `error CS`；
3. **用 `client.py recompile` 拿「当前」错误**——`Editor.log` 里的 `error CS` 是**追加式**的，
   tail 到的很可能是几小时前那一批陈旧错误（本次先看到 `FunctionType.Abyss` 缺失，
   其实用户已经修好了；recompile 一跑才露出真正剩下的 `CConstCfg` 那批）。
   `recompile` 返回 `{success, hasErrors, compilationTime}`，39s 左右，是唯一可信的当下编译态。

### 推论：编译不过 ⇒ 游戏程序集没加载 ⇒ 桥连 Edit 模式的类型都解析不出来
本次 `eval GameCommon.Cfg.CDialogue...` 报 `无法解析类型起点`、
`invoke-chain --type "GameCommon.Cfg.CDialogue, GameMainLogic"` 报 `无法解析类型`，
一开始误判成「Edit 模式天花板」，**其实是工程压根没编译过、程序集没进域**。
⇒ 桥报「类型解析不出来」时，**先 recompile 确认 `hasErrors:false`，再下 Edit 模式能力边界的结论**。

## 🔧 CS1061「`CConstCfg` 不含 XXX」第三种成因：生成类滞后（补 reference_x3_gdconfig_truth 的 3a 判读）

原判读只分两种（配置有该列=proto 生成类滞后 / 没有=幽灵列）。本次给出**怎么快速判**：

| 查什么 | 命令 | 本次结果 |
|---|---|---|
| 配置表有没有这些 key | 扫 `tsv/ConstConfig__ConstCfg.tsv` 的首列 | ✅ `ACPrepareTimeLength` 等 30+ 个 AC 行全在 |
| 客户端生成类有没有 | `grep -c ACPrepareTimeLength client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs` | ❌ **0** |
| 生成类多久没重生成 | `git log -1 --date=short -- <那个 .cs>` | 09-15 的一次 dev→dev_festival 合并 |

⇒ 三行对上就是「代码照新配置写、生成类停在旧基线」，修法 = 重跑 `GenCSharp.py`
（需 `Tools/table_exporter/local.json`，照 `local.json.sample` 建，`client_path` 指到 `C:/x3-project/client`；
本机 .NET 6.0.36 已装）。**它会整批重写 `CfgProtos/` 下的生成类**——动手前先
`git status --short -- client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/` 确认没别人的在途改动。


## ★★ 2026-09-21：还有一条**不用 MCP、任何 cwd 都能用**的路 —— EditorDebugMCP HTTP 桥

上面那套 unity-mcp 要求 **cc 必须在 `C:\x3-project` 起**（local scope 绑工程），会话起在别处就没有 MCP 工具。
但工程自带内部包 **`com.tfw.unity-editor-debug-mcp`**，Editor 一开就监听
**`http://127.0.0.1:21891/invoke`**（被占则 21892…21896），纯 HTTP POST，**和 cwd 无关**。

请求体（协议文档在 `client/Library/PackageCache/com.tfw.unity-editor-debug-mcp@*/Skill/references/protocol.md`）：
```json
{"type":"UnityEditor.AssetDatabase","member":"ImportAsset","kind":"call",
 "args":["Assets/Res/UI/Spirits/ItemIcons",1],
 "argTypes":["System.String","UnityEditor.ImportAssetOptions"]}
```
`kind` = get/set/call/index；`steps` 可链式；**HTTP 状态码恒 200**，错误在 body 的 `error` 里。

能干的事（实测都通）：查 `EditorApplication.isPlaying/isCompiling`、
`AssetDatabase.LoadAssetAtPath(path, UnityEngine.Sprite)` 判资源导没导入、`AssetPathToGUID`、
`ImportAsset(folder,1)` + `Refresh()` 触发重导入、**`TFW.DisplayKeyExtension.HasDisplayKeyAsset /
ToDisplayKeyAssetPath` 问运行时 DK 解析结果**。

☠ **类型名必须带命名空间**：写 `DisplayKeyExtension` 报「无法解析类型」，得写 **`TFW.DisplayKeyExtension`**。
☠ 工具已固化：**`KB\方法论\tools\x3_unity_bridge.py`**（`probe` / `dk <key>` / `asset <path>` / `reimport <folder>`，也可 import 当库）。
⇒ **以后"资源没出来 / 界面不对"别再靠截图猜，直接问跑着的 Editor。**
