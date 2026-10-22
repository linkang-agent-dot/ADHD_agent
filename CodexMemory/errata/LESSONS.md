# Codex 高频教训规则卡（LESSONS）

> **用途**：把 errata 里反复出现的坑蒸馏成一页规则，每次会话开工时注入/阅读，执行前先对照，不再每个窗口重踩。
> **维护规则**：①写新 errata 前先查本卡——已有规则的坑=在对应行「再犯」计数 +1（附日期），**不新建 errata 文件**；②新坑第 2 次出现时必须当场提炼成一行加进本卡；③本卡保持 ≤100 行，低频/过期规则移出。
> 计数基线：2026-08-10 从 409 条 open errata 蒸馏，括号内为历史重复次数。
> 计数合并（2026-08-11 起）：errata 写入统一走 `scripts\errata_add.py`（机械判重），命中本卡规则的再犯记在 `errata\REPEAT_LOG.jsonl`，由周五 ClaudeCodexLessonsWeekly 蒸馏任务合并进本卡计数——手动 +1 不再是唯一路径。2026-08-14 周蒸馏已合并 271 条。**2026-08-21 周蒸馏已合并 443 条**（lesson 65 / lint 29 / errata 再犯 349，errata 明细在原文件+REPEAT_LOG）：再犯逐条明细一律看 REPEAT_LOG，本卡只留总数。
> 硬拦截升级（2026-08-12 起）：本卡某规则**周再犯≥3 = 提示词管不住**，加进 `~\.codex\hooks\cmd_lint_gate.py` 的 RULES 表转为 PreToolUse 物理拦截（拦截即自动计数）；已升级：foreach管道/rg通配符/call_grfal假参数/shell_command解构/直推dev/ConvertFrom-Csv读X3TSV；2026-08-21 新增：magick误用/client.py假接口。

## 路径 / 真源（历史重复最多的一类）

- **errata README 固定在 `C:\ADHD_agent\CodexMemory\errata\README.md`**，不在 `open\` 子目录。别再猜层级。(×42+；本周再犯 9)
- **共享项目 memory 真源 = `C:\Users\linkang\.claude\projects\C--Users-linkang\memory\`**。本机不存在 `.Codex` 别名目录；索引路径失效 ≠ 知识库缺失，先 `rg --files` 按文件名定位真实文件，不创建平行副本。(×24+；本周再犯 4)
- 任何非工作区路径（可选目录、memory 索引里的路径、猜测的资产目录）**先 `Test-Path` / `rg --files` 验证存在再用**；多根搜索禁夹带未验证目录——一个坏根会把整条命令污染成失败。gdconfig 各 tsv 子目录/Text 表路径同样先验证，别按记忆直读。(×47+；本周再犯 26，全卡第 4 高频)
- 用户模糊指代「我那个 HTML / 今天出的」：**内容关键词 + LastWriteTime 联合定位**，先比时间再打开。(×5；本周再犯 2)

## PowerShell（Windows 环境命令语法）

- **`foreach(){} ` 语句块不能直接接管道**：先 `$rows=@(foreach(...){...})` 收集，再 `$rows | Format-Table`。(×78；本周再犯 39——全卡第 1 高频，已硬拦截，lint 拦下 26 次仍在高频尝试)
- **复合命令退出码陷阱**：`rg` 零匹配 exit 1、`Get-Process` 空结果、停进程后的空验证——都不是失败。探索性查询单独跑，或显式把 exit 1 归一化为「无结果」；别把动作和验证塞同一条命令。**并行 fail-fast（`Promise.all` 包可零命中诊断）同罪**——单项 exit 1 遮蔽其它成功输出，改逐项或 `allSettled`。(×69+；本周再犯 29，全卡第 2 高频)
- **跨层引号/转义（PS→node/rg/python/JS/C#）是重灾区**：复杂正则用 `rg -F` 或 PS 单引号；跨层脚本走 stdin here-string 或 `apply_patch` 落成脚本文件再执行；JS 模板串里禁 PS 反引号转义（`` `t ``）；多行 Python 禁塞 `python -c` 字面量；`client.py eval --code` 用 PS 单引号包整段 C# 表达式禁 `\"`；`[pscustomobject]`/`Where-Object` 表达式里禁内嵌 git 命令+分号+重定向（必报 Missing closing parenthesis）。(×48+；本周再犯 28，全卡第 3 高频)
- **禁止对 `tools.shell_command` 返回值做对象解构/spread**（`let{...rest}=await tools.shell_command(...)`）——返回是字符串时会被打散成逐字符对象，成功输出变乱码、成功提交误判失败。统一 `const r = await tools.shell_command({...}); text(r)`。(×1；已硬拦截)
- **call_grfal.py 用全局真身 + 只用它真有的参数**：路径固定 `~\.claude\skills\grfal-api\scripts\call_grfal.py`（本机无 vendored 副本）；**没有** `--download-dir`/`--params-file`/`--tool-info`，参数=`--params '<json>'`+`--file reference_images=<path>`（remove_background 用 `image_paths=`），下载自己拿 URL+bearer 落盘。**模型别名（seadance/gpt/seedance）不是 `--tool`**——视频统一 `--tool generate_video`，别名放 `--params` 的 model 字段；submit 成功≠工具存在，check-task 才见真章。拿不准先 `--help`/`--list-tools`。(×12；本周再犯 8，已硬拦截)
- **编码**：PS5 读无 BOM 中文脚本会乱码→用 `pwsh` 或存 UTF-8 BOM（自建 helper 一律 `pwsh -File`，禁 `powershell -File` 降级）；Python 输出中文/emoji 前 `sys.stdout.reconfigure(encoding='utf-8')`（Windows 跑 skill 脚本前置 UTF-8 模式）；`subprocess` 捕获 bytes 先 UTF-8 再 GB18030 兜底。(×22；本周再犯 9)
- **禁假设本机装了 ImageMagick**：`magick` 不存在是常态——用前 `Get-Command` 探测；读尺寸用 `[System.Drawing.Image]::FromFile()`，缩放/合成用 ffmpeg。(×16；本周再犯 14，已硬拦截)
- 保留字：循环变量别用 `$PID/$HOME/$HOST`；函数名避开 `data/filter/class`。(×2)

