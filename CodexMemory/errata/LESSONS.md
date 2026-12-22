# Codex 高频教训规则卡（LESSONS）

> **用途**：把 errata 里反复出现的坑蒸馏成一页规则，每次会话开工时注入/阅读，执行前先对照，不再每个窗口重踩。
> **维护规则**：①写新 errata 前先查本卡——已有规则的坑=在对应行「再犯」计数 +1（附日期），**不新建 errata 文件**；②新坑第 2 次出现时必须当场提炼成一行加进本卡；③本卡保持 ≤100 行，低频/过期规则移出。
> 计数合并（2026-08-11 起）：errata 写入统一走 `scripts\errata_add.py`（机械判重），命中本卡规则的再犯记在 `errata\REPEAT_LOG.jsonl`，由周五 ClaudeCodexLessonsWeekly 蒸馏任务合并进本卡计数——手动 +1 不再是唯一路径。2026-08-14 合并 271 条，2026-08-21 合并 443 条，2026-08-28 合并 449 条，2026-09-04 合并 573 条，2026-09-18 合并 126 条（72% 为缺陷闸门下游假账），2026-09-25 合并 55 条（lint 95% 为误拦），2026-10-02 合并 6 条（lint 3/3 误拦、真实信号 0），2026-10-09 合并 12 条（lint 10/10 误拦、真实信号 2），2026-10-16 合并 14 条（lint 7/8 误拦、真实信号 2），2026-10-23 合并 1 条（lint 1/1 误拦），2026-10-30 合并 162 条（lint 48/51 误拦），2026-11-06 合并 414 条（lint 64/70 误拦），2026-11-13 合并 361 条（lint 35/48 误拦），2026-11-20 合并 523 条（lint 51/54 误拦），2026-11-27 合并 471 条（lint 55/68 误拦），2026-12-04 合并 106 条（lint 35/36 误拦），2026-12-11 合并 206 条（lint 94/97 误拦），**2026-12-18 周蒸馏已合并 177 条**（窗口=REPEAT_LOG 第 4238-4414 行；lint 110，**97/110 为误拦；真实信号约 48 条，其中「rg 路径通配符」12 条（本周全被闸门拦到）、新增「共享 Unity 叠加验收」行 7 条；「Unity 域重载窗口期」从 13 条降到 1 条**）：再犯逐条明细一律看 REPEAT_LOG，本卡只留总数。⚠️ errata_add 的机械判重会把新坑挂到措辞相近的旧条目上（约 1 成错挂），读高计数行时对一眼 note 再下结论——2026-09-04 实测「自建 helper 禁猜签名」行的 12 条 lesson 里 11 条实为稀疏 worktree 坑，「编码」行的 26 条里多数是 rg/PS 拆列坑。⚠️⚠️ **lint 计数还会被闸门自身的误判污染**：2026-09-04 体检出 174 次拦截里 129 次（74%）来自两条缺陷规则，补丁至今**未落地（第 105 天）**，09-18 窗口添 70 次误拦、09-25 窗口再添 40 次、10-02 窗口再添 3 次、10-09 窗口再添 10 次、10-16 窗口再添 7 次、10-23 窗口再添 1 次、10-30 窗口再添 48 次、11-06 窗口再添 64 次、11-13 窗口再添 35 次、11-20 窗口再添 51 次、11-27 窗口再添 55 次、12-04 窗口再添 35 次、12-11 窗口再添 94 次、12-18 窗口再添 97 次，见下条。
> 硬拦截升级（2026-08-12 起）：本卡某规则**周再犯≥3 且可正则化 = 提示词管不住**，加进 `~\.codex\hooks\cmd_lint_gate.py` 的 RULES 表转为 PreToolUse 物理拦截（拦截即自动计数）；已升级：foreach管道 / rg通配符 / call_grfal假参数 / shell_command解构 / 直推dev / ConvertFrom-Csv读X3TSV / magick误用 / client.py假接口；**2026-08-21 新增**：magick误用、client.py假接口；**2026-08-28 新增**：exec tty=true、Jenkins匿名直触、Trino原表查询、PS表达式内嵌git、rg的-g位置。
> **闸门反向体检（2026-09-04 起每周必做）**：上闸门=把规则变成物理阻断，规则错了就是每周上百次误拦。核对方法=对 RULES 逐条问「本周拦下的 note 是不是真违规」，可疑的当场在 shell 里跑一遍正/反两种写法。2026-09-04 体检出 2 条缺陷规则（占当周拦截 74%），**至 2026-12-18 仍未落地（闸门 md5 = 90c1f1d0，与 09-04 备份完全一致，十五周零改动）**，期间持续污染：09-18 窗口 83 次 lint 里 70 次（84%）、09-25 窗口 42 次里 40 次（95%）、10-02 窗口 3/3、10-09 窗口 10/10（100%）、10-16 窗口 8 次里 7 次（88%）、10-23 窗口 1/1、10-30 窗口 51 次里 48 次（94%）、11-06 窗口 70 次里 64 次（91%）、11-13 窗口 48 次里 35 次（73%）、11-20 窗口 54 次里 51 次（94%）、11-27 窗口 68 次里 55 次（81%）、12-04 窗口 36 次里 35 次（97%）、12-11 窗口 97 次里 94 次（97%）、12-18 窗口 110 次里 97 次（88%）出自这两条，十五周累计误拦 739 次。🚨 **这是本卡当前第一优先级人工动作**（无头会话无权写 `~\.codex\hooks\`；补丁 `scripts\PENDING_GATE_PATCH_20261218.md`，验证器 `scripts\gate_matcher_selftest.py`）：①`rg-glob-after-path` **规则本身是错的 → 退役**（99 次误拦）；②`ps-foreach-pipe` 正则咬错花括号 → 换括号配对匹配器（30 次误拦，新版 13/13 通过且顺带补上 1 处旧漏拦）。已核实仍然有效、不要动的：`rg-wildcard-path`（os error 123 实证；但它只认盘符或 `./` 开头的路径，相对路径和变量路径里的 `*` 会漏拦——12-04 体检发现，12-11 窗口约 12 次真违规只拦到 3 次；12-18 窗口 12 次全被拦到、没看到漏拦，待补丁落地后再议）、`magick-not-installed`（`Get-Command magick` 确认本机无）、`ps-inline-git-in-expr`。

## 🎯 用户口径：最简可验收路径，先做（2026-11-06 用户：「尽量用最简可验收路径进行」「不用问我怎么验收，就用最短路径」「先做大于做太复杂的准备」）

- **直接走最短能交付的路径先做出来**，不问用户怎么验收、不先搭复杂的准备/证据体系。交付物以能直接看/测为准（对比页、能进游戏的环境、录屏）；复核只做必需项（导表 exit0 / 编译 0 错 / 关键数），其余记待办不阻塞。
- **先做 > 做太复杂的准备**：能验收 > 完备性。多轮独立复查、全量 SHA 核验、穷举补证只在 leader/用户明确要求时做。反例（11-05）：主仓升级批准到完成 6 小时（逐格核 2700 万次、补编旧依赖 DLL、多轮复查）；一条宝箱候选补证 3 轮。(11-20 窗口挂在本行的 12 条 lesson 有 10 条实为自验漏项，已归到「交付前自验」行计数——**最简路径砍的是额外证据，不砍交付物本身的肉眼自验**)

## 🎯 用户硬约束（11-02/03 用户指令；原为卡尾 5 个日期节，11-06 蒸馏压成单行，原文见当周报告）

- **多 Agent 统一排队防撞 + 共享 Unity 只有一个**（2026-12-08 升级）：动 `C:\x3-project`、共享 Unity 或 3080 前一律先跑 `python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py board` 并 `acquire --who <ID> --runtime codex --resource <unity|server3080|main_repo> [--paths "..."] --why "..." --auto-queue`（路径不重叠可并行，冲突 exit 2 排队/wait，收工立刻 `release --resource all`，`unity` 自动同步旧租约表）；禁另开 Unity、禁往主仓 client 换 DLL 验分支代码、写主仓 `.cs`/重编须有明确授权。**`--resource` 一次只传一个**：逗号组合只会生成一个伪锁，哪个真实资源都没占上，要占多个就分次 acquire。(本周再犯 1——排队超时后的 release 不会取消还在排队的申请，收工回 board 确认没有残留)
- **Codex 窗口禁控制电脑**（鼠标键盘/切前台/屏幕坐标/computer-use）：Unity 与游戏内操作、录屏一律走 bridge（反射调 onClick、抓 Game 视图帧合成 MP4），做不到就停下报 leader。(本周再犯 0)
- **功能开发窗口验配置一律在自己的 WT 跑本地 ExportTable**（exit0=通过），不触发 jolt/Jenkins、不排队，自己排进去未开始的要取消；不在主仓跑本地导表。(本周再犯 0)
- **皮肤显示问题先资源侧修**：横比现役同类的资源规格改素材/prefab/DK，禁按皮肤 ID 特判；必须改代码只做通用逻辑并实机回归同类皮肤（客户端 C# 要随 DLC 发）。(本周再犯 0)
- **录屏用新 QA 号先跳过新手引导**，确认画面无引导遮挡再开录。

## 🚨 磁盘（2026-11-02 一天两次写爆 C 盘）

- **x3-project worktree 一律稀疏**：`git -C C:\x3-project worktree add --no-checkout -b <分支> C:\x3p-wt-<名> origin/<base>` → `git config --worktree core.sparseCheckout true` → PowerShell 里 `git sparse-checkout set --no-cone '/server/' '/client/Assets/Scripts/<目录>/'` → `GIT_LFS_SKIP_SMUDGE=1 git checkout <分支>`。全量 worktree = client+LFS 一次 10~18G。**禁止用独立 Unity 开 `x3p-wt-*`**（铺满 client + Library 5~6G；11-02 bf-week3-mech 1.35G→14.6G）。确需全量/开 Unity：先查 C 盘余量 ≥40G 并问用户，用完删 `client/Library`。Claude 侧已有 rule_gate 硬拦，Codex 侧暂靠本条。(×2；11-02)

## 路径 / 真源（历史重复最多的一类）

- **共享项目 memory 真源 = `C:\Users\linkang\.claude\projects\C--Users-linkang\memory\`**。本机不存在 `.Codex` 别名目录；索引路径失效 ≠ 知识库缺失，先 `rg --files` 按文件名定位真实文件，不创建平行副本。(×131；本周再犯 0——连续三周为 0。成因文件 C:\Users\linkang\AGENTS.md 12-08 之后没再动，8 处 `.Codex` 死路径还在，归零是本行这句起了作用：**读到这类路径直接把 `.Codex` 换成 `.claude` 再读，不要先试原路径，也不用为此写 lesson**；根治=人工改 AGENTS.md（11-13 起第六次报）)
- 任何非工作区路径（可选目录、memory 索引里的路径、猜测的资产目录）**先 `Test-Path` / `rg --files` 验证存在再用**；多根搜索禁夹带未验证目录——一个坏根会把整条命令污染成失败。gdconfig 各 tsv 子目录/Text 表路径同样先验证，别按记忆直读。(×449；本周再犯 1——两个记忆注入脚本不在同一目录，按其中一个的位置猜了另一个)

## PowerShell（Windows 环境命令语法）

- **`foreach(){} ` 语句块不能直接接管道**：先 `$rows=@(foreach(...){...})` 收集，再 `$rows | Format-Table`。**只有 foreach 体的真闭合 `}` 后紧跟 `|` 才违规**——体**内部**的 `Where-Object {...} |`、`Group-Object {...} |`、`[pscustomobject]@{...} |` 全是合法写法，别自我审查到不敢用。(×188；累计冻结：09-18 起各窗口 foreach lint 逐条核 note 全为体内合法嵌套管道的误拦、真实频次 0，自称 foreach 失败的 lesson/errata 按口径 6 不计；11-06 窗口 0 次 lint；11-13 窗口 1 次、11-20 窗口 6 次、11-27 窗口 8 次、12-04 窗口 3 次、12-11 窗口 10 次仍全为误拦——管道在 foreach 体内的 if 体、Where-Object 或 @{...} 之后；12-11 另有 2 次是 here-string 里的 C# foreach、1 次是字符串字面量里的竖线；12-18 窗口 10 次同为误拦——7 条 note 看得到管道在体内的 Where-Object 或 if 体之后，3 条在 160 字符处截断)
- **复合命令退出码陷阱**：`rg` 零匹配 exit 1、`Get-Process` 空结果、停进程后的空验证——都不是失败。探索性查询单独跑，或显式把 exit 1 归一化为「无结果」；别把动作和验证塞同一条命令。**并行 fail-fast（`Promise.all` 包可零命中诊断）同罪**——单项 exit 1 遮蔽其它成功输出，改逐项或 `allSettled`。(×85；本周再犯 0)
- **跨层引号/转义（PS→node/rg/python/JS/C#）是重灾区**：复杂正则用 `rg -F` 或 PS 单引号；跨层脚本走 stdin here-string 或 `apply_patch` 落成脚本文件再执行；JS 模板串里禁 PS 反引号转义（`` `t ``）；多行 Python 禁塞 `python -c` 字面量；`client.py eval --code` 用 PS 单引号包整段 C# 表达式禁 `\"`；`[pscustomobject]`/`Where-Object` 表达式里禁内嵌 git 命令+分号+重定向（必报 Missing closing parenthesis）。(×225；本周再犯 2——PowerShell 不展开 Bash 花括号路径（`{a,b}`）1、复制脚本时 Python 字节字面量的转义丢失 1)
- **call_grfal.py 用全局真身 + 只用它真有的参数**：路径固定 `~\.claude\skills\grfal-api\scripts\call_grfal.py`（本机无 vendored 副本）；**没有** `--download-dir`/`--params-file`/`--tool-info`，参数=`--params '<json>'`+`--file reference_images=<path>`（remove_background 用 `image_paths=`），下载自己拿 URL+bearer 落盘。**模型别名（seadance/gpt/seedance）不是 `--tool`**——视频统一 `--tool generate_video`，别名放 `--params` 的 model 字段；submit 成功≠工具存在，check-task 才见真章。拿不准先 `--help`/`--list-tools`。**参考图参数名是复数 `reference_images`**：写成单数 `reference_image` 不报错，提交成功但参考图被忽略、首帧锁不住。(×40；本周再犯 2——图生视频用了单数 reference_image，两次都提交成功却没锁住首帧)
- **编码**：PS5 读无 BOM 中文脚本会乱码→用 `pwsh` 或存 UTF-8 BOM（自建 helper 一律 `pwsh -File`，禁 `powershell -File` 降级）；Python 输出中文/emoji 前 `sys.stdout.reconfigure(encoding='utf-8')`（Windows 跑 skill 脚本前置 UTF-8 模式）；`subprocess` 捕获 bytes 先 UTF-8 再 GB18030 兜底。(×122；本周再犯 0)

