---
name: reference_x3_heroclub_interact_mask
description: X3俱乐部互动遮罩(摸头/身/手判定)颜色契约、21款觉醒皮遮罩画错事故、自动重画工具与提交坑
metadata:
  type: reference
---
- 遮罩=`client/Assets/Res/UI/Spirits/Club/images/mask/RoleF{hero}_{dress}_mask.png`(原皮dress=0),按路径加载不走DK;红=头(PartHead=2)/绿=身(3)/蓝=手(1)/黑=忽略,导入期`CustomizeAssetPostprocessor.Texture.cs`多数票写R8,判定`UIHeroClub.Interact.cs SampleMaskPart`。客户端资源→DLC生效。
- ☠2026-11-25:88de15c7230(X3NEW-3173,chenxiaoran)21张觉醒皮遮罩是横竖直线切方块,头被劈半标身体→客诉AI-45448阿米娜102003摸头只得5点。已全部按idle视频首帧重画→MR !6205(master,分支fix/heroclub-mask-redo-20261125)。102004/102090等不在该提交的也有方块迹象,未处理。
- 体检:`KB/方法论/tools/x3_heroclub_mask_grid.py`(拼总览+头像素);重画:`KB/方法论/tools/x3_heroclub_mask_regen/`(SegFormer解析+ViTPose,README含算法与坑)。对比图`KB/产出-本地化与美术/X3_俱乐部互动遮罩审查_20261125/`。
- ☠sparse worktree提交要`git sparse-checkout add /scripts/`,否则pre-commit「[视频校验] 未找到 scripts/check_video_assets.py」exit1、commit静默失败(push会推出一个=master的空分支);MSYS_NO_PATHCONV=1时`git commit -F`用Windows路径。

## ☠ 俱乐部视频/遮罩按皮肤 ID 拼路径 → 预留 ID 撞号（11-27 赛米拉 101703）
- 路径 = `RoleF{英雄}_{皮肤ID}_{动作}_sbs.mp4` / `_mask.png`，`Exists(path,false)` 判「打包过」才用，否则回退 `_0_`。**任何人提前用某个皮肤 ID 入库视频，后来这个 ID 配给别的皮 → 直接播错皮，且不报错。**
- 实例：08-17 828e3429da7 把 101703 留给永恒誓约至尊入库白婚纱 12 支视频+遮罩，09-01 101703 配成海盗船长 → 大图播婚纱。修=改名 `RoleF1017_101702Z_*`（非数字后缀永不命中），MR !6299 已合 df(611dc8b2b7b)；dev/master 搬运+DLC 待用户定。扫描工具=`KB方法论	ools_heroclub_video_skin_collision_scan.py`。
- 预留件别用数字 ID 命名；x90 号段=海誓山盟婚纱（100490…104790），也别拿来预留。
- 全量撞号扫描脚本思路：HeroSkin 全历史(df gdconfig/ + 并入前 4528e1fc48e 的 tsv/)逐 ID 记名字变化 × 视频首次入库日期对比。11-27 扫出仅 101703 为真撞号。

- 11-27 用户令提 master：cherry-pick 7a5a5cd7ea9 → MR !6329（分支 fix/samira-101703-club-video-collision-master，WT C:/x3p-wt-samira-101703-master，DK 增量 0）。dev 未提、DLC 未发。
- 11-27 海盗船长 101703 专属 9 动作+遮罩 → df MR !6339（dev/master 待 cherry-pick，与 !6331/!6329 一起合）。入口 `KB/产出-本地化与美术/X3/俱乐部互动_海盗船长101703_20261127/README.md`。☠稀疏 WT 提交视频要把 `/scripts/` 加进 sparse（pre-commit 调 check_video_assets.py）。
- 11-27 追加：dev !6331 / master !6329 已各自并入新视频提交（每条分支一个 MR：改名→新视频），等有权限的人合；我们账号在 dev/master 的 can_merge=false。df !6339 已合 63573a7fbf9。

## 俱乐部视频缺文件回退链（11-30 核，df）
- df `HeroSkinChromaRules.ResolveClubSkin`：逐支查 本皮 → HeroSkinChroma.BaseSkinID → `_0_` 原皮，**不退传说档**；dev 无 Chroma 层，本皮缺直接退 `_0_`。⇒ 新至尊必须 9 支齐，否则点手/拒绝播原皮穿帮。
- 三层互动 `LayerVideoPath` **无 Chroma 回退**：换装行不填 DK_Interact*Video 指向默认至尊 = 黑屏（`UIHeroClub.InteractLayer.cs:1414-1438`）。
- ☠ 新皮编号前必核 df/dev 的 HeroSkin + 客户端 `_{hero}_SkinNN` 资源：11-30 圣诞爱莉希雅方案 104005 已被 11-23 现役占用，本地文件名进仓会覆盖现役图。
- 换装（HeroSkinChroma）落配置三件必做（11-30 圣诞双至尊，D 子代理读码得出）：①默认至尊自己也要一行「原色」Chroma 行，否则不出配色珠（照 103602）②换装皮要有 HeroClubInteract 专属行，否则三层互动按钮不显示 ③换装行显式填默认至尊的三层视频/首帧/边框/英雄背景 DK（InteractLayer.cs 1059/1186/1413 只读当前皮自己那行）。台账=`KB/产出-数值设计/X3_12月圣诞节/…/_补齐与进包_20261130/D_配置/README_配置台账.md`。
