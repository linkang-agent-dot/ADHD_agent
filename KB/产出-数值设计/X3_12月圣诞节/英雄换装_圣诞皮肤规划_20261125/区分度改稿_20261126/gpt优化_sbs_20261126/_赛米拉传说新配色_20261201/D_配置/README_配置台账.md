# D_配置 · 赛米拉传说皮新配色「酒红蔷薇」101710 配置与入库台账（2026-12-01，已提 MR 待审）

> **✅ 已按 12-01 夜用户拍板完成全套入库并开非 Draft MR（不合并，待 leader 看过 AI 审查后合并）**：
> - **最新 MR**：`!6486`（`https://git.tap4fun.com/x3/x3-project/-/merge_requests/6486`），`feature/xmas-samira-legend-chroma-df-20261201-v2` → `dev_festival`（非 Draft，opened，`has_conflicts=False`，`mergeable`；替代因 `!6482` 产生冲突的旧 MR `!6483`）
> - **最终 commit**：`f8525251b46ff118cc1fecaff19209193f685c49`（基于最新 `origin/dev_festival` `154b9e24db0699e7278ed39316a583afe6c9a9c6` 干净重建）
> - **核心口径**：不做私密皮，不做 `$49.99` 直购（礼包 `2081009` / 活动 `106155` / 奖励组 `826844` 作废未入仓）；`101710 / 5301710` 作为圣诞挚礼 `10072147` 的 `$800` 大奖替换占位的艾琳娜私密皮 `5304704`；`HeroSkinChroma` 两行正式进表不再暂存；不碰黑五 `100657 / 66059 / 101920`，不碰爱莉希雅 `104010`。

## 位置与脚本
- worktree：`E:/X3Worktrees/xmas-samira-legend-chroma-df-20261201`（稀疏 non-cone，基于最新 df `154b9e24db06`），分支 `feature/xmas-samira-legend-chroma-df-20261201-v2`
- 导表输出与日志：`E:/X3Export/xmas-samira-legend-chroma-df-20261201/`（`run_export.py`、`export_v2.log`、`tableResInfo.txt`）
- 本次正式落表脚本：`D_配置/apply_samira_101710_cumrecharge.py`（旧直购脚本 `samira_chroma_config.py` / `samira_chroma_i18n.py` 保留不动供爱莉希雅参考；旧暂存 `chroma_rows_staged.tsv` 已废弃，不再使用）

## 定号与查重
- SkinID **`101710`** / 道具 **`5301710`** / ItemObtain **`965272`**（三分支 df/dev/master 查空） / 后缀 `_17_Skin10` / `samira_skin10` / `RoleF1017_101710_`
- 作废旧直购号（未写入仓）：礼包 `2081009` / 活动 `106155` / 奖励组 `826844` / 行号 `16191125~29`

## 已落库美术资源与 DK（14 件资产 + 14 份 .meta，LFS 14/14 21MB 已推送）
| 类别 | 仓内路径 | 对应 DK（ns） | 规格 / 质检 |
|---|---|---|---|
| 头像 | `client/Assets/Res/UI/Spirits/Role/Character Portraits/Img_C_H_17_Skin10.png` | `DK_Img_C_H_17_Skin10` (Role) | 256×256 RGBA，alpha 100% 对齐 101706 |
| 立绘 | `client/Assets/Res/UI/Spirits/Role/FullLength/Role_F_17_Skin10.png` | `DK_Role_F_17_Skin10` (Role) | 1024×1536 RGBA，ECC 0.9991 / IoU 0.9825 |
| 英雄卡 | `client/Assets/Res/UI/Spirits/Role/HeroCard/Role_C_17_Skin10.png` | `DK_Role_C_17_Skin10` (Role) | 308×420 RGBA，alpha 100% 对齐 101706 |
| 展示 SBS | `client/Assets/Res/Video/VideoRes/HeroSkin/samira_skin10_entrance_sbs.mp4` | `DK_video_samira_skin10_entrance_sbs` (Video) | 1216×1080 h264 yuv420p 30fps 7.37s 无音轨 |
| 俱乐部遮罩 | `client/Assets/Res/UI/Spirits/Club/images/mask/RoleF1017_101710_mask.png` | 裸路径（无需 DK） | 896×1200 RGB，.meta 抄 101706（R8/Readable），`mask_final_validation.json` pass=true |
| 俱乐部 9 支 SBS | `client/Assets/Res/Video/HeroClubVideo/RoleF1017_101710_{idle,greet,reject,touch_head_low/high,touch_hand_low/high,touch_body_low/high}_sbs.mp4` | 裸路径（无需 DK） | 1620×1080 h264 yuv420p 30fps 5.03s 无音轨，SSIM 0.9494~0.9633（全 ≥0.94），脚底偏差 0~2px（全 ≤3px） |

