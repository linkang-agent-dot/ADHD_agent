# C008 超级全垒打 · 第 4 轮返工记录（T0034，回应 T0033 Demo UI 验收打回）

- **任务编号**：T0034（案子 C008 超级全垒打，调 Demo 岗返工）
- **打回来源**：Demo UI 验收（T0033，`C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0033\demo_ui_check.md`）
- **当前状态**：本机源目录修订完成，按 12-21 自动化试跑指令**仅本机生成与预览，未部署线上、未提 MR、未进包**，交回 Demo UI 验收岗独立复核。
- **本机预览入口**：`C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\demo\index.html`（上一轮备份：`demo\index.html.bak_r3`）
- **本地预览命令**：`python "C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\_tools\rangesrv.py" "C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\demo" 8848`
- **注**：本轮为网页 Demo 返工，不涉及 `C:\x3-project` 主仓代码或配置改动；未调用 `bug-fix` 的 `run.py`（档位未经本人点名），沿用取证与前后对比要求。

---

## 一、逐条返工台账（对应 T0033 全部 2 条阻塞 + 5 条建议）

| 意见编号 | 根因（文件:行） | 改动文件清单 | 自证命令与退出码 | 修复前 / 参照 / 修复后图 | 是否扩到同类页面 | 未解决项 |
|---|---|---|---|---|---|---|
| T0033 阻塞 ①：方案 C 选姿钮 CSS 自绘未标（错题 4/5） | `demo/index.html:898-912` `.pose-btn` 用纯 CSS 深底细框自绘，未沿用 X3 原件且原件对照表漏标 | `demo/index.html`、`原件对照表.md` | `subset_and_audit.py` (rc=0，37/37 引用 0 闲置)；MD5 核对 (rc=0，37/37 与仓库一致)；`pw_smoke_r4.py` (rc=0) | 前：`T0033\shots\cmp2_姿势钮自绘未标.jpg`<br>参：近景 `img_cm_anniu1_blue`/`gold`<br>后：`shots_r5\03_m20x9p_modeC_pose_dpr25.png`、`14_modeC_pose_native.png`、`07_desktop_1920_assets.png` | **是**：同步把近景 `.closeup-chip` 蓝钮与选姿 `.pose-btn` 蓝钮统一改用整图背景（尊重 `.meta spriteBorder=0` 防菱形边饰压缩），并在原件对照表与页面「X3 原件清单」补全游戏视口内所有纯 CSS 辅助胶囊/容器 | 432 宽下选姿钮为 `93×40 CSS px`（约合 1080 宽 `100px`），若实机采用方案 C 建议贴合 120px 触控区 |
| T0033 阻塞 ②：叫法混用（错题 12：方案 B 应援「×3」与倍率冲突；方案 A 蓝/金区击掌写「全垒打」） | `demo/index.html:3851` 应援写 `×N`；`L1935/3133/3561` 击掌气泡与倒计时把蓝/金区写成「全垒打」；同类扫描另查出 `L2664`、`L2772`、`L3017`、`L3860` | `demo/index.html`、`demo/assets/x3ui/puhui.woff` | `subset_and_audit.py` (rc=0，重编 780 字 subset)；`pw_smoke_r4.py` (rc=0，校验蓝/金/红三档文案与应援/烟花文案) | 前：`T0033\shots\cmp1_叫法再犯_错题12.jpg`<br>参：结算三档口径（蓝区命中/金区强击/红区全垒打）<br>后：`shots_r5\08_modeA_highfive_blue_x2.png`、`10_modeA_highfive_gold_x5.png`、`11_modeA_highfive_red_x10.png`、`12_modeB_cheer_3taps.png`、`15_modeC_fireworks_copy.png` | **是**：横扫全文，将方案 C 追球烟花与结算副标题的 `×N` 一并改为「N 枚」，将 `L2664`、`L2772`、`L3128-3135` 方案 B 甜点特写按蓝/金/红区分档统一叫法 | 无 |
| T0033 建议 ①：近景剧场半身图底边硬切 | `demo/index.html:3623-3655` 用 `ctx.clip()` 硬裁后覆盖不透明深棕渐变条，在底边形成深色横切线 | `demo/index.html` | `pw_smoke_r4.py` (rc=0，输出 2.5x DPR 局部放大图) | 前：`T0033\shots\cmp_非阻塞_细节放大.jpg` ①<br>参：自然渐隐融底<br>后：`shots_r5\02_m20x9p_closeup_dpr25.png`、`shots_r5\zoom_closeup_bottom_25x.png` | **是**：近景离屏 Canvas `destination-in` 真 Alpha 羽化一并作用于光晕与半身像，并把近景态右侧「返回球场」圆钮图标切为 `img_cm_anniu_return.png` | 无 |
| T0033 建议 ②：击掌态动态表情挡住球棒和右手 | `demo/index.html:252-265` `.hero-emote-pop` 定位 `left:66.5%; top:41.5%` 正好落在挥棒右手位置 | `demo/index.html` | `pw_smoke_r4.py` (rc=0) | 前：`T0033\shots\cmp_非阻塞_细节放大.jpg` ③<br>参：天空留白区<br>后：`shots_r5\08_modeA_highfive_blue_x2.png`、`10_modeA_highfive_gold_x5.png`、`11_modeA_highfive_red_x10.png` | **是**：待机轻触与击掌态表情同步上移至头像右上方蓝天区（`left:69.5%~70.5%; top:20.5%~21.5%`） | 无 |
| T0033 建议 ③：方案 B 甜点特写与追球画中画叠成三层残影 | `demo/index.html:3020-3043` `launchShot` 启动特写（760ms+140ms 淡出）的同时 `render` 在 380ms 就弹画中画 | `demo/index.html` | `pw_smoke_r4.py` (rc=0，逐帧核对 t180/t780/t1200 状态) | 前：`T0033\shots\m20x9p_13_B_flow_05.png`<br>参：`ui-ux-review A.1`<br>后：`shots_r5\13a_modeB_cutin_only_180ms.png`、`13b_modeB_cutin_fade_780ms.png`、`13c_modeB_pip_only_1200ms.png` | **是**：方案 A/B/C 所有触发 `triggerCutin` 的金区/红区/甜点路径统一走 `pipDelay = cutinDur + 200` 且 `cutinOpen` 结束前不绘画中画 | 无 |
| T0033 建议 ④：2.5x 屏结算横幅中缝竖向细线 | `demo/index.html:1407-1421` 两个 50% 宽伪元素在 2.5x 非整数 DPR 下发生亚像素取整裂开 1px 缝隙 | `demo/index.html`、`原件对照表.md` | `pw_smoke_r4.py` (rc=0，`banner_merged_432=true` + 2.5x 局部放大图) | 前：`T0033\shots\cmp_非阻塞_细节放大.jpg` ②<br>参：`assets\ref\ref_r18_receive.jpg`<br>后：`shots_r5\04_m20x9p_settle_moon_dpr25.png`、`shots_r5\zoom_settle_banner_25x.png` | 仅单棒/演示结算共用 `.settle-banner`，已一并生效 | 无 |
| T0033 建议 ⑤：横屏 960×432 与 `?clean=1` 手机录屏版式 | `demo/index.html:143-148` `?clean=1` 写死 540×960；矮屏横屏下 `.mode-shell-bar` 缩窄折成 4 行顶出购买区 | `demo/index.html` | `pw_smoke_r4.py` (rc=0，5 档分辨率 0 横滚，`clean_432: pw=432/scrollW=432`，`landscape_960x432: barH=32/buyBottom=375/vh=432`) | 前：`T0033\shots\x_clean_432.png`、`m20x9l_01_first.png`<br>后：`shots_r5\05_m20x9p_clean_432.png`、`06_landscape_960x432.png` | 覆盖全部桌面与手机断点 | 无 |

