# 异族大富翁新皮 · 女仆俱乐部 9 支基础视频 + 点击遮罩（2026-12-11）

| 皮肤 | Hero | HeroSkin(DressCfgID) | 道具锁 | 交付 |
|---|---|---|---|---|
| 维奥莱特·圣夜修女 | 1028 | 102803 | 金十字权杖 1 根 | **9/9 支 + mask** |
| 霍普金斯·兔耳魅影（双脚平站新锚点） | 1034 | 103407 | 银色细剑 1 把 | **9/9 支 + mask** |

> 17:17 更新：按协调方第 3、4 条补做了缺的 3 支（「不碰身体、纯情绪反应」版，rev=e*），两套都已 9/9。

开工 14:43:11，收尾见文末「耗时」。**未落库**：本目录只出交付物和落库清单，按派单没有碰 `C:/x3-project`（只用 `git show` 只读核对了代码和表）。

---

## 1. 交付物（payload/）

规格：1620×1080 SBS，左半彩色、右半白色 alpha；30fps；无音轨；H.264 High@L4.0，yuv420p，5.0s/150 帧。遮罩 896×1200 RGB（R=头 / G=身体 / B=手）。

| 文件 | 来源版本 | 接缝 SSIM | 脚底 Y 偏差(px) | 结论 |
|---|---|---|---|---|
| RoleF1028_102803_idle_sbs.mp4 | v1 | 0.962 | 1 | PASS |
| RoleF1028_102803_greet_sbs.mp4 | n1 中性版 | 0.955 | 2 | PASS |
| RoleF1028_102803_touch_head_high_sbs.mp4 | v1（ACTIONS_V3） | 0.956 | 1 | PASS |
| RoleF1028_102803_touch_head_low_sbs.mp4 | v1（ACTIONS_V3） | 0.960 | 1 | PASS |
| RoleF1028_102803_touch_hand_high_sbs.mp4 | v1 | 0.954 | 1 | PASS |
| RoleF1028_102803_touch_hand_low_sbs.mp4 | v1 | 0.963 | 1 | PASS |
| RoleF1028_102803_touch_body_high_sbs.mp4 | n1 中性版 | 0.960 | 1 | PASS |
| RoleF1028_102803_reject_sbs.mp4 | e2 情绪版（补做） | 0.961 | 0 | PASS |
| RoleF1028_102803_touch_body_low_sbs.mp4 | e1 情绪版（补做） | 0.960 | 1 | PASS |
| RoleF1028_102803_mask.png | — | — | — | PASS（R8 导入模拟三区都在） |
| RoleF1034_103407_idle_sbs.mp4 | f1 | 0.962 | 0 | PASS |
| RoleF1034_103407_greet_sbs.mp4 | f1（n1 中性文案） | 0.952 | 0 | PASS |
| RoleF1034_103407_reject_sbs.mp4 | f1 | 0.954 | 0 | PASS |
| RoleF1034_103407_touch_head_high_sbs.mp4 | f1（ACTIONS_V3） | 0.959 | 1 | PASS |
| RoleF1034_103407_touch_head_low_sbs.mp4 | f1（ACTIONS_V3） | 0.958 | 0 | PASS |
| RoleF1034_103407_touch_hand_high_sbs.mp4 | f1 | 0.952 | 1 | PASS |
| RoleF1034_103407_touch_hand_low_sbs.mp4 | f2（f1 重抽） | 0.956 | 2 | PASS（见注） |
| RoleF1034_103407_touch_body_high_sbs.mp4 | f1 | 0.957 | 0 | PASS |
| RoleF1034_103407_touch_body_low_sbs.mp4 | e1 情绪版（补做） | 0.947 | 0 | PASS（双脚核验：鞋底高差 3px 全程不变，X 漂移 ≤1.3px） |
| RoleF1034_103407_mask.png | — | — | — | PASS（在新 f1 idle 上重量） |

