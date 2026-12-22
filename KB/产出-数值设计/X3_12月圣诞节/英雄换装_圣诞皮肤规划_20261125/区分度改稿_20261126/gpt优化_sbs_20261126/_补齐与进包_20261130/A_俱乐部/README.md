# 圣诞双至尊 · 俱乐部基础动作补齐（A_俱乐部）· 唯一入口

- 2026-11-30，按 `..\规格与分工.md` 执行。6 套 × 9 支 = 54 支 sbs + 6 张 896×1200 遮罩，全部用新号、仓内命名。
- **FINAL = `payload/`**（54 mp4 + 6 png）+ `manifest.json`（每个文件的规格 / 接缝 SSIM / 脚底 Y / 来源）。
- 总览：`overview/RoleF{hero}_{skin}_9支首中尾总览.jpg`（每套一张，9 行×首中尾，标 SSIM/脚底偏差/PASS）。
- 遮罩叠图：`mask_final_qa/{skin}_mask896_on_real_idle.png`，六套合图 `mask_final_qa/all6_mask_on_real_idle.jpg`。
- 未进仓：进仓由配置 agent（D_配置）负责，本目录不碰 x3-project。

## 11-30 追加：两款传说皮（18 支 + 2 张遮罩，全部新做）
- 101706 霜银·赛米拉（Skin06）、104006 冬日公主·爱莉希雅（Skin06，新号；旧 104005 作废）。9 支（含 idle/greet）都没有现成片，全做。
- **锚点**（`make_anchor_legend.py`）：照抄 101703 `anchor()`，用各自 2D 派生立绘（101706=`Role_F_17_Skin06`，104006=旧号文件 `Role_F_40_Skin05`）bbox 裁切 → 缩进 960×1260 → 1080×1440 灰底，不重绘。
- **prompt**：`pipeline.py` 的 `LEGEND / DESC / FREE_S / KEEP_S / INTACT_S / idle_prompt()`；idle 用 101703 idle v3 配方（脸部完全静止）；greet 用 101703 greet v2 结构（欠身 + 挥手两次）。吸取前一批教训，两款 v1 起就带「不出现外人手」，两支 touch_head 用只写本人反应的文本（`ACTIONS_V3`），18 支源片 0 支外人手。
- **归一化**：传说皮自己的 idle 对齐同英雄至尊默认 idle（101706→101707，104006→104007 的人物高/脚底/水平中心，`normalize_batch.py` 的 `IDLE_REF`），其余 8 支再对齐它自己的 idle。
- **遮罩**：在各自真实 idle 首帧上画（101706 右手握剑柄 + 左手叉腰；104006 右手抚领口 + 左手提裙），`make_masks.py` 的 `Z`。原 6 张重跑后像素统计完全一致（确定性）。六套合图文件名沿用 `all6_mask_on_real_idle.jpg`，现在含 8 套。
- 重出：104006 touch_hand_high v1 中段脚尖下移 6px（脚底 1005~1013 vs idle 1007）→ v2（`EXTRA['104006']`：脚尖位置不升不降），v2 源片仍整体下沉约 12px。
- **☠ 大摆裙的鞋部稳定窗要收窄**：101703 原版鞋窗固定 200×105，104006 的裙摆会进窗口，相位相关被裙摆摆动带偏 → `phase_sane=False` → 不纠正。加 `TIGHT_SHOE={'104006':80}`：只框裙摆下露出的鞋（宽=鞋宽+60，向下多留 25px 防鞋下移出窗），v2 纠正 12px 后脚底 1005~1007 通过。metrics 里补回 101703 原有的 `source_shoe_phase_track`。104006 其余 8 支是收窄前归一化的（本来就过了），未重跑。

## 编号映射（旧 → 新，只在复制时改名一次）
| 套 | 新号 | 旧 16 支来源号 |
|---|---|---|
| 赛米拉 至尊默认 / 绯骑 / 猎王 | 101707 / 101708 / 101709 | 不变 |
| 爱莉希雅 至尊默认 / 极夜星冕 / 圣夜翡翠 | 104007 / 104008 / 104009 | 104006 / 104007 / 104008 |

复制走 `copy_existing.py`（写新目录 `payload/`，不在原目录改名，防 104006→104007 互相覆盖），台账 `copy_log.json`。

## 做法（照抄 101703 海盗船长案链路）
1. **锚点**（`make_anchor.py`）：旧 16 支的生成脚本/锚点在 `gpt优化_sbs_20261126` 树里找不到（11-27 第二轮只落了成片），所以直接用**同套已复制 idle 的首帧**（RGB+alpha → #555555 灰底 → 1080×1440）当首尾帧。这样新做的和已有 idle/greet 一定是同一个人、同站位、同配色；换装套配色与换装主稿一致（赛米拉主稿是骑鹿构图，站姿只能以 idle 为准，配色核对过：绯骑=深红+米白绒毛+金，猎王=黑+紫内衬+金；爱莉希雅极夜星冕=黑金+紫晶，圣夜翡翠=金纱+深翡翠）。
2. **raw**（`pipeline.py raw/rawall`）：seadance25，首帧+尾帧都锁锚点，3:4 / 5s / 720p。每支 prompt 原文在 `pipeline.py` 的 `DESC/ACTIONS/prompt_of` + x3-media task json 里留底。动作参考 101703 ACTIONS，按派单加大幅度（reject=礼貌摆手拒绝；low=戒备/躲开；high=亲近/开心），双脚不动、首尾回锚点。
3. **提交**：每个原子任务一个 media-worker（sonnet），worker 只提交回填服务端 ID；轮询用 `poll_dyn.py`（poll_all.py 的动态版，单进程顺序，每轮重读全部待轮询任务，raw/matte/sbs 一个进程包圆）。
4. **源片审核**：`review_raw.py`（锚点+8 帧）+ `review_face.py`（12 帧脸部特写查闭眼/崩脸），结论写 `source_review_map.json`，审核图在 `qa/review/`。
5. **去背 / 导 SBS**：`pipeline.py proc matte|sbs`（video_remove_background → export_sbs_video）。
6. **归一化**（`normalize_batch.py`）：照抄 101703（整支一个固定仿射 + 鞋部相位相关稳定 + 24→30fps + 1620×1080 + 无音轨），唯一改动：目标人物高/脚底 Y/水平中心 = **同套 idle 首帧外框**（不是 101703 的固定 951/1004），鞋部窗口按姿势自适应。
7. **遮罩**（`make_masks.py`）：见下。
8. **终验**（`final_qa.py`）：对 54 支独立重算 ffprobe 规格、首尾接缝 SSIM、全程脚底 Y vs idle，出总览和 `manifest.json`。