## rg / 搜索（Windows）

- **rg 路径参数不展开通配符**：`rg pat dir -g '*.md'`，禁 `rg pat C:\...\*.md`。(×15；本周再犯 5，已硬拦截)
- **大仓（X3 客户端/Assets/server）禁全量内容扫描**：先 `rg --files` 按文件名缩圈，再对候选搜内容；已知链路（如 DK 链）定向查；查 Editor 插件配置从窄目录定点搜，禁从 client 根做宽扫。(×19；本周再犯 7)
- look-around 正则需 `--pcre2`；大体积自包含 HTML 禁全文正则/`Get-Content -Tail`——搜索用 `IndexOf`/`rg -F --max-columns` 定点，批量替换用单遍 MatchEvaluator（禁逐项全文重扫，8×12MB 会超时）。(×8；本周再犯 1)

## 浏览器 / 截图验证

- **headless Chrome/Edge 截图有落盘竞态**：生成与文件检查必须拆成两次工具调用，检查用短轮询（存在+长度稳定），别一次 `Test-Path` 判死。(×9)
- **受控浏览器禁 file:// 且禁任何绕行**（换浏览器面/raw CDP、data URL 都不行）：本地 HTML 验证改静态校验 + headless 截图，交付让用户自己打开；`evaluate` 是隔离作用域，读不到页面顶层 const，交互验证走 CUA 点击。(×12；本周再犯 2)

## 补丁 / 大文件编辑纪律

- **apply_patch 前必须重新读取当前精确行**（尤其同文件连续多轮编辑、素材内嵌后）；长单行 CSS/HTML/data URI 禁当上下文——锚定相邻短稳定行，拆小补丁；收口补丁引用的文件先核对存在，独立文件更新拆独立补丁。(×24；本周再犯 2)
- Python `re.sub` 的 replacement 含反斜杠/大段 HTML → 用 `lambda _: replacement` 传字面值。(×3；本周再犯 1)
- 共享状态文件（checkpoint/task json）**read-before-write**：写前重读当前值，不用回合早期的旧值、不猜时间戳。(×3)

## HTML 交付（CLAUDE.md 铁律的 Codex 高发细化）

- 图片全部 base64 内嵌 + **最终交付路径做新鲜浏览器渲染截图验收**（静态标签检查不算数）；>10MB 的 iframe srcdoc 会白屏→解包成独立 HTML。(×6)
- 验图不止验像素尺寸，还要**验构图完整性**（放大的裁切图≠原图）；容器裁切查 `object-fit`/固定高度。(×4)
- **已完成整屏/弹窗 UI 图 = 原子视觉资产**：Demo 状态切换只整图替换 + 透明热区，禁 DOM 重画、CSS 拼字/叠 ICON、内嵌他页整屏视频当展示位；基底效果图若已烤入新增件，禁再叠同组件活元素（基底只留人物/场景/公共导航）；透明留白 PNG 的热区按内容 bbox 换算，不按容器百分比。(×11；本周再犯 6)
- 正式产物归档进 KB 项目唯一入口并登记 `_目录说明.md`；`.codex\visualizations` 只是临时预览区。(×2)

## 子代理 / 协作工具