逐支的数值和 task/GRFal id 链都在 `manifest.json`，首/中/尾三帧总览图在 `overview/RoleF1028_102803_9支首中尾总览.jpg` 和 `overview/RoleF1034_103407_9支首中尾总览.jpg`。遮罩叠到真实 idle 上的样子见 `mask_final_qa/all_mask_on_real_idle.jpg`。

### 首轮未过项（已在补做轮解决，见下方「补做」）

| 皮肤 | 动作 | 尝试 | 结局 |
|---|---|---|---|
| 102803 | reject | v1 → n1 中性改写 | 两次都被 GRFal 内容审核拦。原话「生成内容未通过内容审核，请调整描述或更换素材后重试」，subject=output。服务端 id：generate_video_514bc1d2_1796971731 / generate_video_ab519f75_1796973409 |
| 102803 | touch_body_low | v1 → n1 中性改写 | 同上，两次都被拦。服务端 id：generate_video_c87ae857_1796971805 / generate_video_16df36b6_1796973437 |
| 103407 | touch_body_low | f1 → f2 → f3 | f1：约 0.8s 时右胯外侧凭空多出一只外人裸手，拒。f2（不提「被碰」的中性版）：被内容审核拦，原话同上，subject=output，服务端 id generate_video_c4cf506e_1796974375。f3（回到 f1 已过审的文案重抽）：第 16 帧同一位置又多出一只裸手，拒。三次都没过，不再抽 |

按派单约束：内容审核拦截从未使用 rescue.suggested，也没有往更性感的方向改写。只用中性动作词重写，提交一次。


### 补做（协调方第 3/4 条：「不碰身体、纯情绪反应」，每支上限 6 次）

提示词改用 `pipeline.py emo_prompt()`，rev=e1..e6，每个 rev 是一种不同的情绪动作（列表见 `EMO`）。
- **零服装词**：去掉了外貌和服装描述，只写「完全忠于首帧的角色形象、配色与画风」。
- **零被触碰部位词**：不出现腰、胸、胯、腿这类词。
- **写死的约束**：双脚不动不迈步、画面里只有她一个人、不出现任何其他人的手或手臂、不新增任何道具。道具只写「一直留在原来的右手里」。
- **参考图**：锚点照旧先拷到 ASCII 路径再上传。

| 动作 | 尝试 | 结局 |
|---|---|---|
| 102803 reject | e1：摇头 + 左手竖食指左右摆「不可以」 | 被内容审核拦。原话「生成内容未通过内容审核，请调整描述或更换素材后重试」，subject=output，服务端 id generate_video_31a72d93_1796979281 |
| 102803 reject | e2：微笑轻轻摇头两次 → 俏皮歪头一笑眨眼 → 回正 | **过**。目检单人、无外人手、权杖竖直、双脚不动。SSIM 0.961，脚底偏差 0 |
| 102803 touch_body_low | e1：微微一愣 → 左手掩嘴轻笑、脸转开 → 转回眨眼 → 手回原位 | **一次过**。SSIM 0.960，脚底偏差 1 |
| 103407 touch_body_low | e1：微微一愣 → 双臂在身前交叉、扭头嘟嘴假装生气 → 转回笑着眨眼 → 放下手臂、左手回原位 | **一次过**。细剑一把始终在右手（抱臂时剑身竖在身前）。SSIM 0.947，脚底偏差 0，`check_feet` 三项全过 |

补做共用了 4 次生成：1 次被内容审核拦，3 次通过。


---

## 2. 做法（沿用上批 README 流水线；脚本均为本目录拷贝修改版，原件 `_orig_*.py` 未动）

1. **锚点图**：`make_anchor_legend.py` 把 2D 立绘按 alpha>20 的 bbox 裁切，缩放进 960×1260，贴到 1080×1440 的 #555555 底上（顶部留 110）。只做平移缩放，不重绘。参数在 `anchor_manifest.json`。
   - 103407 用 12-11 协调方给的**双脚平站新锚点**（同路径覆盖，旧踮脚版备份在 `霍普金斯染色_兔耳魅影_20261211/derive_v53_踮脚旧版/`）。