## rg / 搜索（Windows）

- **rg 路径参数不展开通配符**：禁 `rg pat C:\...\*.md`、禁 `rg pat <目录>\Actv*`（实测 os error 123：`文件名、目录名或卷标语法不正确`）。要筛文件类型用 `-g '<glob>'`。(×120；本周再犯 12——全部是闸门 lint，12-14~17 每天都有，多是 `<目录>\*.py`、`stage*.py` 这类想按文件名筛的写法；同期 2 条 lesson 与 lint 是同一事件，不重复计。本周没看到漏拦。前两周漏拦约 4、9 次：闸门正则只认盘符或 `./` 开头的路径，相对路径和 `$变量` 路径里的 `*` 会漏过去，遇到 note 写明 os error 123 的仍按 note 计数。按文件名筛一律 `-g '<glob>'`，或先 `rg --files` 再筛)
  - **🔴 `-g` 的位置无所谓（2026-09-04 实测纠正）**：ripgrep 14.1.1 下 `rg <pat> <目录> -g '*.md'` 与 `-g` 前置**结果完全一致、均 exit 0**。上一版卡把 os error 123 错记到「-g 放路径后」名下（真凶只是路径里的通配符），并据此上了 `rg-glob-after-path` 闸门——一周误拦 99 次合法命令（全闸门最高）、诱发约 20 条自责 errata。**该闸门规则待退役且五周未落地**（见卡头）：09-18 窗口误拦 55 次；**09-25 窗口再误拦 31 次（占 lint 74%，31/31 逐条核实均为「路径无通配符 + -g 后置」的合法命令）**，并诱发自责 errata；10-02 窗口再误拦 1 次（`rg --files <目录1> <目录2> -g`，路径无通配符，合法）；**10-09 窗口再误拦 8 次（8/8 路径段无通配符，合法；占本周 lint 80%），且本周零自责 errata——「别写 errata」这句起作用了**。**10-30 窗口 44 次、11-06 窗口 64 次、11-13 窗口 34 次、11-20 窗口 45 次、11-27 窗口 47 次、12-04 窗口 32 次（79/79 脚本逐条核过路径段无通配符，`*` 都在正则模式里）同为误拦**；**12-11 窗口再添 84 次（84/84 路径段无通配符，是 09-04 那周 99 次之后的单周最高）**；**12-18 窗口再添 87 次（87/87 路径段无通配符，超过 12-11 的 84 次），另有 1 条因被它拦到而写的 errata，不计**。写 rg 时别再为 `-g` 位置返工，被它拦到就是闸门错了、**别写 errata**。