- **指定 agent_type（task-checker/media-worker/l1-checker）必须 `fork_turns=none`**，任务文本自包含（路径/口径/验收点全写进去）。(×12)
- **自建 helper / MCP / 第三方 CLI 禁凭记忆猜接口签名**：调用前先读 param block / `--help` / 当前文档——实证：browser.tabs.new（非 create）、mcp_stdio 是 `-ListTools` switch、poll_grfal 无 --help 按位置传参、execute_code 必带 action、manage_editor 无 get_state、client.py 只有 ping/invoke/invoke-chain/describe/recompile/eval（eval 用 `--code` 非 --expr，无 console/status 子命令）、Seedance 先刷新模型列表再判 API 能力。(×16；本周再犯 10，client.py 假接口已硬拦截)
- **GitLab MR/API 调用前先核验 token 已注入且可用**：按约定来源加载（只查当前进程 env 会误报缺失），API 验证能通再创建 MR。(×6；本周再犯 6)
- media-worker 只传 TASK_ID + SKILL_ROOT；「首帧→视频」链路首帧确认后**必须检查视频任务已派发**；中断恢复按三查（list_agents + task.result + history.jsonl）。(×5)
- **异步任务 success 通知 = 交付链起点，不是回合终点**：收到 TASK_DONE 立即接管——逐张 view_image 验收→对照 goal→集成/归档→向用户交付；回合收尾前必查在途任务。禁止播报"已保存"就停。(×1)
- 会话附件（临时目录截图）一旦要进异步任务，**第一步先复制到 `_references` 固化**。(×1)

## 媒体生成

- 图生视频 reference **必须单主体**（无第二形态/多视图/残留），派发前查；生物视频抽帧验「解剖连续性」为 block 项。(×2)
- 皮肤/互动视频**默认锁死 POV**（禁 zoom/pan/dolly）；「缺一张图」先查已有资产 + 生成历史，确认不存在才派生成；方案图一次完整生成，禁拼接合成。(×4)
- 双形态角色（人形+兽形）出图要同时注入两张参考并锁身份锚点。(×3)
- **皮肤/特效视觉规格先定卡再生成**：①范围=哪些阶段生效；②拖尾/特效写结构化规格（挂点·层次·运动响应·消散回收），一句话带过必被模型简化；③新皮肤必须换主题/配色/材质/剪影锚点。欠设计、过设计、认不出是新皮肤三向都返工。(×3)
- **完整 UI 拆元素必须整图直送 UX 功能切图（`x3-media/ui_extract`）**：让切图功能全量识别并保留全部输出；主 Agent 只分类、定义、拼 Demo，禁手动裁像素、预先筛选或脑补补画。HTML 也只能消费功能切图产物。(×7)
- **同槽位媒体规格先锁真源三项（宽·高·比例）**：以用户确认的现役样本为准（纪念卡卡面=1360×2048 原生直出），禁拉伸/补边/裁切/扩图兜底、禁按客户端展示槽反推生产规格；跨角色参考只迁移点名的维度（露出度≠构图≠色系）。(×4；2026-08-11)
- **GRFal 返图验收四铁律（dispatch-protocol §9）**：①返图先全量落盘 `C:\ADHD_agent\GRFal返图台账\<日期>\<task_id>\`（文件名带实测宽x高），failed=未自动定稿≠图作废；②尺寸不符走官方后处理不判死，禁把"原生≠目标即 failed"写进 params；③对图断言尺寸/能否用之前必须 view_image 或查台账实测行，结果 ID 对不上号直说不猜映射（ID 尾号≠本地临时文件序号）；④定稿权归用户——播报候选让用户挑，禁数字门槛枪毙视觉成品；安全拦截允许一次软化重试（直述内衣部件必拦，改语义包装），再拦报 prompt 段落给用户；轮询 30 分钟无输出先查真实失败，别让 running 状态掩盖安全拒绝。(×8；本周再犯 1)

## X3 仓库 / 工具

- x3-project 的 `dev` 是受保护分支：feature 分支 + MR，禁直推；推送前先 fetch 审查远端新增（push race 先 fetch）。(×7；本周再犯 5，已硬拦截)
- **声称"已 push"必须以远端为准**：核验对象必须是用户指定的目标分支，不能拿另一个远端 feature 分支代替；`git log origin/<目标分支>..<本地交付提交>` 为空或 `ls-remote` SHA 一致，并确认目标分支包含交付提交/文件后，才算推上去。**禁止拿 `git status` 的 ahead/behind 当依据**。push 后 PostToolUse hook 注入 `[PUSH-VERIFY]` 地面真相，汇报必须引用该行。(×7+)
  - **🔴 空输出 ≠ 成功（2026-08-25 审计实证）**：JS 运行时约 11 秒会 yield，返回 `Script running with cell ID N / Wall time 11.0 seconds / Output:`（空）。`git push` 常因 LFS 上传/远端钩子超过 11 秒，于是**成功和失败长得一模一样**。近 14 天 112 次 push 里 41 次拿到的就是这个空壳。**看到空输出必须另起一条短命令（`ls-remote` 约 1~2 秒不会 yield）取证，禁止把"没报错"当成功。**
  - **🔴 禁裸 `git push -u origin HEAD`（除非任务就是建 feature 分支并说明走 MR）**：worktree 里当前分支是 `codex/xxx`，这条命令会把活推到 `origin/codex/xxx`——**推成功了，但不在目标分支上**，且旧版 hook 只验"推的那条推成功没有"，照样盖 ✅。实锤：08-14 supreme preview 配置（gdconfig `781dcf9d` + x3-project 2 提交）就这样落在 `codex/frost-crafting-config-20260813` / `codex/hero-supreme-demo-festival-submit-20260813`，11 天后仍不在 dev/dev_festival。**要进主线一律显式写 `git push origin HEAD:<目标分支>`。**
  - hook 已于 2026-08-25 大修（`~/.codex/hooks/push_verify_hook.py`，模板副本在 `CodexRuntime/hooks/`）：修好 repo 定位（旧版把 payload 用 `json.dumps` 再正则，引号被转义成 `\"` 导致 37% 静默漏网）、修好 `HEAD:<目标>` 的比对对象（旧版误解本地同名旧分支，产生"不一致但领先 0 个提交"的自相矛盾误报）、新增**主线归属**报告（该提交在不在 dev/dev_festival/master/qa）+ 非主线分支警告 + 定位失败也出声。**看到 `主线归属: dev_festival=不含` 就是没送到，别汇报"已推送"。**
