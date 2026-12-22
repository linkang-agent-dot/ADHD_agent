# C008 超级全垒打 · 调 Demo 返工记录（T0019 回应 T0018 验收打回）

- **案子**：C008 超级全垒打（名称暂定）　**任务**：T0019（调 Demo 岗第 2 轮返工）
- **打回来源**：Demo UI 验收岗（T0018，`C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0018\demo_ui_check.md`）
- **改动产物**：`C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\demo\index.html`（上一轮备份：`demo\index.html.bak_r1`）
- **发布状态**：按 12-21 自动化试跑指令，**仅本机生成与预览，未部署至 `demo.tap4fun.com`，未提 MR、未合入、未进包**。
- **规范说明**：本任务为网页 Demo 返工，不触碰 `C:\x3-project` 仓库与共享 Unity；遵循返工规范说明「bug-fix 档位未经本人点名」，仅沿用其取证与复现要求；本记录仅陈述改动事实与自证输出，**不写自评结论**，待 Demo UI 验收岗独立复核。

---

## 一、逐条分诊与返工记录

| 意见编号 | 去向 | 根因定位（文件:行） | 改动文件清单 | 自证命令与退出码 | 修复后图（与打回/预期三图同目录） | 是否扩到同类页面 | 未解决项 |
|---|---|---|---|---|---|---|---|
| **B1** 自创「购买确认窗」（错题 4） | 已改 | `demo/index.html`（备份 `bak_r1:1828-1850, 2457`）：`#btnBuy.onclick` 调自创 `openBuyConfirm()`，R18 `UIActvSmallRandomPack.cs:295-332` 点击金色价格钮直接走支付无确认窗 | `demo/index.html`、`_tools/pw_smoke.py` | `subset_and_audit.py` exit 0；`pw_smoke.py` exit 0（`direct_buy_modal_open: false`，`mid_charge_state: {hits:0, goldBal:1280, misses:0}`） | `返工_T0019\B1_01_打回图_购买确认窗.png` / `B1_02_预期原件_R18主页直购.jpg` / `B1_03_修复后_点击直进蓄力.png` | 是（记录空态同时移除跳确认窗的「前往击球」按钮） | 无 |
| **B2** 记录/概率未照 R18 版式 + 主屏缺额外赠送 VIP 条与积分牌（错题 4/10） | 已改 | `demo/index.html`（备份 `bak_r1:1852-1910`）：记录/概率用半高深标题带、缺行内道具格与逐行概率卡片、多出累计区与底部按钮；主屏缺 R18 额外赠送条与按钮下积分牌 | `demo/index.html`、`demo/assets/x3ui/img_cm_bg_tanchukuang.png`、`icon_global_vip.png`、`puhui.woff`、`原件对照表.md` | `subset_and_audit.py` exit 0（37/37 PNG 实引，0 闲置，653 字重编 `puhui.woff`）；`pw_smoke.py` exit 0（7 档分辨率 0 横滚、0 报错） | `B2a_01~03`（R18 整高记录 + 3 格行内道具）、`B2b_01~03`（R18 整高概率 + 5 行卡片）、`B2c_01~03`（主屏额外赠送 VIP 条 + 积分牌） | 是（记录空态/有数据态、概率弹窗、主屏右上仅保留「记录」文字标签同步对齐 R18） | 额外赠送与积分数值为占位，交下游数值岗确认 |
| **B3** 页内自填「独立盲测三栏表」全写「无」（错题 13/14） | 已改 | `demo/index.html`（备份 `bak_r1:1428-1491`）：右侧抽屉「三栏对比表」标题写「独立盲测」且执行方自填「无 / 无阻塞差异」，并将确认窗/结算错配为非同功能原件 | `demo/index.html`、`_tools/subset_and_audit.py`、`_tools/pw_smoke.py` | `subset_and_audit.py` exit 0（禁词含「独立盲测 / 无阻塞差异」命中 0）；`pw_smoke.py` exit 0 | `返工_T0019\B3_01_打回图_自填盲测全无.png` / `B3_03_修复后_客观对照表待复核.png` | 是（全局扫描整页与脚本清理全部自评字样） | 最终差异结论由独立验收岗复核填报 |
| **B4** 规则弹窗写策划备注、概率窗写「保底次数暂定」（错题 11） | 已改 | `demo/index.html`（备份 `bak_r1:1906, 1920-1923`）：规则第 1 条写「纯付费小额击球玩法，不设每日免费棒与排行榜」「（暂定）」，概率窗写「（保底次数暂定）」 | `demo/index.html`、`_tools/subset_and_audit.py` | `subset_and_audit.py` exit 0（玩家区设计备注命中 0）；`pw_smoke.py` exit 0 | `返工_T0019\B4_01_打回图_规则含设计备注.png` / `B4_03_修复后_纯玩家规则.png` | 是（同步清理概率弹窗底部保底说明与购买提示中的内部备注，策划口径仅放右侧抽屉） | 价格与保底次数具体数值交下游数值岗确认 |
| **B5** 跨页叫法和分区归属不统一 + 天空缺 ×10 目标（错题 12） | 已改 | `demo/index.html`（备份 `bak_r1:1322, 1333, 1435, 1837, 1904`）：×10 同时叫红心/月球/红心月球；蓝区 ×1~×3 与金区 ×3/×5 重叠；「抽/次」与「棒」混用；皮肤混用「棒球服皮肤」与「玛琳娜 · 王牌击球手」 | `demo/index.html`、`_tools/subset_and_audit.py`、`原话台账.md` | `subset_and_audit.py` exit 0（`再抽 / 红心月球 / 红心 ×10 / 棒球服皮肤` 在游戏区与 JS 命中 0）；`pw_smoke.py` exit 0 | `返工_T0019\B5_01_打回图_术语混用且缺月球.png` / `B5_03_修复后_全站统一且天空可见月球.png`、`shots_r3\09_prob_modal.png`、`11_award_skin_preview.png`、`13_pity_due_state.png` | 是（全站主屏/蓄力条/概率/规则/结算/累计预览统一为「棒」「月球 ×10」「玛琳娜 · 王牌击球手」；蓄力落点 `stopAt` 与展示严格互斥：蓝区 ×1/×2、金区 ×3/×5、红区 ×10；天空补画月球 ×10） | 无 |
| **不阻塞项（原件对照表 2 处订正）+ S1/S3/S4/S5** | 已改 | `原件对照表.md` 虚标蓝/绿钮九宫 L42,R42（实际 `.meta spriteBorder=0`），`QualityLight.png` 为缩图未写真实路径；结算横幅为自绘丝带、标题白字；8/11 棒缩略图外框占比过大；条下小字偏暗；`rangesrv.py` 监听队列为 5 | `demo/index.html`、`原件对照表.md`、`_x3ui_sources.json`、`demo/assets/x3ui/Common_Bg_Rewardtitle.png`、`Common_Decorate_QualityLight_Legendary.png`（替换缩图 `QualityLight.png`）、`_tools/rangesrv.py` | 哈希全检脚本 exit 0（**37/37 张 X3 PNG 100% 仓库原文件字节哈希一致**）；`pw_smoke.py` exit 0（0 资源拒连） | `S1_01_打回图_结算对比.jpg` / `S1_03_修复后_结算暖金标题与原图横幅.png`、`shots_r3\01_idle_first_buy.png` | 是（对照表、`index.html` 原件清单 tab、`_x3ui_sources.json` 三处同步订正） | S2（追球命中借推币机原生档位字）留待后续美术/实机阶段评估 |
| **Q1** 球场与球衣航海意象（舵轮旗、船锚、帆船、灯塔）是否保留 | 需本人裁决 | 属世界观题材方向判断，非单方面实现缺陷 | `demo/index.html`（右侧「待你裁决 (4)」新增待拍 4）、`原话台账.md` | `shots_r3\00b_desktop_tab_decide.png` | `shots_r3\00b_desktop_tab_decide.png` | — | 列入「待你裁决 4」，请本人拍板 |

