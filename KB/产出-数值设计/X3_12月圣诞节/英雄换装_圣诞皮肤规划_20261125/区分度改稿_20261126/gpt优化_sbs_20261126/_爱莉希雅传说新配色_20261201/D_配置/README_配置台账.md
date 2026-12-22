# D_配置 · 爱莉希雅传说皮新配色「冰蓝银霜」104010 配置与入库台账（2026-12-02）

> **状态：配置 + 全套资源已提 MR `!6497`，待审，未合并。** 配色两行暂存不进表（见「临时隐藏」，开卖前必须恢复）。
> - MR：<https://git.tap4fun.com/x3/x3-project/-/merge_requests/6497>，`feature/xmas-elysia-legend-chroma-df-20261202-c` → `dev_festival`，非 Draft，12-02 回读 `mergeable`、无冲突。
> - commit：`29496d9a734`（基于 df `0c43ae8abd9`，单提交，47 个文件 +1051 / -5）。
> - 被替代并已关闭：`!6495`（分支 `…-20261202`，基于 d908b514cac）、`!6496`（分支 `…-20261202-b`，基于 cf32da1ad21）。两次都是建好后 df 自动合入 dev 造成冲突，按「新分支新 MR、不强推」重建。

## 位置
- worktree：`E:/X3Worktrees/xmas-samira-legend-chroma-df-20261201`（稀疏，复用；当前在 `feature/xmas-elysia-legend-chroma-df-20261202-c`，工作区干净）。
- 导表输出、日志、MR 描述：`C:/X3Export/xmas-elysia-legend-chroma-20261202/`（`export.log` = 最终基线；`export_base_d908.log` / `export_base_cf32.log` = 前两版基线）。
- 12-01 的定号查重脚本和日志：`E:/X3Export/xmas-samira-legend-chroma-20261201/`。
- 本目录脚本：`elysia_chroma_config.py`（落表，可在任何新基线上重跑）、`build_spec_B.py` / `build_spec_A.py`（生成入库清单 `spec_B.json` / `spec_A.json`）；入库注册用返场目录的 `..\..\_返场换装_补齐与进包_20261130\D_配置\place_and_register_dk.py`。日志 `apply.log` / `place_B.log` / `place_A.log`。

## 定号
- SkinID **104010** / 道具 **5304010** / 礼包 **2081012** / 活动 **106156** / 奖励组 **826845**（行 16191130~34）/ 获取跳转 **965274**。
- 查重：12-01 做过全套（三条主干、相关分支、开着的 MR、本地没有的远端分支、10-15 以后全部分支逐表扫描 1320 个引用 0 命中）；12-02 在 df 三个新基线上各复核一次仍空闲，另查了 22 个开着的 MR 和 dev / master 最新提交。
- 965274 只在 df 和本地的 dev / master 引用上查过，**没有扫全部分支和开着的 MR**。

## 产出口
- **$49.99 单档直购、限购 1、不要求有原皮 —— 默认，待用户纠正**（已告知用户，用户未明确回复）。

## 已落（都在 !6497 里）
| 表 | 行 | 说明 |
|---|---|---|
| HeroSkin | +104010 | 克隆 101710；Group 1040；IsHide=1；属性三列和 buff 备注空；DK_Model / 档位件照 104006（传说 title2 / bg2）；ShowReq = 玩家等级 ≥10 |
| Item | +5304010 | 克隆 5304305；ObtainID 965274；ObtainTips「通过购买礼包获取」 |
| ItemObtain | +965274 | 克隆 965273；跳到活动 106156；Sort 1010 |
| HeroSkinRankCard | +104010 | 照 104006 现值：1.119 / 16.1 / 32.5 |
| Pack | +2081012 | 克隆 2081008（UIType8 / 限购 1 / 价格档 116 = $49.99）；RoleImg `DK_video_skin_pack_elysia_icesilver`、MainBg `DK_img_skin_pack_elysia_icesilver_cover`；BottomBg 沿用 `DK_img_skin_pack_frost_xmaspine_frame`；Tag 2700%；Priority 1010 |
| ActvOnline | +106156 | 克隆 106154（ActvType87，TimeController 0，靠 iGame 后台开）；GroupId 10024；Priority 1011；绑定礼包 2081012 |
| ActvOnline | 10072147 / 10072154 / 10072155 / 10072158 / 10072159 | 充值白名单各追加 2081012 |
| Reward | +826845（16191130~34） | 5304010×1、230023×1、230025×5、钻石 1002×25000、VIP 点 2022×250（和 826843 同结构同数量） |
| Text | +9 行 | 皮肤名+道具名 / 档位 / 道具描述 / 获取提示 / 配色名 / 解锁提示 / 礼包名+活动名+跳转名 / 跳转描述 / 礼包角标；16 语种，状态 AI |