- DK 增量注册文件（全部 `exportCode: 0`，与 101706~09 一致，不改 `DisplayKeyConfig.cs`）：
  - `Display_Role.asset` (+3)、`Path_Role.asset` (+3，2101 keys == 2101 values)
  - `Display_Video.asset` (+1)、`Path_Video.asset` (+1，408 keys == 408 values)
  - `tableResInfo.txt`（导表精确增量 +4 / -0）

## 已落地配置变更（8 张 TSV，无 `.bytes` 提交）
| 表 | 变更内容 |
|---|---|
| `Hero__HeroSkin.tsv` | +`101710`（克隆 103603；`IsHide=1`；属性三列与 buff 备注空；档位照 101706 传说 `title2/bg2`；`DK_Video=DK_video_samira_skin10_entrance_sbs`） |
| `Hero__HeroSkinChroma.tsv` | **正式进表** +2 行：`101706`（Sort=0，`#1E2758/#DCE1EF`，`TXT_HeroSkinChroma_101706_UnlockHint`）+ `101710`（Sort=1，Base=`101706`，`#5C0F27/#E6A196`，`TXT_HeroSkinChroma_101710_UnlockHint`，`TransitionVideoDK` 空） |
| `Hero__HeroSkinRankCard.tsv` | +`101710`（照 `101706` 取景参数） |
| `ItemObtain__ItemObtain.tsv` | +`965272`（克隆 `101920`，`Value=10072147`，`ObtainIcon=DK_img_Activity_ice_Christmas_icon_2`，`ObtainName=圣诞挚礼`，`ObtainDesc=通过活动获取`） |
| `Item__Item.tsv` | +`5301710`（克隆 `5303603`，`UseParameter=101710|-1`，`ObtainID=965272`，`ObtainTips=通过活动获取`，`DK_Icon=DK_Img_C_H_17_Skin10`） |
| `Reward__Reward.tsv` | `98222293`（唯一行 seq `98601354`）：`ItemID` `5304704` → `5301710`，同步改备注列（col4 / col11），其余列不动 |
| `ActvOnline__ActvOnline.tsv` | `10072147`：备注与 `ActvDesc` 去掉艾琳娜/私密改为赛米拉限定换装「酒红蔷薇」；`ActvImg` 保持 `DK_img_Activity_xmas_cumrecharge_scene`（实图验证为无人物圣诞酒红帷幔雪夜阳台）；`UIActvCumRecharge.cs` 自动从 Reward `98222293` 读取 `HeroSkin[101710].DK_Video` 播放；`RuleTips 379238` 已核无艾琳娜/私密字样 |
| `i18n/Text__Text.tsv` | 原地更新独立行 `TXT_ActvOnline_ActvDesc_10072147` 全 16 语 + 新增 9 行全 16 语（皮肤/道具名、档位、道具描述、获取提示、101706/101710 配色 UnlockHint、配色名、965272 跳转名与描述） |

## 门禁与审计结果
- 本地全量 `ExportTable.py`：PASS（`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated and written to file.`，0 异常，`[HeroSkin-Club]` 对 101710 无 WARN，`tableResInfo.txt` 精确 +4/-0）
- `displaykey_gate.py --pre-commit`：PASS（exit 0，BLOCKING 0）
- `check_dk_integrity.py --ref HEAD --base origin/dev_festival --fail-incremental`：PASS（exit 0，增量 BLOCKING 0 / 增量 WARN 0）
- `displaykey_gate.py --pre-build --ref HEAD`：PASS（exit 0，15427 条 DK objPath 悬空 0）
- 双向丢行审计（`origin/dev_festival` vs `HEAD`）：TSV 0/0，Client DK/tableResInfo 0
- 圣诞范围全表 grep `5304704` / `104704` / `私密` / `Intimate`：0 残留；黑五 `100657 / 66059 / 101920` 原封未动
- `git push -u origin feature/xmas-samira-legend-chroma-df-20261201-v2`（走完整 pre-push 钩子，禁 `--no-verify`）：PASS，LFS 14/14 (21MB) 推送成功，远端 SHA = `f8525251b46ff118cc1fecaff19209193f685c49`

## 遗留 / 备注
- 换装中文名「酒红蔷薇」为暂定名，如需改名仅改 `Text__Text.tsv` 对应行即可。
- 本 MR 为「文件层 + 本地全量导表 + 门禁全绿」完成态；如需 Unity Play 模式实机验收圣诞挚礼界面（人物缩放/站位与酒红帷幔背景贴合度），需在合入或切分支的完整客户端里拉起 `10072147` 验证。
- 圣诞封包合入前记得确认是否需要同步资产与配置到 `qa` / 跑 jolt 正式导表。