- **X3 客户端提交信息只接受 `x3(X3)-<Jira单号> 描述` 或 `X3NEW-中文描述`**：fix/feat/英文自由格式会被 commit-msg hook 拒收；中文消息用 `git commit -F -` 走 UTF-8 stdin。(×6；本周再犯 4)
- `jolt_verify` / Jenkins / 全历史查询 / checkout·fast-forward hook 类命令需要长超时（≥300s）+ 分段 wait，别用短超时杀掉验证进程；媒体轮询给检查调用留 ≥30s 网络余量。(×22；本周再犯 12)
- X3 TSV 表头多行且可能重复：找 `ID\t` 开头的真实字段行按列序解析，禁直接 `ConvertFrom-Csv`；`-split` 后先核列数再取列；**TSV 验收禁把 `git diff --check` 当硬阻断**（固定尾空列必报 trailing whitespace 假警报）；apply_patch 改 TSV 禁手工重建 tab 数；读 Text 表别套 ID 表解析器。(×14；本周再犯 10，ConvertFrom-Csv 已硬拦截)
- **ExportTable.py 必须从当前检出的 `Tools\table_exporter` 目录运行 `python ExportTable.py`，并验证 InputPath**：主入口把 `../../tsv` 按 cwd 解析；从检出根运行会误指到检出根的上两级并以“源文件夹不存在” exit 0 假绿灯。日志 InputPath 必须精确指向当前 worktree 的 `\tsv`，且真实处理目标表、最终出现 `protoc 成功` 才算导表成功。(×6；本周再犯 4；2026-08-21 纠正文案)
- **X3 隔离 worktree 不携带 junction/环境骨架**：服务端验证前先跑 `server/MakeLink.py` 并逐项核验链接真建出（WinError1314 时脚本仍 exit 0）；Unity batch 启动前给当前进程补 `ALLUSERSPROFILE=C:\ProgramData`；稀疏/嵌套 worktree 先核对工程骨架；独立编 C# 禁裸调 Mono 4.5 csc（缺 Encoding.CodePages），用 Unity 编译管线或 msbuild Roslyn 完整目录。(×13；本周再犯 11)
- **Unity 重编译/Play Mode 窗口期纪律**：重编译期间 MCP/HTTP 端点必空响应或暂时消失——先探活再调用，别把窗口期当故障；Play Mode 里连续刷程序集=运行单例失效异常刷屏，改代码先退 Play；Refresh 自动编译与 forced recompile 重叠会误报失败。(×22+；本周再犯 3)
- **MCP eval 只写最简表达式**：不支持 C# 泛型语法、链式调用会丢 target/落错运行时类型——复杂逻辑落成 C# 静态方法文件再 invoke（client.py eval 同罪）。(×13+；本周再犯 5)
- **本地热修编译前先停 GameServer**（运行中进程锁 DLL 必编译失败）；停服后的空进程校验 exit 非零=无结果不是失败。**GM/状态修改的权威在服务端实体**——只改客户端内存态会被服务端回包打回，GM 走服务端指令且核对 ID 域（配置ID≠ItemID）。(×5；本周再犯 1)