2. **出片**：seadance25 图生视频，3:4、5s、720p，首帧和尾帧都锁锚点图，产出 834×1112、24fps、121 帧。
   - 提示词由 `pipeline.py prompt_of()` 拼成：外貌描述 + 动作 + 道具锁 + 「画面中绝对不出现任何其他人的手…」 + 服装锁（不脱不掀不变短，Do NOT add any new object…） + 双脚不动/镜头固定/首尾同姿。
   - 103407 额外加了「双脚平站，两只靴底在同一高度踩平，不踮脚…不抬脚跟…不迈步」。
   - touch_head 用 ACTIONS_V3，只写她自己的反应。greet 用 n1 中性版（直立、点头、挥手）。
3. **审源片**（每支都看）：`review_raw.py` 看 8 帧全身，`review_face.py` 看 12 帧脸部，再放大中段帧。逐项核：单根道具、无外人手、服装不变、双脚不动。
4. **抠像 + SBS**：GRFal video_remove_background（webm vp9）→ export_sbs_video（quality 18）。
5. **归一化** `normalize_batch.py`：每支只算一个固定仿射，加鞋部区域相位相关稳像，24→30fps，输出 1620×1080，`-profile:v high -level 4.0`。
   - **idle** 用 `person_box.py`（alpha 开运算去掉细长道具后取人物框：头顶 + 躯干带中位 x）对齐到同英雄上一档 idle（102802 / 103402，取自 origin/dev_festival，经 `git show | git lfs smudge`，在 `ref_idle/`）。这样换皮时人物位置不跳。
   - **其余 8 支**对齐自己这套的 idle。
6. **遮罩** `make_masks.py`：在归一化后的真实 idle 首帧（810×1080 彩色半边）上画区块，用 alpha 裁剪，NEAREST 放大到 896×1200，再模拟 Unity R8 导入（多数投票降到 512 高），确认三区都还在。103407 的区块在新 f1 idle 上重新量过（`qa/review/idle_grid_103407_f1.jpg`）。
7. **终验** `final_qa.py`：独立复查规格（h264 High L4.0 / 1620×1080 / 30fps / 150 帧 / 无音轨）、首尾接缝 SSIM≥0.94、逐帧脚底 Y 与 idle 偏差≤3px、遮罩 896×1200 RGB，然后写 `manifest.json` 和总览图。
8. **103407 双脚平站专项** `check_feet.py`：逐帧在 alpha 里分左右脚取鞋底最低点，看三项：左右鞋底高差、两只鞋底各自的上下漂移、鞋的水平漂移（不迈步）。结果在 `feet_check.json`。
   - 新 f1 idle 左/右鞋底分别是 1070/1072（高差 2px，属于鞋型差，全程不变）。
   - 旧踮脚版同一指标高差是 155px。

---

## 3. 废弃项（留档不交付）

- **103407 旧锚点整套（后脚踮起）**：12-11 协调方要求改成双脚平站，整套作废。已做的 7 支 + mask 和旧锚点都移到 `_废弃_103407_旧锚点踮脚/`（含 `production_manifest_old103407.json`）。在跑的 3 个 SBS 任务已取消。normalize 只认 `f*`（新锚点）和 `e*`（补做情绪版）版本。
- 103407 旧 v1 touch_body_low：多一只外人手，拒（v2 过了，但随整套作废）。
- 102803 v1 greet / reject / touch_body_high / touch_body_low：被内容审核拦（subject=output）。greet 和 touch_body_high 用 n1 中性版过审进了 payload，另两支见未过项。
- 103407 f1 touch_hand_low：画面合格，但中段（约 2~3.5s）全身连同双脚一起下沉约 4px，final_qa 脚底偏差 4 > 3。按「不升不降」重抽 f2。
- 103407 f1/f3 touch_body_low：多一只外人手。f2 被内容审核拦。
- f1 touch_hand_low 成片留档在 `_废弃_重抽替换/`。

