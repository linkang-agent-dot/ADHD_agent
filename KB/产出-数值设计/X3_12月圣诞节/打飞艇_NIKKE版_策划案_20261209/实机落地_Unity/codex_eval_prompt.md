你是独立评审（只读，不改任何文件、不提交、不推送、不碰共享 Unity 和 C:\x3-project 工作区）。
评审对象：X3「圣诞打飞艇 NIKKE 版」的 Unity 实机落地（Stage 1），对照它的规格——网页 demo。

## 材料
- 网页 demo（规格，v30z6）：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\demo_v5\index.html`、`demo_v5\assets\routes\routes.js`、`demo_v5\review.html`。可以用本地静态服务器 + Playwright（channel='msedge'）打开截图体验；线上同款 https://demo.tap4fun.com/x3_xmas_cannon_nikke_v30_94ab91c7/ 需要登录，读本地文件即可。
- 用户拍板的决策清单：同目录 `实机落地_Unity\_decisions_raw.txt`；技术方案 `技术方案定稿_整屏视频.md`；策划案 `策划案_v0.1.md`。
- Unity 落地：worktree `E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`，Draft MR !7210，对比基线 `origin/dev_festival`，用 `git diff origin/dev_festival...HEAD` 看改动）。
- 执行方自己的报告：`实机落地_Unity\Stage1_报告.md`（只当线索，结论要自己从代码核实）。
- Stage 2 中途停下的半成品（视频转码到 1296×1536、P2 幸运池代码摘录）：`E:\CodexTemp\xmas_cannon_stage2\`。

## 要回答的
1. **当前效果**：Unity 版现在能做到什么程度。逐项对照 demo 的玩法与表现（整屏视频状态机、起身播完才开火、弹道冷发射+空中点火、炮口滑出、弱点 5 下换位、连击、齐射、幸运值、奖励栏、升级横幅、伤害榜日/总榜、★1~★4 换装、右侧操作列布局、人物遮挡），每项给「已实现且与 demo 一致 / 实现但有偏差 / 未实现」，附代码位置（文件:行）。没有实机，凡是只能靠运行确认的写「需实机核」。
2. **相对网页 demo 的优化点**：Unity 版哪里可以比网页做得更好（性能、打击感、特效复用 X3 现有资源、视频解码与首帧、移动端适配、服务端权威与防作弊等），以及 demo 本身哪些设计到实机上会有问题、建议怎么改。
3. **风险与 bug**：代码里看得出的错误、和规格冲突的地方、上线隐患（配置默认关闭是否真的关、ID 冲突、协议兼容、包体）。按严重程度排序。
4. 给出下一步的优先级建议（最多 8 条）。

## 输出
最后一条消息就是评审报告，中文，结论先行，每条结论附证据（代码位置或截图路径）。截图等文件存 `E:\CodexTemp\xmas_cannon_eval\`。不要打分。
