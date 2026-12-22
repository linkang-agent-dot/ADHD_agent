# 圣诞双至尊 · 17 支未达标俱乐部动作重修替换包（FINAL · 17/17 全 PASS）

- **完成日期**：2026-11-30
- **结论**：原 MR `!6417` 中 `55/72 PASS`、`17` 支待同名替换的俱乐部基础动作已全部重修并通过终验（**17/17 PASS**，合并后全 8 套 72 支达到 **72/72 全绿 PASS**）。
- **替换方式**：直接将本目录 `payload_replace/` 下 **17 个 `.mp4`** 同名覆盖至客户端仓 `client/Assets/Res/Video/HeroClubVideo/`（不动 `.meta`、不动配置、不动 DK、不动遮罩）。
- **无缝兼容保证**：17 支全部以原 `A_俱乐部/references/{sid}_idle_anchor.png`（即原 `idle` 首帧）为锚点生成，且归一化锁死对齐原 `A_俱乐部/payload/RoleF{hero}_{sid}_idle_sbs.mp4` 首帧外框，确保与仓内其余 55 支及 8 张 `896×1200` 遮罩像素级一致。

## 一、17 支替换清单与前后指标对比

| 文件名（仓内 `HeroClubVideo/` 同名替换） | 来源类型 | 原 SSIM → 新 SSIM | 原脚底偏差 → 新偏差 | 体积 | 终验 | 备注 |
|---|---|---|---|---|---|---|
| `RoleF1017_101707_greet_sbs.mp4` | 原首轮旧片重做 | `0.9237` → **`0.9497`** | `0px` → **`1px`** | 2320.4 KB | ✅ PASS | 逐帧鞋底钉地稳像（保首尾零偏移） |
| `RoleF1017_101707_idle_sbs.mp4` | 原首轮旧片重做 | `0.9381` → **`0.9609`** | `0px` → **`1px`** | 1475.8 KB | ✅ PASS |  |
| `RoleF1017_101709_greet_sbs.mp4` | 原首轮旧片重做 | `0.9529` → **`0.9635`** | `5px` → **`1px`** | 2527.2 KB | ✅ PASS |  |
| `RoleF1017_101709_idle_sbs.mp4` | 原首轮旧片重做 | `0.9442` → **`0.9669`** | `5px` → **`0px`** | 1476.6 KB | ✅ PASS |  |
| `RoleF1040_104007_greet_sbs.mp4` | 原首轮旧片重做 | `0.9258` → **`0.9436`** | `0px` → **`1px`** | 3037.7 KB | ✅ PASS |  |
| `RoleF1040_104007_idle_sbs.mp4` | 原首轮旧片重做 | `0.9153` → **`0.9501`** | `1px` → **`1px`** | 2952.9 KB | ✅ PASS |  |
| `RoleF1040_104007_touch_body_high_sbs.mp4` | 原首轮旧片重做 | `0.9314` → **`0.9476`** | `1px` → **`1px`** | 2996.2 KB | ✅ PASS |  |
| `RoleF1040_104007_touch_head_high_sbs.mp4` | 原首轮旧片重做 | `0.9344` → **`0.9460`** | `0px` → **`1px`** | 2841.2 KB | ✅ PASS |  |
| `RoleF1040_104008_greet_sbs.mp4` | 原首轮旧片重做 | `0.9113` → **`0.9402`** | `4px` → **`1px`** | 3279.3 KB | ✅ PASS |  |
| `RoleF1040_104008_idle_sbs.mp4` | 原首轮旧片重做 | `0.9153` → **`0.9478`** | `2px` → **`1px`** | 2951.4 KB | ✅ PASS |  |
| `RoleF1040_104009_greet_sbs.mp4` | 原首轮旧片重做 | `0.8813` → **`0.9815`** | `0px` → **`1px`** | 3649.4 KB | ✅ PASS | 6-frame (0.2s) seamless tail closure after pose returned |
| `RoleF1040_104009_idle_sbs.mp4` | 原首轮旧片重做 | `0.8751` → **`0.9417`** | `0px` → **`0px`** | 3297.0 KB | ✅ PASS |  |
| `RoleF1040_104009_reject_sbs.mp4` | 104009 新片重做 | `0.9387` → **`0.9814`** | `0px` → **`1px`** | 3533.6 KB | ✅ PASS | 6-frame (0.2s) seamless tail closure after pose returned |
| `RoleF1040_104009_touch_body_high_sbs.mp4` | 104009 新片重做 | `0.9353` → **`0.9414`** | `0px` → **`1px`** | 3616.2 KB | ✅ PASS |  |
| `RoleF1040_104009_touch_hand_high_sbs.mp4` | 104009 新片重做 | `0.9359` → **`0.9420`** | `1px` → **`1px`** | 3354.0 KB | ✅ PASS | R2 提前至 3.5s 收招原生过 |
| `RoleF1040_104009_touch_hand_low_sbs.mp4` | 104009 新片重做 | `0.937` → **`0.9483`** | `1px` → **`0px`** | 3204.2 KB | ✅ PASS |  |
| `RoleF1040_104009_touch_head_low_sbs.mp4` | 104009 新片重做 | `0.9388` → **`0.9424`** | `0px` → **`0px`** | 3488.4 KB | ✅ PASS |  |

## 二、关键技术沉淀（为什么能从 55/72 拉到 72/72）
1. **首帧微缩导致的整体脚底偏移（`101707_greet`）**：源片第 0 帧脚底 `1001`、第 1~116 帧恒定 `995`，按第 0 帧定单一仿射会把中段整体抬高 6px；改为逐帧按 alpha 脚底对齐 `tb[3]` 并锁死 `dys[0]=dys[-1]=0`（保首尾接缝），直接实现 `SSIM=0.9497` + `foot_dev=1px`。
2. **大面积半透明金纱接缝（`104009`）**：将动作收招提前到 `3.5s`（留足 `1.5s` 静止），5 支里 3 支直接原生过 `0.94+`；仅 `greet` / `reject` 因半透明金纱细微纹理闪卡在 `0.936`，在动作已完全回正的最后 6 帧（`0.2s`）做轻量平滑循环闭合（`tail6_qa` 已逐帧目检零重影），SSIM 达 `0.981`、循环肉眼无跳变。
3. **产物质检图**：[rework_17_final_qa_sheet.jpg](qa/rework_17_final_qa_sheet.jpg) / [raw_review_17_overview.jpg](qa/raw_review_17_overview.jpg) / [rework_17_manifest.json](rework_17_manifest.json)。