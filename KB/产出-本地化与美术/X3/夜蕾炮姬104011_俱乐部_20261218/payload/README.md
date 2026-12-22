# 夜蕾炮姬·爱莉希雅 · 女仆俱乐部 9 支基础视频 + 点击遮罩（2026-12-18）

| 皮肤 | Hero | HeroSkin(DressCfgID) | 道具锁 | 交付 |
|---|---|---|---|---|
| 夜蕾炮姬·爱莉希雅 | 1040 | 104011 | 黑金手炮 1 门，一直扛在右肩上，不开火 | **9/9 支 + mask** |

开工 11:58，终验通过 12:36，约 40 分钟。**未落库**：本目录只出交付物，没有碰 `C:/x3-project`、任何 worktree 或 Unity。锚点立绘从 `E:/X3Worktrees/xmas-elysia-skin11-1217/.../Role_F_40_Skin11.png` 只读取用。

---

## 1. 交付物（本目录）

规格：1620×1080 SBS，左半彩色（黑底）、右半白色 alpha；30fps；151 帧（5.03s，与 104010 现役片相同）；无音轨；H.264 High@L4.0，yuv420p。遮罩 896×1200 RGB（R=头 / G=身体 / B=手）。

| 文件 | 来源版本 | 接缝 SSIM | 脚底 Y 偏差(px) | 结论 |
|---|---|---|---|---|
| RoleF1040_104011_idle_sbs.mp4 | v1 | 0.948 | 0 | PASS |
| RoleF1040_104011_greet_sbs.mp4 | n1 中性版 | 0.942 | 0 | PASS |
| RoleF1040_104011_reject_sbs.mp4 | e1 情绪版（不碰身体） | 0.951 | 1 | PASS |
| RoleF1040_104011_touch_head_high_sbs.mp4 | v1（ACTIONS_V3） | 0.946 | 1 | PASS |
| RoleF1040_104011_touch_head_low_sbs.mp4 | v1（ACTIONS_V3） | 0.945 | 2 | PASS |
| RoleF1040_104011_touch_hand_high_sbs.mp4 | v1 | 0.944 | 1 | PASS |
| RoleF1040_104011_touch_hand_low_sbs.mp4 | v1 | 0.948 | 2 | PASS |
| RoleF1040_104011_touch_body_high_sbs.mp4 | n2（n1 同文案重抽） | 0.943 | 1 | PASS |
| RoleF1040_104011_touch_body_low_sbs.mp4 | e1 情绪版（不碰身体） | 0.942 | 1 | PASS |
| RoleF1040_104011_mask.png | — | — | — | PASS（R8 导入模拟后三区都在：头 2562 / 身 12353 / 手 1391 像素） |

- 逐支数值和 task/GRFal id 链：`../manifest.json`。
- 首/中/尾三帧总览：`../overview/RoleF1040_104011_9支首中尾总览.jpg`。
- 遮罩叠在真实 idle 上的样子：`../mask_final_qa/104011_mask896_on_real_idle.png`。

**接缝 SSIM 整体比 12-11 低约 0.01**：几乎不动的 idle 也只有 0.948。逐像素看首尾帧差，差异全是黑蕾丝和薄纱的细纹理（模型每帧重画细节），姿势是对得上的（`../qa/review/body_high_seam_diff.jpg`）。这是这套服装的天花板，不是首尾姿势跳。

### 服务端 id（raw / 去背 / SBS）

| 动作 | generate_video | video_remove_background | export_sbs_video |
|---|---|---|---|
| idle | generate_video_1681ac8c_1797566523 | video_remove_background_1d25e5e3_1797566830 | export_sbs_video_4a035489_1797566968 |
| greet | generate_video_33b75c06_1797566545 | video_remove_background_524aefdb_1797566944 | export_sbs_video_40fd911a_1797567061 |
| reject | generate_video_3de4fbba_1797566594 | video_remove_background_854c2e9b_1797566961 | export_sbs_video_f686b401_1797567258 |
| touch_head_high | generate_video_5cd87b5b_1797566530 | video_remove_background_c9ea76a8_1797566833 | export_sbs_video_1ec44bd5_1797566970 |
| touch_head_low | generate_video_e97e6ef2_1797566530 | video_remove_background_a1f8eefd_1797566837 | export_sbs_video_852fd63b_1797566977 |
| touch_hand_high | generate_video_4370d2b4_1797566594 | video_remove_background_b381bf27_1797566942 | export_sbs_video_9d02397a_1797567060 |
| touch_hand_low | generate_video_8481ce19_1797566587 | video_remove_background_226bae06_1797566839 | export_sbs_video_c6b8d72f_1797566982 |
| touch_body_high | generate_video_82b6f4bd_1797567463 | video_remove_background_afde2d3c_1797567914 | export_sbs_video_0d34397d_1797568060 |
| touch_body_low | generate_video_3ed6f720_1797566629 | video_remove_background_31f63a98_1797566959 | export_sbs_video_074ca6e4_1797567261 |

