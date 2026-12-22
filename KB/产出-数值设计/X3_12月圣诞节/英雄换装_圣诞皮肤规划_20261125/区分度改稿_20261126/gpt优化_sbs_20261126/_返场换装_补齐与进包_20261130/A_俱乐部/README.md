# 圣诞返场换装 5 套 · 俱乐部基础动作（A_俱乐部）· 唯一入口

- 2026-11-30 开工。规格=`../规格与分工.md`。流程照抄 `../../_补齐与进包_20261130/A_俱乐部/README.md`。
- 编号未定前用临时代号 LS / LN / YM / FA / FB。

## 已做
- `source_orig/`：原皮现役俱乐部 9 支 + 遮罩（4 个原皮共 36 支 + 4 张），从 `D:/X3Worktrees/xmas-supreme-df-20261130` 只读 `git show origin/dev_festival:<path>`（LFS 走 `git lfs smudge`）取出，未 fetch、未改仓。df 版本 53b0cd35b12。
- `qa/pose_compare.jpg`：原皮 idle 首帧 vs 5 张 GPT 效果图姿势对照。

## 姿势核对结论（开工闸门，等主会话定）
| 代号 | 原皮 | 结论 |
|---|---|---|
| LS 凌霜 104301 | 3/4 背身回眸、单手扶腰、双脚前后交叉 | ❌ 效果图是正面站姿，姿势不一致 |
| LN 露娜 104502 | 左手举烟管、右手持宽袖、和服下摆拖地 | ✅ 基本一致（只换配色材质） |
| YM 夜玫瑰 104205 | 右肩扛长枪、左手提裙、高筒靴前后站 | ✅ 一致 |
| FA 弗莱彻 103001 换装A | 双手下垂、红白条纹长袜+红鞋、斗篷 | ❌ 效果图换成持枪、叉腰、大开立、赤脚无长袜，姿势和剪裁都变了 |
| FB 弗莱彻 103001 换装B | 同上 | ❌ 同 FA |
- LN / YM / LS 效果图带场景背景，做锚点前都要去背。

## 编号（11-30 D 定号，见 ../规格与分工.md「编号 / 定号结果」）
| 临时代号 | 仓内前缀 | 原皮 |
|---|---|---|
| LS | RoleF1043_104305_ | 104301 |
| LN | RoleF1045_104504_ | 104502 |
| YM | RoleF1042_104206_ | 104205 |
| FA | RoleF1030_103003_ | 103001 |
| FB | RoleF1030_103004_ | 103001 |
交付时按此表一次性复制成仓内命名写到 `payload/`，工作目录里保持临时代号。

## 锚点做法（11-30 主会话拍板）
5 套一律「原皮 idle 首帧做图生图，只改配色和材质」；效果图只作配色/材质参考，去背后再喂。FA/FB 不要火枪/赤脚/叉腰，保留原皮剪裁（长袜/鞋/斗篷）；LS 保留原皮 3/4 背身回眸。每套锚点出来先拼「原皮 idle｜换装锚点」对照图自验。

## 配色对齐 B 定稿（11-30 主会话下发）
- LS #124836/#D4AF5E · LN #2C4570/#D9C08A · YM #6E0A14/#E3C08A（长枪也红金）· FA #2A78B8/#F4F7FB · FB #17100F 黑 + 金条纹袜 + 红毛边斗篷。
- **FB 锚点作废重做**：gpt 图生图 r1（黑红条纹袜、金绣边斗篷）与 B 不一致 → `anchor_from_B.py FB`：B 立绘（本身就以 103001 idle 首帧做锚）按原皮 idle 外框高缩放、脚底和水平中心对齐 → `references/FB_idle_anchor.png`；旧锚点留 `FB_idle_anchor_gpt_r1_superseded.png`。FB 的 v1/v2 视频全部作废（未出 sbs，见 `qa/sbs_FB_superseded_not_dispatched.txt`），改用 b1 全量重生。对照图 `qa/anchor_cmp_FB_fromB.jpg`、`qa/B_vs_A_anchor.jpg`。
- LS/LN/YM/FA 锚点目视与 B 对照图一致，未重做。

