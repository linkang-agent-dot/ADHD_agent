# 海盗船长·赛米拉 101703 俱乐部基础动作 · 唯一入口（已提 MR，待合）

- 2026-11-27，leader linkang-e7 派单，用户原话「加一套互动，要加的，速速速」。
- 背景：101703 的俱乐部视频曾被预留 ID 撞号（白婚纱），!6299 已改名让位，合进 df `611dc8b2b7b`。改名后 101703 回退播原皮视频；本单补海盗船长自己的视频。

## 当前状态
- **范围**：9 个基础动作 + 1 张点击遮罩，按同英雄 101704/101705 的规格做。
  - 动作：idle / greet / reject / touch_{head,hand,body}_{low,high}。
  - interact_drink / intimate / whisper 是 QTE 层（传说级，需要脚本 + 配置）。**用户 11-27 拍板：不做，也不另立项。**
- 进度（11-27）：第 1 批 idle + greet 源片已取回 `batch/101703/{idle,greet}/v1/*_raw.mp4`（834×1112，24fps，5s），缩略帧初看 idle 可用，greet 动作偏小；待 leader 抽检。剩余 7 个动作未提交，遮罩未做。
- 撞号修复：df !6299 已合（611dc8b2b7b）；master !6329 已开（cherry-pick，待合）；dev 未提；DLC 未发。
- 进度（11-27 17:46）：8 支源片（greet v2 + reject + 6 touch）已取回并判通过（看 `batch_qa/sheetA/B.png`），全部提交去背；idle 去背已完成。greet v1 退回原因=点头幅度太小，v2 改为举杯欠身+左手挥手两次。遮罩草稿 `mask_draft/101703_*`（区块坐标在 `prepare_masks.py`），等归一化后的仿射再定稿。
- 进度（11-27 ~18:00）：8 支去背完成；9 支 SBS 导出完成；归一化 7/9 进 `payload/` + `production_manifest.json`（body_low/high 两支未做，后台被系统因内存杀掉，待用户放行后重跑 `python normalize_batch.py`，已做的会跳过）。下一步：`finalize_click_masks.py`（草稿×idle 仿射）→ 写 .meta → 自写简化校验（模板 `verify_final_payload.py` 是两皮 18 支专用，不适用）→ MR 到 df，MR 里说明 dev(!6331)/master(!6329) 是否同步。
- 轮询：多任务用 `poll_all.py <task>=<server_id> ...`（单进程顺序轮询，省内存）。
- 轮询坑：后台轮询被系统因内存停掉后不要自动重启；任务早已生成完的话，`poll_fill.py <task> <server_id> 1` 单次即可取回。
- **FINAL**：`payload/`（9 支 sbs + 遮罩 + .meta）= MR !6339（df，提交 07112016401，WT `C:/x3p-wt-samira-101703-clubvideo-df`）。总览 `101703_9支首中尾总览.jpg`，遮罩叠图 `mask_final_qa/101703_mask_on_real_idle.png`。废弃：`batch/101703/greet/v1`（幅度太小）。
- df !6339 已合（63573a7fbf9）；master !6329 已合（11-27 18:31）；dev !6331 待合（可合、无冲突，我们账号 can_merge=false）。DLC 待用户。

## 决策与复用
- **骨**：完全照抄 `..\俱乐部互动_两款补齐_20261119\`（101705 的链路），不另起流程。
  1. 立绘做锚点（`pipeline.py anchor`，不重绘）
  2. seadance25 首尾帧都锁锚点（`pipeline.py raw`）
  3. 源片审核（`pipeline.py approve`）
  4. GRFal 去背（`pipeline.py proc matte`）
  5. 导出 SBS（`pipeline.py proc sbs`）
  6. 归一化（`normalize_batch.py`）：人物高 951 px、脚底 Y=1004、30fps、1620×1080
  7. 遮罩：`KB\方法论\tools\x3_heroclub_mask_regen\gen.py`，用 idle 首帧的 alpha 轮廓当外轮廓
- **皮**：只换造型描述和道具约束，见 `pipeline.py` 的 `DESC` / `ACTIONS`。
  - 造型：海军蓝外套、三角帽羽毛、右手香槟杯、左手掌心伸出。
  - 素材：立绘 `Role_F_17_Skin03`、英雄卡 `Role_C_17_Skin03`、入场视频 `samira_skin03_sbs.mp4`，均取自 df `0c80b8ee499`。
- idle 直接用 101705 v3 的配方：脸部完全静止，只动发梢、帽羽、裙摆。101705 v1/v2 因长闭眼被退回。
- 轮询：media-worker 只提交、不等结果，由主 agent 后台跑 `poll_fill.py <task> <server_id>`，下载完回填 task json。

## 门禁
- 改仓前在 worktree 上确认分支，MR 提到 dev_festival，禁止 `--no-verify`。
- 不合 dev/master，不发 DLC。

## 踩坑
- 稀疏 worktree 提交视频：pre-commit 需要 `scripts/check_video_assets.py`，sparse 要加 `/scripts/`。
- 模板 `verify_final_payload.py` 是两皮 18 支专用；单皮改用规格+GUID 冲突简检（见本案 MR 描述）。
- `.meta` 模板取同英雄 101704（`source/`），参考遮罩/idle 是 LFS，要 `git show | git lfs smudge`。