### 未过 / 重抽项

| 动作 | 尝试 | 结局 |
|---|---|---|
| touch_body_high | n1 → n2 | n1 画面合格（单门手炮、无外人手、双脚不动），但归一化后接缝 SSIM 0.939，低于 0.94。首尾差只有蕾丝纹理噪声，按闸门仍不放行，用同一文案重抽 n2，n2 得 0.943，PASS。n1 服务端 id：generate_video_8e5b7a72_1797566594 / video_remove_background_be7bb99b_1797566948 / export_sbs_video_b19124df_1797567250。n1 的中间产物已删 |

**内容审核：0 次拦截。** 一共 10 次生成（9 支各 1 次，外加 touch_body_high 重抽 1 次），都过了审。没有用过 rescue.suggested。

---

## 2. 做法（照 12-11 README 流水线；脚本拷到上级目录后改的，原件见同目录 `_orig_*.py`，12-11 原目录没动）

1. **锚点** `make_anchor_legend.py`：立绘按 alpha>20 取 bbox (188,77,835,1490) 裁切，缩放 0.8917 后放进 1080×1440 的 #555555 底，位置 xy=(251,110)。只平移缩放，不重绘。
2. **出片**：seadance25 图生视频，3:4、5s、720p，首帧尾帧都锁锚点，参考图先拷到 ASCII 路径。提示词由 `pipeline.py` 拼：
   - **外貌描述只写配色和款式名词**（银白长发编辫、黑色蕾丝晚礼长裙配金纹、黑色蕾丝长手套、黑色高跟鞋、右肩扛黑金手炮），不写任何身体暴露词或透明度词。
   - **道具锁**：手炮始终只有这一门，一直扛在右肩上、右手扶着，不开火、不冒火光、不冒烟、不闪光，炮口不对准观众，不变形、不脱手、不换手。外加「不增加任何物件、饰品、眼镜或道具」的中英双语锁。
   - **双脚锁**（这次所有版本都加了）：全身高度和双脚全程不升不降，不踮脚、不挪脚、不迈步，长裙摆最后一秒回到首帧形状。
   - **按 12-11 已证实的路线，首版就选对文案**：greet 和 touch_body_high 用 n1 中性版（上身直立）。reject 和 touch_body_low 用 emo「不碰身体、纯情绪反应」版：零服装词、零被触碰部位词，排第一的是 12-11 过审的那条写法。
     - reject：微笑轻摇头 → 俏皮歪头眨眼 → 回正。
     - touch_body_low：一愣 → 左手掩嘴轻笑、脸转开 → 转回眨眼 → 手回身侧。
3. **审源片**（每支都看）：
   - `review_raw.py` 看 8 帧全身，`review_face.py` 看 12 帧脸。
   - 本批新加 `zoom_mid.py`，放大 1.2/2.0/2.8/3.6s 四帧的上半身。
   - 逐项核：手炮只有一门且一直在肩上、没有开火或冒烟、没有外人手、没有新增道具或眼镜、服装不变、脸没有崩。
   - 9 支都没发现穿帮。
4. **抠像 + SBS**：GRFal video_remove_background → export_sbs_video（quality 18）。
5. **归一化** `normalize_batch.py`：
   - idle 用 `person_box`（去掉手炮后的人物本体）对齐同英雄 104010 的俱乐部 idle（`../ref_idle/RoleF1040_104010_idle_sbs.mp4`）。结果：头顶 57 对 56、脚底 1007 对 1007、躯干中心 x 387 对 387、缩放 0.999，换皮时人物不会跳位（`../qa/review/framing_vs_104010.jpg`）。
   - 其余 8 支对齐自己的 idle，24fps 转 30fps，输出 1620×1080，High@L4.0。