**注：103407 touch_hand_low f2 的双脚核验**：两只鞋底全程踩平，鞋底 Y 漂移在 2px 以内，final_qa 通过。中段（约 1.3~3.3s）随着扭胯，左脚靴尖有一个约 6.7px 的原地外旋，`check_feet.py` 的 X 漂移阈值是 6px，所以这一项标红。人工逐帧看过：鞋底没有离地，也没有迈步，是踝部的小幅转动。重抽预算已经用完（f1 下沉、f2 外旋），按 PASS 交付并在此注明。如果拍板要求「脚掌完全不动」，就把这支列为待补。

**观感备注（已接受，不算缺陷）**：
- 102803 touch_head_high 约有 1.7s 闭眼开怀笑，touch_body_high n1 有眯眼笑。
- 103407 touch_head_high 0.8~3s 和 greet 中段是眯眼笑，touch_hand_low 是惊讶张嘴。
- 这些都是表情，不是闭眼僵住。

## 4. 踩坑（本批新增）

1. **参考图中文路径上传失败**：GRFal 报「文件上传失败/文件解析失败: 检测到客户端本地路径: C:/ADHD_agent/…」。这时任务已拿到服务端 id，但很快就 failed。
   - 现在 `pipeline.py raw()` 一律先把锚点拷到 `x3-media/state/tasks/<task_id>/` 这个 ASCII 路径再引用。`ascii_ref.py` 用来补救已建的任务。
2. **内容审核拦截不带 status**：check-task 返回 `success:false` + `error` + `subject:"output"`，旧 poll 判不出完成，会一直轮询。
   - poll_dyn.py 现在看到 `success False + error` 就调 `mark_gate.py` 标 failed。
   - 另外，Windows 控制台写回的 error 会是 GBK 乱码，gate 标志不可靠，需要用 UTF-8 重新拉一次原话回填（本批已全部回填）。
3. 同一个提示词，「像腰侧被碰到」这一类的 touch_body_low 在 103407 上反复画出外人手；改成不提触碰的中性版又会被审核拦。这个动作需要换思路，比如让她单手护胸后退半步…，但「不迈步」又限制了表现。建议人工定动作再做。

---

## 5. 客户端怎么把视频/遮罩绑到皮肤上（只读核对 origin/dev_festival @ aeee5a3a9bb）

**纯文件名约定，不需要改 DisplayKey、Display_*/Path_*.asset 或 tableResInfo。**

- 视频：`client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs`。
  - `HeroClubVideoRoot = "Assets/Res/Video/HeroClubVideo/"`（L786）。
  - `ResolveClubVideoPath`（L804）拼 `RoleF{heroCfgID}_{dressCfgID}_{suffix}_sbs.mp4`，经 `HeroSkinChromaData.ResolveClubSkin` **逐支**回退：穿戴皮肤 → chroma 的 BaseSkinID → 0（原皮）。
  - 是否存在用 `ResourceMgr.Exists(path, false)` 判，看的是「有没有打进包」，而不是「本地下没下载」。
- 遮罩：同文件 `HeroClubMaskRoot = "Assets/Res/UI/Spirits/Club/images/mask/"`（L790）。`BuildMaskPath(hero, dressCfgID)` 拼 `RoleF{hero}_{dressCfgID}_mask.png`，作为 Sprite 直接加载（L127），不走 DK。
- 导入设置：CustomizeAssetPostprocessor 对 mask 目录强制 R8、不压缩、max 512、可读。
- 打包：AssetBundleCollect `Tools.cs` L102-115 把这两个目录按整目录收录。视频按 hero+skin 打成 `x3.video.RoleF…_….ab`，按需下载。
- LFS：`.gitattributes` 已覆盖 mp4/png（L15/L20）。视频的 .meta 是最小 VideoClipImporter，可以由 Unity 自动生成。
- 抠像边缘：`NoEdgeChokeDressCfgIDs`（L820，目前是 {104406,101403,104005,104003,104501,104705}）。这两套的权杖和细剑在 alpha 里只有几像素宽，默认 choke 会把它们吃掉（同 104003 教棍的先例）。**建议程序把 102803、103407 加进这个集合**。这是代码改动，交给客户端同学。

