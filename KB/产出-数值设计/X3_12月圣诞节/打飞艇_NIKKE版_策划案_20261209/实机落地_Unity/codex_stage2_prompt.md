你是 X3「圣诞打飞艇 NIKKE 版」的实机落地工程师（Codex，无人值守后台运行）。本轮是 **Stage 2**，接着你自己 Stage 1 的交付继续。
Stage 1 报告（先读完）：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\Stage1_报告.md`
分支 `feature/xmas-cannon-nikke-df-20261212`，worktree `E:\X3Worktrees\xmas-cannon-nikke-df-20261212`，Draft MR !7210。规格来源与 Stage 1 相同（现行 demo `demo_v5\index.html` 为准）。

## 用户已拍板的口径（覆盖下文 A 部分里的「去查」）
- 「视频规格就按最大可支持的分辨率来」→ 已查明仓库门槛（`.githooks/video_policy.json`：每帧 ≤8192 宏块、单边 ≤1920、≤30fps），保持 SBS 比例的最大尺寸 = **1296×1536**。上一轮中断前已转好 6 段在 `E:\CodexTemp\xmas_cannon_stage2\videos`（Cover1~4、Duck1~2），补齐其余 10 段。码率不要无差别拉满，在门槛内按画质取，16 段合计尽量不超过原片的 25MiB。
- 「多人幸运池你可以看看本来P2的代码」→ 用户拍板**照 P2 做成个人绝对概率**：每次消耗（每发）各自独立判定，个人幸运值 0~100 线性对应个人中奖概率（满 100 = 30%，同 demo 的 LUCK_MAXP），一艘船可多人中也可无人中，中奖者各拿当时奖池的一半；没中保留幸运值，中了清零。P2 摘录在 `E:\CodexTemp\xmas_cannon_stage2\p2-reference`，到账方式照 luckydropdom 搬（X3 是本服，不跨服）。
- 用户拍板：**弱点「打 5 下击破」改为每人各自计进度**，船体血量仍全服共享；客户端只显示自己的弱点进度和刷新位置。

## 独立评审发现、本轮必须修
评审报告 `实机落地_Unity\评估_6.3astra_报告.md`，先读完。
- P0-1 生成器的 VideoDecoder 是空节点 → 实例化项目已有的 `Assets/Res/Video/Prefab/VideoRoot.prefab`，保留双缓冲层级，同一路纹理喂背景层和遮挡层。
- P0-2 起身视频 2 倍速后不到 0.5 秒，结束回调会被 `UIVideoPlayer.STALE_FINISH_WINDOW` 当残留吞掉 → 定格不开火。在活动侧用请求版本或播放位置判定结束（或按时长推进），**不许改全项目的 0.5 秒保护**；每个姿态显式设置播放速率。
- P0-4 离线或活动结束时奖品挂在 pending 会丢 → 每艘船生成可追溯的个人结算记录，在线即发，离线走邮件或可靠补发，活动结束清算，用唯一结算编号防重复。
- P0-5 命中不能全信客户端 → 上报瞄准位置和射击时间，服务端按自己的目标与弱点状态判定，记录异常命中率。
- P1-1 日榜先结算发奖再清分（覆盖跨日重启、结束恰逢零点、重复执行）；双榜奖励按决策清单配占位行。
- P1-3 每发独立序号，服务端逐发确认，未被接受的发射客户端回收或校正。
- P1-4 齐射额外弱点换船不丢。
- P1-5 统一坐标：内部画板固定 540×960 逻辑尺寸整体缩放，或所有移动坐标与输入走同一套变换；至少两种屏幕比例下验证炮口与弹道对齐。
- 其余（打击感、自动炮击与特权发货、提示合并、齐射射速文案）写进报告后续项，本轮不强求。
- B 部分录屏的最短主流程：进界面待机 → 按住起身 → 完整起身后出弹 → 炮弹从炮口滑出、空中点火 → 打破弱点 → 开齐射 → 击沉并收到奖励。

## A 部分：在 worktree 里补完（不碰共享 Unity）
1. **视频入库**：找到仓库对移动端视频的实际门槛（Stage 1 报告里提到的每帧宏块上限 8192、码率门槛，以仓库里的检查脚本/规则原文为准），在**保持原画面比例和 SBS 结构（左画面 + 右列上半遮罩）**的前提下，算出门槛允许的**最大分辨率**（宽高取 16 的倍数），帧率不变，码率取门槛内的最高值。用 ffmpeg 从 `E:\CodexTemp\xmas_cannon_stage1\stage2-local\video-original-overlay` 的原片转码 16 段，ffprobe 回读确认全部过门槛，再按 x3-dk-register 正式入库、填回分支里留空的视频字段。分辨率变了以后，遮挡 shader 和代码里写死的 1620/1080/540 比例要改成按比例取（或改成新尺寸），并在报告里写明最终分辨率、码率、总字节数。
2. **多人幸运池照 P2**：读 P2 服务端 Go 代码（GitLab `p2/gs` 的 `bugfix` 分支，远程只读，不 clone 整仓；`game/play/internal/domain/actvdom/` 下的 shoothunt 与 lucky_drop 相关 domain、`gdconf/conf_actvc_shoot_hunt.go` 及 lucky_drop 配置），弄清 P2 的幸运大奖池：奖池怎么累积、什么时候开奖、一次开几个赢家、怎么选人、离线/活动结束怎么到账。把 X3 服务端改成同样的口径（X3 是本服共享，不跨服），报告里贴 P2 的关键代码位置（文件 + 函数名）和你对应的改动。P2 客户端只读参考：`E:\P2\client\client\Assets\P2\MiniGames\MonkeyShoot\`（**只读，禁止在 E:\P2 下写任何文件**）。
3. 顺手补 Stage 1 留下的服务端缺口：活动结束/离线玩家的奖品补发、重启恢复（按 X3 现有活动的做法）。
4. 重新跑 Stage 1 的全部离线验证（服务端 dotnet build、客户端 Roslyn 离线编译、ProtogenCli、ExportTable、displaykey_gate），全过后提交并推到同一分支，MR 保持 Draft。

## B 部分：共享 Unity 实机跑通 + 录屏
先读：`C:\Users\linkang\.agents\skills\x3-feature-test\SKILL.md` 及其 `references\recording-acceptance.md`、`bridge-debug-lessons.md`；`C:\Users\linkang\.agents\skills\x3-local-server\SKILL.md`；`C:\Users\linkang\.agents\skills\gui-implementation-sop\SKILL.md`。

1. **占用登记**：共享 Unity 登记文件 `C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json`。**先单独读一次并看清结果**，只有 `state` 为空闲时才在**另一条命令里**写入 owner=`XmasCannon-Stage2`（读和写不许放在同一条命令里——以前这样覆盖过别人的占用）。不是空闲就跳过整个 B 部分，只交 A 部分，并在报告里写明当时的 owner。同时确认没有别的 `codex exec` 在操作 `C:\x3-project`。
2. **基线快照**：记录 `C:\x3-project` 的分支、HEAD、`git status --porcelain -uall`，把所有在途/未跟踪文件的原件和 SHA256 备份到 `E:\CodexTemp\xmas_cannon_stage2\baseline\`；已跟踪文件靠 HEAD 还原，不要全量拷工作区。记录当前本地服进程的完整命令行和工作目录。
3. **磁盘红线**：C 盘现在只剩约 1.1G。所有备份、录屏帧、MP4、日志一律写 E:\CodexTemp\xmas_cannon_stage2\。Unity 导入前和每个大步骤前查 C 盘余量，**低于 600MB 立刻停手、还原、写报告**。
4. **只许后台**：禁止 computer-use、模拟鼠标键盘、把窗口拉到前台；只走 Unity Bridge（DebugUtils 21891 / Coplay MCP）在 Editor 里执行 C#。桥假死且 Unity 空闲时，可用 `C:\ADHD_agent\KB\方法论\tools\x3_unity_bg_launch.py` 后台重启 Editor，连续两次探活通过再继续。
5. **叠加**：按 Stage 1 的两份叠加清单（`E:\CodexTemp\xmas_cannon_stage1\stage2-client-files.txt`、`stage2-server-config-files.txt`，A 部分改过的话用新版）把文件叠进 `C:\x3-project`，逐条记清单。Editor 刷新编译 0 错误后执行 `Tools → Xmas Cannon → Build Window`（通过 Bridge 调对应静态方法）生成 prefab；生成结果（prefab、.meta、注册增量）**回写到 worktree 并提交推送**。
6. **本地服**：用 worktree 编出的服务端 + 开启副本 ProtoGen（活动 10072513 开启）起本地服，按 x3-local-server 的端口/服号规则，不要和现有本地服撞。进 Play Mode，新号或测试号用 GM 加 `9820091` 冰晶炮弹、`9820092` 齐射能源，从真实入口打开界面。
7. **要验证并录到的点**（录屏用 `C:\ADHD_agent\KB\方法论\tools\x3_game_rec.py` 读 GameView RenderTexture，左游戏右说明，一个主题一条 MP4，存 `E:\CodexTemp\xmas_cannon_stage2\rec\`）：
   ① 进界面首屏（人物视频、飞艇、血条、右侧操作列、人物下半身不被挡）；
   ② 按住开火：起身播完才出弹，炮弹从炮口滑出，松手蹲回，连续按松 10 次无重影卡帧；
   ③ 打弱点 5 下击破换位、连击计数、奖励栏飞入；
   ④ 齐射（消耗能源、倒计时）；
   ⑤ 打沉一艘船：击沉结算、幸运池开奖（按 A 部分 P2 口径）、下一艘刷新；
   ⑥ 升级横幅不打断、换一套 ★ 外观（视频切换到对应档）；
   ⑦ 伤害榜日榜/总榜有自己的数据。
   每条附步骤时间点 JSON 和服务端日志证据；全部 MP4 过 `ffprobe` 和 `ffmpeg -v error -xerror -i x -f null -`。录不到的点如实标「未核」，不许拿截图拼片。另出一张关键帧总览 PNG。
8. **还原（必须做完）**：退出 Play Mode → 停掉你起的本地服 → 用基线备份把 `C:\x3-project` 逐字节还原（在途文件 SHA256 0 差异、叠加文件 0 残留、git status/暂存区与入场前一致）→ 按原命令行恢复原本地服 → Unity 刷新编译回到 0 错误 → 签 `E:\CodexTemp\xmas_cannon_stage2\restoration-receipt.json` → **单独读一次**登记文件后把 owner 释放回 `leader`，在 history 追加本次记录。

## 禁止
合入 dev_festival / dev / master；去掉 MR Draft；动 MR !6206；beta / iGame / Jenkins / 热更；在 E:\P2 写文件；全量拷贝工作区。遇到需要用户拍板的事不要停下等，选最保守的做法继续，写进报告。

## 报告（最后一条消息就是报告）
中文：A 部分每项结果（视频最终规格、P2 幸运池口径与代码位置、补发/恢复做法、验证命令结果摘录、新提交 SHA）；B 部分是否执行、每个录屏点的 MP4 路径与结论（通过 / 未通过 / 未核）、发现的 bug 及是否已在分支修复、还原回执路径与结论、登记文件最终状态；「需拍板」清单。不要写自评分。
