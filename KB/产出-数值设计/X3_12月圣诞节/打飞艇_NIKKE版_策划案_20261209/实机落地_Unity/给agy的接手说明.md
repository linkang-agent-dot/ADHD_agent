# 给 agy 的接手说明：圣诞打飞艇 NIKKE 版 Unity 实机落地（12-14）

用户原话：「跟demo效果差的很多啊」「你明显没有agy做的好」。请你接手带 codex 把实机做到和网页 demo 一致。

## 现状（Claude 已核实的部分）
- 分支 `feature/xmas-cannon-nikke-df-20261212`（Draft MR !7210，最新 `13ace233`），worktree `E:\X3Worktrees\xmas-cannon-nikke-df-20261212`，基于 dev_festival。活动/玩法/礼包默认关闭，数值占位。
- 玩法逻辑在本地服 + 共享 Unity 里跑通过：起身后出弹、炮口滑出、弱点 5 击换位（每人各算）、齐射、击沉结算、幸运池（照 P2 个人绝对概率）、日/总榜、★1~★4 换装、硬切无叠影。
- **画面差距大**：通用控件凑的 HUD，没用 demo 的 X3 原件；船的位置/大小/SHIPFX、顶部血条与船名、左上榜单+幸运池面板、道具格奖励栏、右侧操作列、红靶环弱点、导弹打击感、齐射/连击/横幅都不对。
- 对照素材：
  - 规格 demo：`demo_v5\index.html`（v30z6），线上 https://demo.tap4fun.com/x3_xmas_cannon_nikke_v30_94ab91c7/
  - demo 截图：`E:\CodexTemp\xmas_cannon_eval\v30z6_{cover,fire,salvo}.png`
  - 实机录屏与关键帧：`D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage2_20261214\视频\`
  - X3 原件对照表：`实机落地_Unity\x3ui_原件对照\对照表.md`
  - 独立评审（6.3 astra）：`实机落地_Unity\评估_6.3astra_报告.md`
  - 各轮派单与报告：`实机落地_Unity\` 下 `codex_stage*_prompt.md`、`Stage*_报告.md`
- 共享 Unity 规则不变：登记文件 `X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json`，读写分两步，用完逐字节还原并释放。C 盘约 8G、E 约 4.6G、D 约 15G；机器内存紧（别的窗口开着 16 个 GameServer，不要动），测试只起 GameServer。

## 进行中
Claude 刚派了 Stage 3 画面还原（`codex_stage3_ui_prompt.md`，codex 后台 runner），正占用共享 Unity。你接手前请先和用户确认：让它跑完由你审，还是叫停后由你重新派。

## 用户已定、不要改的
- 弹道：冷发射 + 空中点火，炮口点 359,355，从炮管内滑出；片段之间硬切。
- 幸运池：个人幸运值 0~100 = 个人概率 0~30%，每发独立判，可多人中，中奖拿池一半。
- 弱点 5 击：每人各算进度，船血全服共享。
- 视频：1296×1536 SBS（仓库门槛内最大）。
- 不合 dev_festival/dev/master，不动 MR !6206，不碰 beta/iGame/Jenkins。