## 6. 落库清单（未执行，交给落库同学）

前置：`gdconfig/tsv/Hero__HeroSkin.tsv` 在 dev_festival 上**还没有 102803/103407 这两行**（grep 计数 0）。皮肤行不先落，客户端拿不到 dressCfgID，视频也不会被选中。

| # | 源（本目录 payload/） | 目标（x3-project） |
|---|---|---|
| 1 | RoleF1028_102803_{idle,greet,reject,touch_head_high,touch_head_low,touch_hand_high,touch_hand_low,touch_body_high,touch_body_low}_sbs.mp4（9 支） | `client/Assets/Res/Video/HeroClubVideo/` |
| 2 | RoleF1034_103407_{idle,greet,reject,touch_head_high,touch_head_low,touch_hand_high,touch_hand_low,touch_body_high,touch_body_low}_sbs.mp4（9 支） | `client/Assets/Res/Video/HeroClubVideo/` |
| 3 | RoleF1028_102803_mask.png、RoleF1034_103407_mask.png | `client/Assets/Res/UI/Spirits/Club/images/mask/` |
| 4 | .meta | 在 Unity 里导入后自动生成，和文件一起提交（mp4/png 走 LFS） |
| 5 | 代码（建议） | `UIHeroClub.Interact.cs` 的 `NoEdgeChokeDressCfgIDs` 加 102803、103407 |
| 6 | 配置（可选） | 如需专属互动配置：`HeroClubInteract__HeroClubInteract.tsv` 按 DressCfgID 加行（参照 103402 的 ID=57）；如有染色：`Hero__HeroSkinChroma.tsv` |
| 7 | 配置（可选） | 要随包预下的话，把两张 mask 加进 `NativeUiOnDemand.txt` |
| 8 | （已补齐） | 两套均 9/9 支，原先缺的 3 支已在补做轮完成 |

落库后验收：进俱乐部切到新皮，逐个点 9 个交互，看 idle 换皮时人物不跳位、权杖和剑完整不被吃边，点头/身/手三区都能命中对应动作。

---

## 7. 目录索引

- `payload/` 交付物；`manifest.json` 终验清单；`overview/` 总览图；`feet_check.json` 双脚平站专项。
- `batch/{skin}/{action}/{rev}/` 各版本 raw/matte/sbs 原始产物；`qa/` 各阶段审片图；`batch_qa/` 归一化逐支 QA。
- `references/` 锚点图；`ref_idle/` 上一档 idle 和 mask（对位基准）。
- `batch_plan.json`、`source_review_map.json` 是任务链和审片结论；task json 在 `C:/Users/linkang/.claude/skills/x3-media/state/tasks/20261211-club-*`。
- 脚本：`pipeline.py`（建任务/审批/状态）、`poll_dyn.py`（轮询）、`normalize_batch.py`、`person_box.py`、`make_masks.py`、`final_qa.py`、`check_feet.py`、`mark_gate.py`、`ascii_ref.py`。

## 耗时

14:43:11 开工 → 16:07:17 收尾，共约 1 小时 24 分。中途协调方通知 103407 换成双脚平站锚点，103407 整套从新锚点重做（f1 起）。

补做轮：收到协调方补做指令后开工，到 17:17:01 3 支全部过终验（final_qa：18/18 视频 + 2/2 遮罩 PASS）。
