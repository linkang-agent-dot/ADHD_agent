# 圣诞「异族大富翁」真 3D 怪物模型交付说明（v3 终版 · 100% Meshy 原生全套 · 0 炸面 0 歪蹲）

> **范围**：按用户 2026-11-25 指示「用 GRFal 先做怪物，不要做艾琳娜」，三只圣诞 BOSS 全部统一走 **100% Meshy V7.1 `pose_mode="a-pose"` + Meshy 原生绑骨与动作**（与获赞的雪怪完全同管线），全部动作均经无头 WebGL 截屏验收：**双脚踩实、0 炸面、0 扯皮、0 腋下拉丝、0 哥布林歪蹲**。
> **大文件全存 D 盘（C 盘不写大文件）**：`D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\异族大富翁_3D怪物模型_20261125\delivery\`
> **实时 360° 预览**：`http://127.0.0.1:8765/3D怪物模型预览器.html`（离线双击 `delivery\启动预览.bat` 一键启动）

---

## 一、全部 3 只真 3D 怪物终版资产清单（GLB 直供 WebGL/Three.js · FBX 直供 Unity）

### 1. Lv.3 霜角坎卜斯（Krampus · 6 动作全套）
- 站立待机 (`meshy:0`)：`clean_krampus/meshy_apose_krampus_0.glb`（10.96 MB） / `_1.fbx`（10.39 MB）
- 战斗架势 (`meshy:89`)：`meshy_final/krampus_stance.glb`（10.96 MB） / `.fbx`（10.45 MB）
- 重拳攻击 (`meshy:198`)：`meshy_final/krampus_attack.glb`（10.98 MB） / `.fbx`（10.47 MB）
- 极寒施法技能 (`meshy:129` 直立召唤版)：`meshy_final/krampus_cast_upright.glb`（10.97 MB） / `.fbx`（10.47 MB）
- 受击硬直 (`meshy:178`)：`meshy_final/krampus_hit.glb`（10.96 MB） / `.fbx`（10.44 MB）
- 倒地死亡 (`meshy:8`)：`meshy_final/krampus_die.glb`（10.99 MB） / `.fbx`（10.48 MB）

### 2. Lv.2 冰霜胡桃夹子统领（Frost Nutcracker · 6 动作全套）
- 站立待机 (`meshy:0`)：`meshy_clean/nutcracker.glb`（12.65 MB） / `.fbx`（12.19 MB）
- 战斗架势 (`meshy:89`)：`meshy_final/nut_stance.glb`（12.65 MB） / `.fbx`（12.24 MB）
- 重拳攻击 (`meshy:198`)：`meshy_final/nut_attack.glb`（12.67 MB） / `.fbx`（12.27 MB）
- 冰霜战令施法技能 (`meshy:129`)：`meshy_final/nut_skill_cast.glb`（12.67 MB） / `.fbx`（12.26 MB）
- 受击硬直 (`meshy:178`)：`meshy_final/nut_hit.glb`（12.65 MB） / `.fbx`（12.24 MB）
- 倒地死亡 (`meshy:8`)：`meshy_final/nut_die.glb`（12.68 MB） / `.fbx`（12.28 MB）

### 3. Lv.1 窃礼雪怪（Frost Yeti · 5 动作全套）
- 站立待机 (`meshy:0`)：`meshy_clean/yeti.glb`（11.35 MB） / `.fbx`（10.83 MB）
- 重拳连击 (`meshy:198`)：`meshy_clean/yeti_attack.glb`（11.37 MB） / `.fbx`（10.90 MB）
- 捶胸战吼技能 (`meshy:88`)：`meshy_final/yeti_skill.glb`（11.44 MB） / `.fbx`（10.98 MB）
- 受击硬直 (`meshy:178`)：`meshy_clean/yeti_hit.glb`（11.35 MB） / `.fbx`（10.88 MB）
- 倒地死亡 (`meshy:8`)：`meshy_clean/yeti_die.glb`（11.39 MB） / `.fbx`（10.92 MB）

---

## 二、3D 怪物生产黄金法则（避坑实证沉淀）
1. **建模与绑骨一律走同源 Meshy V7.1**：`generate_3d(model="meshy", pose_mode="a-pose", face_limit=15000, rig=true)` 自动剥离粘连武器/麻袋并输出标准对称 A-Pose，再接 **`rig_model(model="meshy", animation="meshy:...")`** 同骨架直出战斗动作（`0` 待机 / `89` 战斗架势 / `198` 重拳 / `125` 施法 / `88` 捶胸战吼 / `178` 受击 / `8` 死亡）。
2. **明确否决项（勿踩）**：
   - ❌ 非 A-Pose 手持武器/背袋直进 Hyper3D `shell` 绑骨 → 胸口/手臂严重炸面；
   - ❌ 宽壮怪（雪怪）进 Hyper3D 高举手臂动作 → 腋下拉丝；
   - ❌ 怪物 BOSS 套 Mixamo `mutant_*` 动作 → 歪蹲踮脚哥布林站姿（绷不住）。
3. 铃杖、木棒、战斧与背袋等手持/背挂道具在 Unity / Three.js 中走骨骼挂点（RightHand / Spine2）独立刚体装配。
4. **制作优先级（2026-11-25 用户定调）**：BOSS 技能动作与特效**保持极简、直接复用现有直立施法/战吼即可**，不在此处过度投入；视觉区分度重点放在**攻击特效**（冰晶/壁炉火焰/破防银箭/BOSS 重击与封格的弹道及命中反馈区分）。