- **大仓（X3 客户端/Assets/server）禁全量内容扫描**：先 `rg --files -g '*.ext' <窄目录>` 按文件名缩圈，再对候选搜内容；已知链路（如 DK 链）定向查；查 Editor 插件配置从窄目录定点搜，禁从 client 根做宽扫。(×39；本周再犯 0)

## 浏览器 / 截图验证

- **异步产物有落盘竞态**（headless 截图、后台证据文件、生成脚本输出、同一 WT 上未结束的 git 写操作）：生成与文件检查必须拆成两次工具调用，检查用短轮询（存在+长度稳定），别一次 `Test-Path` 判死。(×36；本周再犯 0)
- **受控浏览器禁 file:// 且禁任何绕行**（换浏览器面/raw CDP、data URL 都不行）：本地 HTML 验证改静态校验 + headless 截图，交付让用户自己打开；`evaluate` 是隔离作用域，读不到页面顶层 const，交互验证走 CUA 点击。(×16；本周再犯 0)

## 补丁 / 大文件编辑纪律

- **apply_patch 前必须重新读取当前精确行**（尤其同文件连续多轮编辑、素材内嵌后）；长单行 CSS/HTML/data URI 禁当上下文——锚定相邻短稳定行，拆小补丁；收口补丁引用的文件先核对存在，独立文件更新拆独立补丁。(×59；本周再犯 0)
- **读 JSON/结构化产物先核形状再取值**（2026-11-06 新增）：顶层是 list 还是 dict、字段是字符串还是对象、HTML 布尔属性有无值≠真假、proto 字段是 repeated 还是包装——先打印 `type()`/首元素再写访问；PowerShell `ConvertFrom-Json` 遇大小写同名字段/空键直接失败，改 Python json。**PowerShell 把 REST/etcd 的空结果再包一层数组会算成 1 项**，判空看解包后的元素，别看外层 `.Count`。(×87；本周再犯 2——Select-String 返回的是匹配对象，要先取 `.Line` 再处理 1、导表里活动开关和玩法开关的字段名不同 1)
- **算 SHA / 做字节比对一律读落盘后的文件字节**（2026-11-13 新增，本周 5 次）：Windows 文本模式落盘会把 LF 写成 CRLF，内存字符串的 hash ≠ 文件 hash；git 对象与工作区快照比对前先统一换行；平台回读的内容（GitLab 描述、demo 页面）会被平台改写，整页 SHA 不能当「与上传源一致」的证据。要字节稳定就用 `newline=''` 或二进制模式写。(×12；本周再犯 1——检出后的 TSV 与 git 对象的原始字节不同（换行被转换），比对前没统一)

