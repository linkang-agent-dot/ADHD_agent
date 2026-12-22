# 爱莉希雅传说皮 104006 新配色「冰蓝银」· 俱乐部基础动作（A_俱乐部）· 唯一入口

- 2026-12-01 开工，12-02 01:00 做完。规格 = `../规格与分工.md`（差异）+ `../../_赛米拉传说新配色_20261201/规格与分工.md`（基础）。
- 工作代号 `ELB`；12-01 D 定号 = SkinID **104010**，仓内前缀 `RoleF1040_104010_`。
- **FINAL = `payload/`**（9 支 SBS + 1 张遮罩，仓内命名，由 `out/` 复制而来，没有原地改名）+ `manifest.json`。**未入库**，入库归配置 agent。
- 总览：`overview/ELB_RoleF1040_104010_9支首中尾总览.jpg`；每支 5 帧大图 `overview/payload_5frames_part1.jpg` / `part2.jpg`。
- 遮罩叠图：`mask_final_qa/ELB_mask896_on_real_idle.png`；和原皮并排 `mask_final_qa/ELB_orig_vs_new.jpg`。

## 终验结果（`final_qa.py --payload` 独立重算，9/9 + 遮罩全过）

规格全部 1620×1080 / 30fps / 无音轨 / 151 帧 5.03s。脚底基准：idle 对原皮 104006 现役 idle 首帧（1007），其余 8 支对本套 idle 首帧（1007）。

| 动作 | 接缝 SSIM | 脚底 Y 范围 | 脚底偏差 | 采用版本 | 试了几次 |
|---|---|---|---|---|---|
| idle | 0.9564 | 1007~1007 | 0 | v1 | 1 |
| greet | 0.9570 | 1007~1007 | 0 | v2 | 2 |
| reject | 0.9587 | 1007~1007 | 0 | v1 | 1（归一化重跑一次，见下） |
| touch_head_low | 0.9598 | 1007~1007 | 0 | v1 | 1 |
| touch_head_high | 0.9533 | 1007~1007 | 0 | v2 | 2 |
| touch_hand_low | 0.9521 | 1007~1007 | 0 | v1 | 1 |
| touch_hand_high | 0.9500 | 1007~1007 | 0 | v1 | 1 |
| touch_body_low | 0.9505 | 1006~1007 | 1 | v1 | 1（锁脚底一次，见下） |
| touch_body_high | 0.9601 | 1007~1007 | 0 | v2 | 2 |

- 遮罩 `RoleF1040_104010_mask.png`：896×1200；头 13828 / 身 52944 / 手 10094 像素（原皮 13844 / 52985 / 10113），模拟 Unity 降采样后三区都在。
- 目检（源片 8 帧 + 脸部 12 帧特写 + 成片 5 帧）：9 支都没有外人的手，配色全程冰蓝 + 宝蓝 + 银、没有金，画风没漂写实，鞋全程露在裙摆下。

## 退回 / 处理记录

| 支 | 版本 | 问题 | 处理 |
|---|---|---|---|
| greet | v1 | 银冠上凭空冒出星形闪光；欠身和收手时闭眼笑 | v2 加「全程睁眼」+「首饰不许有闪光特效」→ 通过 |
| touch_head_high | v1 | 歪头时闭眼笑约 2.5 秒 | v2 加「全程睁眼」→ 通过 |
| touch_body_high | v1 | 前倾时闭眼笑约 2 秒 | v2 加「全程睁眼」→ 通过 |
| reject | v1 | 首次归一化脚底 1002~1009（偏差 5）。查源片：脚底全程 1036 没动，是鞋窗相位被带偏、误纠了 5px | `normalize_batch.py --redo ELB reject v1 --nostab`（关掉相位纠正）→ 偏差 0。误纠版留在 `batch_qa/pre_fix/` |
| touch_body_low | v1 | 源片中段双鞋真的上抬 5px（首尾 1044、中段 1039），相位纠正只纠了一部分 | `foot_lock.py ELB touch_body_low` 逐帧纵移锁脚底 → 偏差 1。锁前原片 `batch_qa/prelock/`，记录 `foot_lock_log.json`；证据图 `qa/feet_native_touch_body_low_v1.jpg` |
| 遮罩 | 第一版 | 抄来的脚本带「人物内未覆盖像素按最近分区补齐」，把半条裙子补成了「手」 | 本案关掉补齐（`make_masks.py` 的 `FILL_GAPS = False`），只继承原皮分区 + 用本套 idle 首帧 alpha 裁剪。错的那版留在 `mask_final_qa/superseded_nearest_fill/` |

- idle / touch_hand_high 里各有两次约 0.3 秒的自然眨眼，判为可接受，没有重出。
- 大摆裙的脚底误判这次没有出现：裙摆始终在鞋上方，鞋就是最低点。

## 做法

锚点（`prep_refs.py`：定稿 `../候选/候选1_冰蓝银.png` 抠绿后按原皮 idle 首帧外框对齐，不重绘）→ seadance25 首尾帧同锚（3:4 / 5s / 720p，`pipeline.py`）→ `review_raw.py` + `review_face.py` 目检 → `proc matte` → `proc sbs` → `normalize_batch.py`（`TIGHT_SHOE = {'ELB': 80}`；本案新增 `--acts` 分片、`--nostab`）→ `make_masks.py` → `final_qa.py --payload`。
脚本抄自赛米拉案 `A_俱乐部/`，动作文本用 104006 原皮那一套。task json 在 `C:/Users/linkang/.claude/skills/x3-media/state/tasks/`，任务清单 `batch_plan.json`，审核结论 `source_review_map.json`。

## 产物目录 FINAL / 可清理候选（都没删，等主会话定）

- FINAL：`payload/`（18M）、`manifest.json`、`overview/`、`mask_final_qa/ELB_*`、`references/ELB_idle_anchor.png`。
- 可清理候选（合计约 100M）：
  - `out/`（18M）：和 `payload/` 内容相同的工作代号件。
  - `batch/ELB/*/`（76M）：每支的源片、去背 webm、原生 SBS；其中被退回的 `greet/v1`、`touch_head_high/v1`、`touch_body_high/v1` 共约 12M。
  - `source_orig/`（18M）：原皮 9 支 + 遮罩，仓里有。
  - `batch_qa/pre_fix/`、`batch_qa/prelock/`、`mask_final_qa/superseded_nearest_fill/`：修正前的旧件。
  - `references/ELB_effect_cutout_raw.png`、`pm_*.json`、`norm_*.log`、`_patch_pipeline.py`、`overview/ELB_ELB_9支首中尾总览.jpg`（定号前的同内容总览）。