---

## 二、本轮自证汇总

1. **静态审计与字体重建**（`python -X utf8 _tools\subset_and_audit.py`，exit 0）：
   - `demo/assets/x3ui/` 共 **37 张真实 X3 原生 PNG**，全部被 `demo/index.html` 引用（`unused: []`），与 `C:\x3-project\client\Assets\Res\UI\` 仓库原文件 **37/37 字节哈希一致**。
   - 普惠体 `puhui.woff` 重新 subset（653 字符，92,856 B）。
   - 禁词、自评词、5 位以上内部 ID、`{0}`、玩家区策划备注与术语混用命中均为 **0**。
2. **Playwright (msedge) 全状态自动化冒烟**（`python -X utf8 _tools\pw_smoke.py shots_r3 8831`，exit 0）：
   - 控制台错误 `errors: []`，0 报错、0 资源加载失败（`rangesrv.py` 监听队列已升至 `256`）。
   - 7 档分辨率（`375x812`、`432x960`、`960x432`、`768x1024`、`1280x720`、`1440x920`、`1920x1080`）横向滚动全为 `false`。
   - 直接购买点击 `#btnBuy` 后 `direct_buy_modal_open: false`，蓄力中 `mid_charge_state: {"hits": 0, "goldBal": 1280, "misses": 0}`（无确认窗且不剧透）。
   - 3 段视频（`entry.mp4`、`whisper.mp4`、`cap.mp4`）全部 `readyState: 4`（720×1280，`paused: false`）正常播放。
3. **本机预览命令**（本轮按试跑规则未部署线上）：
   ```powershell
   python "C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\_tools\rangesrv.py" "C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\demo" 8831
   # 打开 http://127.0.0.1:8831/index.html
   ```