## 管线（照搬上一轮，改点）
锚点 → seadance25 首尾帧同锚（3:4/5s/720p）→ `review_raw.py`8帧 + `review_face.py` 人审 → `pipeline.py approve` → `proc matte`（GRFal video_remove_background）→ `proc sbs`（export_sbs_video）→ `normalize_batch.py`（固定仿射 + 鞋窗相位稳定 24→30fps；idle 对原皮现役 idle 外框，其余对本套 idle；`--skins X --manifest pm_X.json` 分片并行，最后合并进 `production_manifest.json`）→ `make_masks.py` → `final_qa.py [--payload]`。
- 轮询：`poll_dyn.py` 单进程（每轮重读 batch_plan/anchor_plan，空闲 12 轮退出）。路径一律正斜杠，`fix_task_paths.py` 每次派单后扫 `\1`/`\0` 残留。

## 退回 / 重做记录（每支最多 2 次重做）
| 支 | 版本 | 原因 | 处理 |
|---|---|---|---|
| FA/FB touch_head_high | v1 | 眯眼成闭眼笑 ~2s | v2 改「全程睁眼」(ACT_V2) |
| FA/FB touch_body_low | v1 | 斗篷整件裹住身体，轮廓大变 | v2 改「双手交叉护胸、斗篷披在身后」 |
| FA touch_head_high | v2 | 画面下沿伸进外人手指 | v3 加 EXTRA「四周不许伸进手」→ 通过 |
| LN idle | v1 | 眼皮下垂闭眼 ~2s | v2 加睁眼句 → 通过 |
| FA touch_hand_high | v1 | 伸手时向前迈步，脚底下移 11px（稳定化纠不回） | v2 加 HAND_FIX 脚锁定句；v2 仍整体下沉 12px → `foot_lock.py` 逐帧纵移锁脚底 → 通过 |
| FB touch_hand_high | b1 | 同上，脚底下移 9px | b2 同上 → 通过（未锁） |
| LS touch_hand_high | v1 | 伸手时双鞋整体上抬 6px | v2 同上，仍 -5~+6px → `foot_lock.py` → 通过 |
| FB 全部 | v1/v2 | 配色不对齐 B | 锚点重做，b1 全量 |

## 遮罩
继承原皮现役遮罩分区 → 用换装 idle 首帧 alpha 裁剪 → **人物内但原遮罩没覆盖的像素按最近分区补齐**（换装轮廓略宽，如 YM 新加的毛边下摆；原皮遮罩本身也有黑发/暗部空洞）。叠图 `mask_final_qa/`。

## 坑
- 伸手类（touch_hand_high）seadance 容易「向前迈一步」，脚底整体下移/上抬，鞋窗相位稳定化只能纠 ≤5px，纠不回 → 提示词要写死「鞋底贴原位、不迈步不抬脚不踮脚」。
- LN 和服拖尾：touch_body_high 下摆甩到鞋底以下 22px，脚底指标按「最低 alpha」量会误报；鞋本身没动（证据 `qa/LN_touch_body_high_feet_vs_hem.jpg`）。

## 交付结果（11-30 终验，`final_qa.py --payload`）
- 45 支 + 5 遮罩，`payload/` 50 个文件已按仓内命名复制；明细 `manifest.json`，每套首中尾总览 `overview/`，遮罩叠图 `mask_final_qa/all5_mask_on_real_idle.jpg`。
- 三检：44/45 全过；**唯一未过 = RoleF1045_104504_touch_body_high（LN）脚底指标 22px**：和服拖尾甩到鞋底以下造成指标误报，木屐本身全程贴在基线上（`qa/LN_touch_body_high_feet_vs_hem.jpg`），未重做，交主会话定。
- `foot_lock.py`：只对 FA/LS 的 touch_hand_high 用过，原片备份 `batch_qa/prelock/`，记录 `foot_lock_log.json`。

## 产物目录 FINAL / 废弃
- FINAL：`payload/`（交付）、`out/`（同内容临时代号工作件）、`manifest.json`、`overview/`、`mask_final_qa/`、`references/*_idle_anchor.png`。
- 废弃（未删，可清理候选）：`references/FB_idle_anchor_gpt_r1_superseded.png`；`batch/FB/*/v1|v2`（FB 旧配色）；各被退回版本 raw（见上表）；`batch_qa/prelock/`（锁脚前原片）；`pm_*.json`（已合并进 production_manifest.json）。