## 遮罩：旧的作废，重画
- 旧 6 张是 810×1080，且是整幅横带：头发被标成蓝（手）、爱莉希雅的晶球被标成红（头）。只复制到 `mask_old/` 留参考，不进 payload。
- 新做法照抄 101703 `prepare_masks.py` + `finalize_click_masks.py`：在同套真实 idle 首帧坐标里画区块（头=椭圆脸+冠，身=肩到胯，手=两只手；爱莉希雅托球手含晶球），按 idle alpha 裁剪；idle 是原样复制的，仿射=单位阵，NEAREST 放到 896×1200；再模拟 Unity R8 多数投票导入，三区都存活。区块坐标在 `make_masks.py` 的 `Z`。

## 废弃（未删除，留在 batch/ 下）
| 套 / 动作 | 版本 | 原因 |
|---|---|---|
| 101708 touch_head_low | v1 | 画面上方伸进一只外人的手（多余肢体）|
| 101707 touch_head_low | v1 | 同上 |
| 101709 touch_head_high | v1 | 同上（整只外人手在摸头）|
| 104007 touch_head_low | v1 | 同上（王冠上方露出外人手指）|
| 101707 touch_head_low | v2 | 终验：中段全身上移 12px（脚底 Y 981 vs idle 993）→ v3（prompt 加「全身高度和脚底不升不降」）通过 |
| 104009 touch_head_low | v1 / v2 | v1 终验 SSIM 0.934；v2 又画进外人手 → v3（动作文本完全不提「被碰」，`ACTIONS_V3`）源片干净，SSIM 0.9388 |
| 104009 reject / touch_hand_low / touch_body_high | v2 | v2（加「金纱结尾回到首帧形状」）接缝反而更低（0.934/0.933/0.930），保留 v1（0.9387/0.937/0.9353） |
| 104009 touch_hand_high | v1 | v2 0.9359 > v1 0.9308，保留 v2 |
前四支 touch_head v1 用 v2 重出一次即通过。104009 每支已用满 1~2 次重出，接缝仍在 0.931~0.939，判断是金色半透明纱的纹理逐帧闪烁导致（同套已有 idle 只有 0.875、greet 0.881），列为未过项交主会话决定。

## 未过项（终验口径，见 manifest.json summary.fails）
- **新做 5 支**：104009 reject 0.939 / touch_head_low 0.939 / touch_hand_low 0.937 / touch_hand_high 0.936 / touch_body_high 0.935（只差 SSIM，规格/脚底全过；重出次数已用满）。
- **复制的旧 11 支**（没重做，按派单只复制改号）：101707/104007/104008/104009 的 idle、greet 接缝 SSIM 0.875~0.938；104007 touch_head_high 0.934 / touch_body_high 0.931；101709 idle/greet 脚底在片内漂 5px（自身首帧为基准），104008 greet 漂 4px。旧片本身就这样，如需达标要按本流程重出。

## 踩坑
- **「被摸头」类描述会让 seadance 把触碰者的手画进画面**：v1 写「像头顶被陌生人碰到/被温柔地摸头」，4/12 支 touch_head 出了外人手。v2 起 prompt 加「触碰来自画面外的玩家，画面中绝对不出现任何其他人的手、手臂或身体，只有角色本人」（`prompt_of(rev!='v1')`），重出全过。以后 touch 类首版就带上这句。
- 旧 16 支的锚点/脚本无处可查 → 用同套 idle 首帧当锚点最稳，归一化也能直接对齐 idle。
- 并发 subagent 上限 20：38×3 个 media-worker 要分批派。
- `pipeline.py` 里在隐式字符串拼接中间插 `+ (...)` 会语法错，追加条件句要写成 f-string 片段。
- media-worker 有时会自己等到完成（task 直接 success），有时只提交；`poll_dyn.py` 两种都兼容。
- **☠ worker 回填路径被转义损坏**：2 个 export_sbs_video task 的 `saved_to` 写成 `...\v1A709_...`、`...\v1D009_...`（`\101`→`A`、`\104`→`D` 的八进制转义）。文件其实落在正确位置，只是 json 字符串坏了，导致归一化 `cap.read()` 断言失败、第一轮和分片 s1 中途退出。修法 `fix_task_paths.py`：按 `output_dir/output_filename` 重算并写成正斜杠，再全量复扫控制字符 / `\1` `\0` 残留 / 文件不存在 = 0。没有重新提交 GRFal。以后凡是路径一律用正斜杠或 raw 串，读 task json 前先跑一次这个复扫。
- 归一化单支约 2.5 分钟；后半程按皮肤分 3 片并行（`--after/--skins/--manifest`，各写各的 manifest 再合并），避免多进程抢写同一个文件。