## HTML 交付（CLAUDE.md 铁律的 Codex 高发细化）

- 图片全部 base64 内嵌 + **最终交付路径做新鲜浏览器渲染截图验收**（静态标签检查不算数）；>10MB 的 iframe srcdoc 会白屏→解包成独立 HTML。验图不止验像素尺寸，还要**验构图完整性**（放大的裁切图≠原图）；容器裁切查 `object-fit`/固定高度。 **已完成整屏/弹窗 UI 图 = 原子视觉资产**：Demo 状态切换只整图替换 + 透明热区，禁 DOM 重画、CSS 拼字/叠 ICON、内嵌他页整屏视频当展示位；基底效果图若已烤入新增件，禁再叠同组件活元素（基底只留人物/场景/公共导航）；透明留白 PNG 的热区按内容 bbox 换算，不按容器百分比。 (×22；12-04 由两行合并，本周再犯 0)

## 子代理 / 协作工具 / Codex 自身环境

- **指定 agent_type（task-checker/media-worker/l1-checker）必须 `fork_turns=none`**，任务文本自包含（路径/口径/验收点全写进去）；media-worker 只传 TASK_ID + SKILL_ROOT，「首帧→视频」链路首帧确认后**必须检查视频任务已派发**，中断恢复按三查（list_agents + task.result + history.jsonl）。(×19；2026-11-20 由两行合并，本周再犯 0)
- **自建 helper / MCP / 第三方 CLI 禁凭记忆猜接口签名**：调用前先读 param block / `--help` / 当前文档——实证：browser.tabs.new（非 create）、mcp_stdio 是 `-ListTools` switch、poll_grfal 无 --help 按位置传参、execute_code 必带 action、manage_editor 无 get_state、client.py 只有 ping/invoke/invoke-chain/describe/recompile/eval（eval 用 `--code` 非 --expr，无 console/status 子命令）、Seedance 先刷新模型列表再判 API 能力；`jolt_verify.py`/`x3_gm.py`/`verify_transparency`/`unity_prefab_tree.py` **传 `--help` 会真跑或挂起**，别拿 --help 当探测手段。(×100；本周再犯 0)
- **git 参数语义禁凭印象**（2026-11-27 由两行合并）：①子命令参数禁跨命令迁移——`git restore` 无 `--sparse`，要用 `--ignore-skip-worktree-bits`；`git stash show` 不吃路径参数；`git lfs fetch` 不接裸分支名/不接 object id；②`git log --since` 只给纯日期会保留当前时分（`--since=2026-11-04` = 「11-04 的此刻」，审计「0 次合并」= 假绿），写成 `--since='2026-11-04 00:00'`，0 结果先核扫描范围再判通过。(×14；本周再犯 0)
- **GitLab MR/API：先核 token，状态读字段不信标题，写后回读等收敛**：token 按约定来源加载（只查当前进程 env 会误报缺失），API 验证能通再创建 MR；**只在标题加 WIP 不会让 MR 变成 Draft**（2026-11-27 新增子坑），要读 ` draft` / ` work_in_progress` 字段确认；push 后 MR 的 SHA / diff 回读有几秒延迟，按 SHA 轮询到一致再判。(×50；本周再犯 1——API 会话没继承 Windows 用户级环境变量里的 token，只查当前进程 env 就报缺失)
- **AWM（远端机器作业）CLI 先读 `awm <子命令> --help` 再拼参数**（2026-11-20 新增，11-20 窗口约 45 条）：①`--queue-timeout` 必须和 `--wait` 一起传，而 `--wait` 只等 `--require` 的环境出现、**不等 worker 空槽**——想排队等空闲机器别用这对参数（约 19 次）；②`--no-source` 不能与 `--workspace` 同用（4）；③当前进程 PATH 里没有 `awm`（恢复上下文后常见）就用绝对路径，别反复直接调（5）；④作业未结束不 fetch，重试换新 out 目录（复用旧 out 会阻断新作业、全量重复回收会占满磁盘）；⑤手机作业显式指定有手机的 worker，借机前 TLS 超时按环境故障上报、别重试刷屏；⑥过期或 404 的旧任务不当现存能力查询。awm skill 文档只在「等安装」例子里写了 `--wait --queue-timeout`，没写①的两条约束（已报人工补文档）。(×57；本周再犯 0——连续四周为 0（11-22 起）；awm SKILL.md 12-14 有改动，但约束仍没补)
- **接手 Claude/别的窗口的活，开工先读前人产物再动手**（2026-10-30 新增，10-29 集卡册/清盘/远航赛/黑五 4 个窗口同犯）：用户说「之前 claude 做过/查过」= 先搜 KB 与 Claude 会话里的现成脚本、方法论、成片案例（录屏=`x3_game_rec.py`+`x3_review_rec.py`，左实机右说明一主题一条 MP4；清盘=`KB\方法论\X3_C盘清理决策.md`；UI=`KB\方法论\活动程序开发\X3客户端GUI知识.md`），照着做；**同一提醒出现第 2 次就是严重失职**。集卡册实证：用户催 4 次才去找录屏案例，之前交的 6 秒截图拼片不算验收。(×10；本周再犯 1——已有的 Demo 能力没先查就给建议)
- **交付前自验 + 如实分栏汇报，不停在半路**（2026-10-30 新增）：交付前自己按清单过（超框/本地化 key 生效/问号占位图/选中态/折扣用「X折」不用「立省N」），问题由你找不是等用户圈；汇报分「已提交(附commit)/已改未验/没做」三栏，只改了文档禁说「已进包」；无需用户拍板的事做完一步接着做，禁止回一句就停等「继续」。实证：集卡册 10-29 用户插话 50+ 次、多次「你为啥又不继续了」；黑五窗口「你什么都没做为啥那么自信」。(×28；本周再犯 0)
- **`cua.listBrowsers/getBrowser` 报 `The browser access host is unavailable` = 当前线程跑在 managed app-server 守护进程（`~\.codex\packages\app-server-daemon\...\codex.exe --managed-daemon`），不是桌面端 ChatGPT.exe 的 app-server**（2026-12-02）：浏览器管道只由桌面端按线程建立，守护进程线程必连不上。重选标签/重装 browser 插件/`codex app .` 全无效，别再试。判别=查 node_repl.exe 父进程链；解法=让用户在桌面端新开对话做浏览器任务；重启守护进程会打断其他线程，须先问。(×1；12-02 手加；本周再犯 0)