资源（`.meta` 抄现役同槽位件换新 GUID）：
- B 侧 6 件，注册 DK（Display / Path 双写：Role 3、Video 2、Other 1），`tableResInfo.txt` 追加 6 个 DK：头像、立绘、英雄卡、展示 SBS、礼包视频 `ElysiaIceSilver_Dressing.mp4`、礼包封面 `ElysiaIceSilver_Cover.png`。6 件的 md5 和 B 的 `manifest.json` 一致。
- A 侧 10 件，不注册 DK：`RoleF1040_104010_{9 个动作}_sbs.mp4` + `RoleF1040_104010_mask.png`。入库后只抽查了 idle 一支（1620×1080 / 30fps / 无音轨），其余 8 支没有逐支复核。

## ⏳ 临时隐藏（必须恢复）
- 机制：`chroma_rows_staged.tsv`（本目录，两行）不进 df；104010 的 HeroSkin 行 IsHide=1，没有配色行时任何列表都进不去。活动 106156 不部署不开。
- 颜色已按 B 的 `配色hex.md` 定稿：原色 104006 `#F8E5D8` / `#790F19`；冰蓝银霜 `#9FC5EA` / `#D3D2DD`（界面上银和冰蓝太接近时，副色备选深宝蓝 `#0E398A`）。
- 恢复：把这两行追加进 `Hero__HeroSkinChroma.tsv`。☠ 不恢复 = 买了穿不上。原色行的解锁提示现在写的是通用键 `TXT_HeroSkinChroma_Original_UnlockHint`（「原版皮肤可通过礼包获取」）；赛米拉那套给原皮单独建了 `TXT_HeroSkinChroma_101706_UnlockHint`，104006 的产出口定了以后要照做。
- 恢复截止日：礼包 2081012 开卖前（阶段未定；104006 原皮本身还隐藏，最早随阶段 3）。负责人 = 本案。

## 和协调指令不一致的地方
1. **白名单加了 5 行，不是 2 行**：指令写「两个累充白名单」，但 df 上返场礼包 2081008 实际在 5 行里（多了圣诞挚礼 10072147、每日豪礼 10072155 / 10072159）。按「对照 2081008」的要求照 5 行做了。不要的话删掉那 3 行的追加即可。
2. **分支名多了 `-c` 后缀**，原因见顶部。
3. **MR 没标 Draft**：资源到齐后按「整套进同一个 MR、不合并」开的普通 MR。

## 验证
- 本地官方导表（最终基线 0c43ae8abd9）：`python -X utf8 C:/X3Export/xmas-elysia-legend-chroma-20261202/run_export.py`，cwd = worktree 的 `gdconfig/Tools/table_exporter`，exit 0，无 Exception / Traceback，`error` 0 行，三行成功标识齐全；导表产出的资源白名单和仓内 `tableResInfo.txt` 一致。日志 `export.log`。
- 导表不校验 DK 是否注册（12-01 用未注册的 DK 名跑过一次也通过），所以 DK 有没有死链要看下面的 DK 检查，不能看导表。
- 奖励表体检 `x3_reward_group_fix.py`（只读）：四项全过。
- DK 增量检查 `check_dk_integrity.py --ref HEAD --base origin/dev_festival --fail-incremental`：新增阻断 0、新增告警 0。
- pre-commit / pre-push 全部正常跑过，没跳过任何闸，没用 `--no-verify`。pre-push 的 i18n 校验每次都报「2 条告警、0 条硬拦」，日志是乱码没解出来，**这 2 条是什么没看**（同日别的分支推送也是 2 条）。
- **没验证**：没进游戏 / Unity 看实际显示；16 语种译文是 AI 写的，没人校对；2700% 角标沿用 2081008，没有独立复算；没触发 jolt / Jenkins；AI 审查机器人的报告没等。

## 待用户 / 协调定
- 产出口是否就是 $49.99 直购。
- 换装名「冰蓝银霜」是暂定。
- 上线阶段，以及配色行什么时候恢复。
- 白名单是 5 行还是 2 行。

## 接手须知
- df 一天自动合 dev 多次。别人改了圣诞挚礼等同一行，或者在同几张表尾追加，!6497 就会再显示冲突。处理办法：从最新 `origin/dev_festival` 开新分支 → 重跑 `elysia_chroma_config.py <worktree>`（先确认号仍空闲）→ 资源和 DK 改动用 `git checkout <上一版分支> --pathspec-from-file=…` 原样带过来（前提是 df 这段时间没改 DK 库和 `tableResInfo.txt`，改了就要重跑入库脚本）→ 导表 → 提交 → 推新分支 → 新 MR → 旧 MR 留言后关闭。禁止强推，禁止把目标分支合进功能分支。
- E 盘只剩约 2.8G；LFS 对象库在 `E:/x3-lfs-store`，本案新增约 25MB。
- 远端留有两个已作废的分支 `feature/xmas-elysia-legend-chroma-df-20261202` 和 `…-b`，没有删（删不删由主会话定）。