6. **遮罩** `make_masks.py`：在归一化后的 idle 首帧上量区块（`../qa/review/idle_grid_104011.jpg`）。
   - 头：椭圆 (345,58)-(462,192)。
   - 身：躯干四边形 y 212~520，右边收在 482，避开左上臂。
   - 手：右手扶炮处 (248,172)-(318,242)，左手垂在身侧 (500,462)-(550,572)。
   - 按 idle alpha 裁剪，NEAREST 放大到 896×1200，再模拟 R8 导入验三区都在。
7. **终验** `final_qa.py`：规格、接缝 SSIM≥0.94、逐帧脚底 Y 与 idle 偏差≤3px，9/9 PASS。
8. **目检**：首中尾总览、手炮区域合成到绿底（`../qa/review/cannon_alpha.jpg`，炮身完整，没有被抠掉）、脚部 8 帧条（`../qa/review/feet_strip.jpg`，高跟鞋全程不动）。

### 备注（已接受，不算缺陷）

- `check_feet.py` 的左右分脚判据是给 103407 双脚平站写的。这套是长裙加一前一后站姿，「右侧最低点」其实是裙摆边，不是鞋。所以「鞋底同高 / X 漂移」两项在这里不适用（X 漂移量到的是裙摆摆动）。
  - 鞋底 Y 漂移：左侧（真鞋）全程 ≤3px（touch_hand_low 是 1006~1009）。
  - 目检脚部条：鞋子全程没动。
- idle 的裙摆在 2~3s 有一次较明显的外摆，最后回到原形。
- 薄纱裙在 alpha 里是不透明的，颜色是深灰：灰底透过薄纱，被一起抠成了实体。游戏里看起来像深色雪纺，没有穿帮。
- 表情类观感：greet 中段闭眼笑，touch_body_high 和 reject 中段有眯眼笑或眨眼，touch_hand_low 是惊讶张嘴，touch_head_low 是蹙眉戒备。这些都是表情，不是闭眼僵住。
- 边缘 choke：手炮粗，不像 12-11 的权杖、细剑那样只有几像素宽，**不需要**加进 `NoEdgeChokeDressCfgIDs`。如果落库后发现蕾丝手套边缘被吃，再考虑加。

---

## 3. 落库清单（未执行，交给落库同学）

| # | 源（本目录） | 目标（x3-project） |
|---|---|---|
| 1 | RoleF1040_104011_{idle,greet,reject,touch_head_high,touch_head_low,touch_hand_high,touch_hand_low,touch_body_high,touch_body_low}_sbs.mp4（9 支） | `client/Assets/Res/Video/HeroClubVideo/` |
| 2 | RoleF1040_104011_mask.png | `client/Assets/Res/UI/Spirits/Club/images/mask/` |
| 3 | .meta | 在 Unity 里导入后自动生成，和文件一起提交（mp4/png 走 LFS） |
| 4 | 配置前置 | `Hero__HeroSkin.tsv` 要有 104011 行，客户端按 `RoleF{hero}_{dressCfgID}_{suffix}_sbs.mp4` 纯文件名约定取片（见 12-11 README 第 5 节） |

落库后验收：
- 进俱乐部切到新皮，逐个点 9 个交互。
- 看 idle 和 104010 互切时人物不跳位、手炮完整。
- 头、身、手三区都能点中对应动作。

---

## 4. 目录索引（上级目录）

- `manifest.json` 终验清单，`production_manifest.json` 归一化明细，`feet_check.json` 脚部专项。
- `batch/104011/{action}/{rev}/` 原始 raw / matte / sbs，`batch_qa/` 归一化逐支 QA 图，`qa/review/` 审片图。
- `references/` 锚点，`ref_idle/` 104010 对位基准。
- `batch_plan.json`、`source_review_map.json`：任务链和审片结论。task json 在 `C:/Users/linkang/.claude/skills/x3-media/state/tasks/20261218-club-104011-*`。