---

## 二、独立只读盲测两轮收口摘要

- **第 1 轮盲测**（只读独立代理，未提供任何开发自评）：核对 T0033 的 2 条阻塞与 5 条建议改动，同时发现 2 处交付实拍钩子问题（`enterHighFiveDemo` 写死首购价与保底标志导致记录图 3 棒全首购；`freezeFlightAt` 跳过 `actionPromptPill.show` 导致烟花截图未拍入文案条）及 5 条细节建议。
- **第 2 轮修订与盲测复核**：修复钩子使 `16_record_with_data.png` 呈现真实的第 1 棒首购 `$4.99`/钻×100 + 第 2/3 棒常规 `$9.99`/钻×200，在真实第 10 棒保底态拍摄 `04_m20x9p_settle_moon_dpr25.png`，重拍 `15_modeC_fireworks_copy.png`（清晰显示「已燃放 2 枚星焰烟花！」且无气泡残影），并补齐 `16a_record_empty.png`、`19_award_skin_preview.png`、`20_pity_due_state.png` 与全量纯 CSS 控件标注；第 2 轮独立复核回报**剩余阻塞项：无**。

---

## 三、自决记录与请本人拍板事项（供验收复查后进定稿闸门用）

- **本轮自决**：方案 C 选姿钮沿用同页已用的 X3 原件 `img_cm_anniu1_blue` / `img_cm_anniu_gold`（保证风格统一且不新增未核文件）；击掌与甜点特写按蓝/金/红三区分档统一叫法，仅红区月球 ×10 称「全垒打」；`×N` 仅保留给倍率与道具数量，应援与烟花计数改用「N 次 / N 枚」。
- **请本人拍板（≤3 项，均含推荐）**：
  1. **三套交互方案选哪套**（页内待裁决 1）：推荐**方案 A（轻触互动+分档击掌）**为主（最贴合皮肤陪伴且无误导概率风险），可按需叠加方案 C 赛前选姿。
  2. **棒球包装与球场/球衣航海意象留换**（页内待裁决 2、4）：推荐保留棒球包装另起正式名，并由美术统一决定船锚/舵轮/帆船是否替换为海港嘉年华通用纹样。
  3. **定价算式 `$44.95 vs $49.99` 与 10 棒保底次数**（页内待裁决 3）：推荐保持按棒计价交下游数值岗闭合，Demo 内价格与概率继续保留占位标注。
