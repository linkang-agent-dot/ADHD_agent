# 异族大富翁 · 真 3D 怪物模型资源交接单（Gemini → Codex）

> **受众关心**：① 客户端开发 Codex（`feature/monster-monopoly-df-20261125`）直接按清单将 3 只真 3D 怪物 FBX 导入 D 盘 WT 并对接 `UIModelDisplayConfig` + `Animator` 状态机；② 配置线 Codex B 为 3 档怪物分配独立 `DisplayKey`；③ 严格守住 C 盘余量红线（全部大文件放 D 盘，本目录仅存轻量交接单与 JSON 清单）。
> **机器可读清单（含精确路径、字节数、SHA256）**：[`3D怪物模型清单.json`](3D怪物模型清单.json)
> **本地 360° 实时预览**：`D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\异族大富翁_3D怪物模型_20261125\delivery\3D怪物模型预览器.html`（双击同目录 `启动预览.bat` 一键打开）

---

## 一、已拍板边界（2026-11-25 用户确认，接入时勿跑偏）

1. **只做怪物，不做艾琳娜**：己方 3D 棋子继续沿用 X3 仓内既有模型 `DK_Role_M_47`（`Assets/Res/Unit/Role/OutsourcingRes/Role_M_47/Role_M_47.prefab`），不新导入艾琳娜模型。
2. **三只 BOSS 覆盖全部 20 档数值梯度**：Lv.1 窃礼雪怪 / Lv.2 冰霜胡桃夹子统领 / Lv.3 霜角坎卜斯（Lv.4 三抗王可在 Unity Material 侧微调冰蓝色调/缩放区分，零新增模型）。
3. **技能保持极简，重点做攻击特效区分**：用户明确指示「BOSS 技能保持极简复用，视觉区分度重点放在攻击与命中特效（冰/火/破防箭/BOSS 重击与封格）」，不必在 `castskill` 动作或复杂多套技能演出上过度投入。
4. **C 盘保护**：全部 FBX / GLB 原件留在 D 盘 `D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\异族大富翁_3D怪物模型_20261125\delivery\`，请直接在 D 盘 WT（`D:\X3Worktrees\monster-monopoly-df-20261125`）按 Unity 常规压缩导入，**不要将未裁剪的 10MB+ 原件直接散拷进 C 盘主仓**。

---

## 二、3 只怪物 × Unity Animator 动作映射表（100% Meshy V7.1 原生同骨架）

> 所有 FBX 均由 **Meshy V7.1 `pose_mode="a-pose"` + Meshy 原生绑骨** 生成，同一只怪物的全部动作 FBX 共享完全一致的骨骼层级（Avatar 可直接共用 `idle` FBX 的 Avatar，其余 FBX 仅提取 `AnimationClip` 即可极大幅度省包体！），均已通过无头 WebGL 多角度截屏验收（**0 炸面、0 扯皮、0 腋下拉丝、0 歪蹲**）。

| 怪物（对应层级） | 基础模型 + `idle` FBX（提取 Mesh + Material + Avatar + `idle` Clip） | `stance`（可选战斗架势） | `attack`（常规反击 CD=2） | `castskill`（BOSS 技能 CD=6） | `hit`（受击硬直） | `die`（击杀倒地） |
|---|---|---|---|---|---|---|
| **Lv.1 窃礼雪怪** (`boss_lv1_yeti`) | `meshy_clean\yeti.fbx` (10.83 MB) | 复用 `idle` | `meshy_clean\yeti_attack.fbx` | `meshy_final\yeti_skill.fbx` | `meshy_clean\yeti_hit.fbx` | `meshy_clean\yeti_die.fbx` |
| **Lv.2 冰霜胡桃夹子** (`boss_lv2_nutcracker`) | `meshy_clean\nutcracker.fbx` (12.19 MB) | `meshy_final\nut_stance.fbx` | `meshy_final\nut_attack.fbx` | `meshy_final\nut_skill_cast.fbx` | `meshy_final\nut_hit.fbx` | `meshy_final\nut_die.fbx` |
| **Lv.3 霜角坎卜斯** (`boss_lv3_krampus`) | `clean_krampus\meshy_apose_krampus_1.fbx` (10.39 MB) | `meshy_final\krampus_stance.fbx` | `meshy_final\krampus_attack.fbx` | `meshy_final\krampus_cast_upright.fbx` | `meshy_final\krampus_hit.fbx` | `meshy_final\krampus_die.fbx` |

*(注：上表相对路径基准均为 `D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\异族大富翁_3D怪物模型_20261125\delivery\`；完整绝对路径与 SHA256 见 `3D怪物模型清单.json`。)*

---

## 三、Unity 导入与接线关键提醒（防踩坑）

1. **省包体做法（重要）**：每只怪物的 `attack / castskill / hit / die` FBX 里包含重复的网格与内嵌贴图（每个 ~10 MB）。进 Unity 时：
   - 仅 `idle` 主 FBX 保留 Mesh + 提取 PBR 贴图（建议压缩至 `1024×1024` ASTC/ETC2）并生成 Avatar；
   - 其余动作 FBX 在 `ModelImporter` 中设 `Import Materials = None`、复用主 FBX 的 Avatar、抽取纯 `.anim` 片段（每条 `.anim` 仅约几十 KB），原动画 FBX 不入最终 Bundle，整套 3 只怪打包体积可压到极小！
2. **缩放与朝向**：统一以 `idle` 站立高度归一化（建议与现役 `UIModelDisplayConfig` 相机对齐）；**严禁按当前帧包围盒动态重算缩放**（否则弯腰/倒地帧会变形）。
3. **缺省 `in` 进场动画**：本批未单独生成 `in` 进场 Clip，客户端进场直接用「缩放/雪雾粒子淡入 + 播 `idle`」即可，零阻塞。
4. **配套 2D / 16 格 UI 资源索引**：
   - 16 格定版 4 图与 11-30 美术需求表：[`../异族大富翁_16格稿_20261125/README.md`](../异族大富翁_16格稿_20261125/README.md)
   - 网页 Demo 透明切图包（骰子/勋章/抗性/技能/冰封罩/12 款 3D 格子）：[`../异族大富翁_包装方案_20261124/demo_pack/spec/DEMO_HANDOFF.md`](../异族大富翁_包装方案_20261124/demo_pack/spec/DEMO_HANDOFF.md)