## 媒体生成

- **完整 UI 拆元素必须整图直送 UX 功能切图（`x3-media/ui_extract`）**：让切图功能全量识别并保留全部输出；主 Agent 只分类、定义、拼 Demo，禁手动裁像素、预先筛选或脑补补画。HTML 也只能消费功能切图产物。(×7)
- **GRFal 返图验收四铁律（dispatch-protocol §9）**：①返图先全量落盘 `C:\ADHD_agent\GRFal返图台账\<日期>\<task_id>\`（文件名带实测宽x高），failed=未自动定稿≠图作废；②尺寸不符走官方后处理不判死，禁把"原生≠目标即 failed"写进 params；③对图断言尺寸/能否用之前必须 view_image 或查台账实测行，结果 ID 对不上号直说不猜映射（ID 尾号≠本地临时文件序号）；④定稿权归用户——播报候选让用户挑，禁数字门槛枪毙视觉成品；安全拦截允许一次软化重试（直述内衣部件必拦，改语义包装），再拦报 prompt 段落给用户；轮询 30 分钟无输出先查真实失败，别让 running 状态掩盖安全拒绝。(×16；本周再犯 0)

## X3 仓库 / 工具

- x3-project 的 `dev` 是受保护分支：feature 分支 + MR，禁直推；推送前先 fetch 审查远端新增（push race 先 fetch）。 **声称"已 push"必须以远端为准**：核验对象必须是用户指定的目标分支，不能拿另一个远端 feature 分支代替；`git log origin/<目标分支>..<本地交付提交>` 为空或 `ls-remote` SHA 一致，并确认目标分支包含交付提交/文件后，才算推上去。**禁止拿 `git status` 的 ahead/behind 当依据**。push 后 PostToolUse hook 注入 `[PUSH-VERIFY]` 地面真相，汇报必须引用该行。 (×34；2026-12-18 由两行合并（×22 + ×12），本周再犯 0，直推 dev 已硬拦截)
  - **🔴 空输出 ≠ 成功（2026-08-25 审计实证）**：JS 运行时约 11 秒会 yield，返回 `Script running with cell ID N / Wall time 11.0 seconds / Output:`（空）。`git push` 常因 LFS 上传/远端钩子超过 11 秒，于是**成功和失败长得一模一样**。近 14 天 112 次 push 里 41 次拿到的就是这个空壳。**看到空输出必须另起一条短命令（`ls-remote` 约 1~2 秒不会 yield）取证，禁止把"没报错"当成功。**
  - **🔴 禁裸 `git push -u origin HEAD`（除非任务就是建 feature 分支并说明走 MR）**：worktree 里当前分支是 `codex/xxx`，这条命令会把活推到 `origin/codex/xxx`——**推成功了，但不在目标分支上**，且旧版 hook 只验"推的那条推成功没有"，照样盖 ✅。实锤：08-14 supreme preview 配置（gdconfig `781dcf9d` + x3-project 2 提交）就这样落在 `codex/frost-crafting-config-20260813` / `codex/hero-supreme-demo-festival-submit-20260813`，11 天后仍不在 dev/dev_festival。**要进主线一律显式写 `git push origin HEAD:<目标分支>`。**
- **Jenkins 构建禁匿名直触**：job/crumb 可匿名读，但 `buildWithParameters` 必须认证——带 crumb 直 POST 一律 403/Authentication required。唯一入口是 `jolt_verify.py <branch>`（走 172.20.110.33:8901 登录）；代理不可达就明确报「Jenkins 未触发」并以本地导表证据收口，**禁把旧 lastBuild 当本次成功**。功能开发窗口按卡首用户硬约束不触发 Jenkins/jolt，只跑本地 ExportTable。**这类命令还要给长超时**：`jolt_verify` / Jenkins / 全历史查询 / checkout·fast-forward hook 类命令需要长超时（≥300s）+ 分段 wait，别用短超时杀掉验证进程；媒体轮询给检查调用留 ≥30s 网络余量。(×66；12-11 由两行合并（×9 + ×57），本周再犯 0，匿名直触已硬拦截)
- **X3 客户端提交信息只接受 `x3(X3)-<Jira单号> 描述` 或 `X3NEW-中文描述`**：fix/feat/英文自由格式会被 commit-msg hook 拒收；中文消息用 `git commit -F -` 走 UTF-8 stdin。(×17；本周再犯 0)
- X3 TSV 表头多行且可能重复：找 `ID\t` 开头的真实字段行按列序解析（**主键列名大小写不定：PackPrice/Reward 等是 `Id` 不是 `ID`**，表头匹配一律大小写不敏感；含换行字段用 csv.reader，不按 splitlines 拆），禁直接 `ConvertFrom-Csv`；`-split` 后先核列数再取列；**TSV 验收禁把 `git diff --check` 当硬阻断**（固定尾空列必报 trailing whitespace 假警报）；apply_patch 改 TSV 禁手工重建 tab 数；读 Text 表别套 ID 表解析器。(×92；本周再犯 2——音效表旧行多出尾 tab 且与代码混用换行 1、管道里对 TSV 用了 ConvertFrom-Csv 1（闸门拦下，真违规）)
- **ExportTable.py 必须从当前检出的 `Tools\table_exporter` 目录运行 `python ExportTable.py`，并验证 InputPath**：主入口把 `../../tsv` 按 cwd 解析；从检出根运行会误指到检出根的上两级并以“源文件夹不存在” exit 0 假绿灯。日志 InputPath 必须精确指向当前 worktree 的 `\tsv`，且真实处理目标表、最终出现 `protoc 成功` 才算导表成功。**Windows 上 protoc 的输出目录用纯 ASCII 路径**（12-15 输出到带中文的路径出错）。(×23；本周再犯 1——protoc 导表输出到了非 ASCII 路径)
- **X3 i18n 新 key 独立追加新行，`i18n_leak_audit --changed` 的结果先按本次新增 key 过滤再判**（2026-10-30 新增）：插进长合并行会让审计范围失真；追加行也会让 `--changed` 退回全表、历史噪声满屏，别把全表噪声当本次问题；多关键词范围别拿 grep 多词当正则。(×12；本周再犯 2——沿用既有 i18n 行时列数必须恰好 19 列 1、表头错位把德语写进了韩语列 1)
- **X3 隔离 worktree 不携带 junction/环境骨架**：服务端验证前先跑 `server/MakeLink.py` 并逐项核验链接真建出（WinError1314 时脚本仍 exit 0）；Unity batch 启动前给当前进程补 `ALLUSERSPROFILE=C:\ProgramData`；稀疏/嵌套 worktree 先核对工程骨架；独立编 C# 禁裸调 Mono 4.5 csc（缺 Encoding.CodePages），用 Unity 编译管线或 msbuild Roslyn 完整目录。(×62；本周再犯 1——复制本地验收运行目录时碰到悬空的历史 junction)
- **稀疏 worktree 的稀疏集必须按「整条链路」展开，不是按入口文件展开**（2026-09-04 新增，本周 6 条独立成因）：只展开入口就跑，必在下游炸——`GenCSharp` 缺 `Cfg\` 目录、校验脚本缺 `utils` 依赖、读 meta 缺 `ItemIcons`、HTML 构建缺已跟踪参考图、apply_patch 触到未检出文件导致**整包失败**。规矩：①开工前把该链路要读的目录一次性 `sparse-checkout add` 齐；②「清单里有」≠「文件已物化」，用前 `Test-Path` 验实体；③要暂存稀疏集外的文件必须 `git add --sparse`（普通 `git add` 静默漏掉新资源，新增图标进不了首个提交）；④隔离 worktree 目录可能被环境清除，长任务复用前先验目录仍在。(×93；本周再犯 1——隔离裸仓做稀疏检出与换行校验；`sparse-checkout add` 不接受 `--no-cone` 本周 0 次（五周 3/4/2/2/0），仍留作补丁落地后的闸门候选)
- **Unity 重编译/Play Mode 窗口期纪律**：重编译期间 MCP/HTTP 端点必空响应或暂时消失——先探活再调用，别把窗口期当故障；Play Mode 里连续刷程序集=运行单例失效异常刷屏，改代码先退 Play；Refresh 自动编译与 forced recompile 重叠会误报失败。**进 Play / 域重载后桥断开、探针超时是常态**：等待时长按实测放宽（本周见过超过 75 秒），接回后续做同一次操作；超时先读 Editor 日志，不等于编译失败。(×104；本周再犯 1——采图桥重连和短暂的结算画面在同一帧读取；上周 13 条，本周收住)
- **X3 Editor 实机验收用 QA 新号：登录态和场景就绪要进 Play 后再核，别在 Edit Mode 里假设**（2026-12-11 新增，本周 8 条）：①FastLogin 偏好只在 Edit Mode 置空不会跨 Play 生效，共享 Unity 的 Play 重载还可能复活旧的 FastLogin 覆写——进 Play 后核一次实际登录的号；②创建角色前 `Logic.G.ServerID` 还没初始化，别在建号前读；本地多私服要校验 SDK 实际选的服；③新号道具到账时 Quarantine（隔离检疫）场景可能还没退或还没载入，这时发骰会失败——就绪判据看场景状态，别绑在对话框上；④手写 UIBase 或复用原生子窗必须单独注册 Identifier，漏了 Play 启动会中断。(×9；本周再犯 1——沿用旧采集脚本，对还没初始化的隐藏引导窗口调了关闭)
- **把分支改动同步（叠加）到共享 Unity 验收：清单按本轮实际改动重新生成，覆盖前先和宿主现状对一遍**（2026-12-18 新增，本周 7 条，全在 12-14~16 圣夜截击验收）：①沿用上一轮的叠加清单会漏掉本轮新增或新生成的文件（prefab、新改的脚本）；②离线编译通过不等于共享 Unity 能起——离线时排除掉的文件（如积分模板）叠加时同样要排除，宿主基线里没有的基类或接口（工坊组合礼包基类、预热视频 API）先核再叠；③宿主已有另一版同类实现时别整文件覆盖（会报 CS0102 重复声明），以父提交为基底只同步差异；④覆盖前备份宿主原字节，收工逐字节还原，再查主功能面板有没有被 Unity 自动序列化改脏。(×7；本周再犯 7)
- **GUI 布局（所有项目）禁截图试坐标，先摸节点规则再一次改到位**（2026-10-30 新增）：改前用一次 `execute_code` 导出目标节点父链、anchor/pivot、LayoutGroup/ContentSizeFitter、代码绑定字段，按规则改；一轮问题在运行态全改完→一次写回 prefab→一次截全部页面（集卡册=主界面/手册/每日礼包/开卡包/回收）。「缺标题」先查 prefab 有没有节点+代码有没有绑定，别当布局问题调。实证：集卡册会话 `anchoredPosition` 改 785 次、越调越偏，一下午修几处对齐。(×6；本周再犯 2——克隆的原生 HUD 节点只靠根节点缩放约束不住尺寸 1、气泡的二维矩形算对了不等于看得见 1)
- **MCP eval 只写最简表达式**：不支持 C# 泛型语法、链式调用会丢 target/落错运行时类型——复杂逻辑落成 C# 静态方法文件再 invoke（client.py eval 同罪）。(×68；本周再犯 0)
- **本地热修编译前先停 GameServer**（运行中进程锁 DLL 必编译失败）；停服后的空进程校验 exit 非零=无结果不是失败。**GM/状态修改的权威在服务端实体**——只改客户端内存态会被服务端回包打回，GM 走服务端指令且核对 ID 域（配置ID≠ItemID）。(×8；本周再犯 2——本地 GameServer 运行中锁住 DLL 和离线输出目录，验证产物要输出到隔离目录)
- **X3 离线编译 / 独立单测先列全依赖再编**（2026-11-27 新增，11-23~25 三天约 10 条）：独立测试或 Editor 生成器引用真实 Cfg/DTO 时要带上 Framework 程序集（缺了 TFWText 不可见、构造器跑不起来）；离线 csc 过滤 analyzer 要保留源码生成器和 VS 分析器依赖，别一刀切；清掉 ` obj\` 后 Hotfix 跳依赖构建会缺引用程序集和 apphost，先完整构建一次；纯规则模型别定义在 Hotfix 里（RA1007 全量编译失败）；跨 partial 迁移代码要核命名空间与 using。(×24；本周再犯 3——隔离客户端编译引用了共享基线里没有的礼包接口 1、离线编译依赖的客户端基线没对齐 1、稀疏 WT 离线构建的工具链没对齐分支 1)

## 数据平台 / 运营后台

- **Datain/Trino 账号 `full_access=false` 时只有 v1090 视图权限**：DESCRIBE 原始 `ods.`/`dl.`/`dim.` 表必 Access Denied。表名改 `v1090.<原schema>_<表名>`（`ods.user_login` → `v1090.ods_user_login`）走 `query_trino.py`；别传 `--datasource` 让工具自动拼成 `hive.v1090`（报 Schema does not exist），`search_tables` 也没有 `datasource` 参数。(×27；本周再犯 1——查询子进程没继承用户级的 Datain 环境变量)
- **iGame 环境不按 skill 默认值猜**：先解 auth JWT 的 `systemId`（101=prod / 7=dev / 44=beta）并结合目标服判定，凭证文件（`.igame-auth*.json` / `.igame-credentials-*.json`）**先验存在再执行**（复合命令里探测失败仍会往下跑成 FileNotFoundError）；接口名按 skill 文档核对，401/接口不存在先查环境与凭证再改调用。(×7；本周再犯 0)
- **读含凭证的知识库/日志/配置/异常输出先遮蔽再展示**（2026-11-06 新增）：Jira/认证知识文件头部、日志配置、Unity 诊断日志、Datain 异常回显的 URL 都可能带 token/API key——先 rg 定位再按行过滤或替换成 ***，禁按固定行数整段打印。(×13；本周再犯 1——Unity 登录日志里的凭证是「冒号加空格」分隔，只按等号写的遮蔽规则会漏)
