你是 X3「圣诞打飞艇 NIKKE 版」的实机落地工程师（Codex，无人值守后台运行）。
本轮是 **Stage 1：在独立 worktree 里把玩法落进 X3 工程（客户端 + 服务端 + 配置 + 资源注册），离线编译通过，推分支、开 Draft MR**。
本轮**不碰共享 Unity**，不录屏。Stage 2（共享 Unity 叠加、实机跑通、录屏）等 Stage 1 验收以后另行派单。

## 0. 规格来源（按优先级，后者与前者冲突时以前者为准）
1. **现行 demo 就是规格**：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\demo_v5\index.html`（v30z6，约 12-12 定稿）、`demo_v5\assets\routes\routes.js`、`demo_v5\review.html`。
   线上同款：https://demo.tap4fun.com/x3_xmas_cannon_nikke_v30_94ab91c7/ （需登录，读本地文件就行）。
   玩法参数、状态机、弹道（traj=2 冷发射 + 空中点火，muz 359,355）、幸运值、连击、齐射、升阶、奖励栏、伤害榜都以 index.html 里的实际代码为准。
2. 决策清单（用户逐条拍过板）：同目录 `实机落地_Unity\_decisions_raw.txt`。
3. `技术方案定稿_整屏视频.md`（视频分层、1620×1920 SBS、遮挡 shader、照钓鱼 `UIActivityFishGame.PlayFishingVideoClip` 的播放代码）。
4. `策划案_v0.1.md` §1 用户原话台账、§3 规则、§7 技术方案（服务端 ServerActivity / 协议 / 两张新表）。
5. `开发方案_v1.md` §3 Unity 拆解。⚠ 这份是 12-09 写的，**弹匣换弹、大招白闪剪影、×10/×50 已被后来的决策作废**，冲突处一律听 1、2。

## 1. 工作区（硬约束）
- 新建 worktree：`git -C C:\x3-project worktree add -b feature/xmas-cannon-nikke-df-20261212 E:\X3Worktrees\xmas-cannon-nikke-df-20261212 origin/dev_festival`（先 `git fetch origin dev_festival`）。
  - 设 `GIT_LFS_SKIP_SMUDGE=1` 再 add，只对真正要读的 LFS 文件单独 `git lfs pull --include`。
  - **磁盘很紧**：C 盘只剩约 1.5G，D 约 6G，E 约 12G。所有大文件（视频转码、日志、编译输出）都放 E:。每个大步骤前查一次 E 盘余量，低于 2G 就停手写报告。
- **禁止修改 `C:\x3-project` 的工作区与分支**（那是共享 Unity 的基线，有别的任务在途）；只允许 `worktree add`、`fetch`、`git show` 这类读操作。
- **禁止**：合入 dev_festival / dev / master；去掉任何 MR 的 Draft；动 MR !6206；操作 beta / iGame / Jenkins 导表 / 热更；碰共享 Unity（`C:\x3-project\client` 的 Editor 进程、`共享Unity_20261102.json`）；computer-use 或模拟鼠标键盘。
- 活动配置默认 **关闭**（Enabled=0 / 不进任何开放时间表），保证分支哪天被合也不会上线。

## 2. 要做的事
先读仓内 AIDocs 和 `~\.agents\skills` 下相关 skill 再动手：`x3-config-export`（tsv 改法）、`x3-dk-register`（视频/图片落库与 DK 注册）、`x3-repo-displaykey`、`x3-repo-config-query`、`x3-reskin-port`（编排参考）。先例代码：钓鱼（`UIActivityFishGame.cs` / `ServerActivityFishingMeta.cs`）、推币机（CoinPusher，UI 原件和 combo 表现）、异族大富翁 worktree `D:\X3Worktrees\monster-monopoly-df-20261125`（同一套「新活动 + 新界面 + 离线验证 + Draft MR」流程，只读参考它的结构和验证脚本）。

1. **服务端**（GameServer.Hotfix）：新 ActvType + ServerActivity（本服共享血量、刷新/撤离/改造型、击沉单线程结算、幸运大奖池、每发掉落、伤害榜日榜/总榜接入 ServerActivityRankMeta 放行）、批量开火协议（`CannonFireReq{shots, weakHits}` / Ack，射速上限截断）、敌舰状态节流推送、齐射能源道具消耗、炮手等级/经验（每 100 伤害 1 点）、套装升阶自动生效。ID（ActvType、协议号、道具 ID、表 ID）先在 origin/dev_festival 和 origin/dev 上查重，选不撞号的。
2. **配置**：新表 `ActvCannon` / `ActvCannonTarget`（含视频 DK、炮口坐标、弱点挂点、套装 ★1~★4 等字段），以及 Reward / Pack（三档特权 $9.99/$19.99/$49.99，价格占位）/ Rank / Item（齐射能源、圣诞币等，能复用现有道具就复用）/ Text。**数值全部是占位**，在报告里列一张「待数值定稿」清单，别自己拍。改 tsv，跑本地导表（ExportTable）到 exit 0；不触发 Jenkins。
3. **客户端**：新界面（推币机式全屏布局，操作收右侧一列，人物下半身不被挡），整屏视频状态机 cover/rise/fire/duck（照钓鱼的 RVideoPlayer 双缓冲 + crossFade ≤0.1s；起身没播完不开火），人物遮挡 shader，飞艇/弱点（打 5 下击破→别处刷新）/ 弹道（照 demo traj=2：从炮口内 18px 起步、出膛前按炮口截面裁切、850px/s 再连续加速，空中点火后弯向准星）/ 命中特效 / 连击 / 齐射 / 幸运值 0~100 / 奖励栏 / 升级横幅（不打断）/ 伤害榜 / 套装切换。UI 用 X3 原件（demo 的 `assets\x3ui` 对照表说明了每块用的哪个原件）。**界面 prefab 本轮先写 Editor 生成脚本**（类似异族大富翁的 WindowBuilder，从 json 一键生成 prefab），因为不碰共享 Unity，prefab 留到 Stage 2 在 Editor 里生成。
4. **资源**：4 档视频（`demo_v5\assets\routes\scene14\{cover,rise,fire,duck}{,_t6,_t7,_t8}.mp4`，后缀对应 ★2 / ★3 / ★4 / ★1）、船图、子弹 sprite、铭牌、图标，按 x3-dk-register 落目录、写 Display/Path、tableResInfo 白名单。⚠ 视频是网页用的规格，先 ffprobe 核对是否为技术方案要求的 1620×1920 SBS；不是的话在报告里写明差异，不要自己重新生成视频。
5. **离线验证**：服务端 dotnet build 0 error；客户端用异族大富翁 worktree 用过的离线编译/静态检查方式验证 0 error；导表 exit 0；DK 检查（x3-repo-displaykey）通过。
6. 提交并推 `feature/xmas-cannon-nikke-df-20261212`，开 **Draft** MR 到 dev_festival，标题带 `Draft:`，描述写清「Stage 1，未实机，配置默认关闭，数值占位」。

## 3. 做不完怎么办
优先级：服务端协议 + ServerActivity 骨架 > 配置表结构 > 客户端状态机与开火 > 其他表现。时间或磁盘不够就按这个顺序收手，已完成的照样提交推送，没做的列进报告。遇到需要用户拍板的（数值、ID 段冲突、规格自相矛盾）**不要停下等**，选最保守的做法继续，写进报告「需拍板」。

## 4. 报告（最后一条消息就是报告，会被写进文件）
中文，包含：worktree 路径、分支、提交列表、MR 链接；每个模块做到哪一步（已完成 / 部分 / 未做）；离线验证命令和结果原文摘录；新分配的所有 ID；「待数值定稿」清单；「需拍板」清单；Stage 2 需要的东西（要叠加进共享 Unity 的文件清单、Editor 一键生成入口、本地服要用的配置）。不要写自评分。
