---
name: reference_p2_gs_repo
description: "P2 游戏服务端代码仓 p2/gs（Go）的远程查法与已知模块路径；查\"P2 服务端怎么实现XX\"先读"
metadata:
  node_type: memory
  type: reference
  originSessionId: 95536192-4e46-4514-aacb-69a31c9a5645
  modified: 2026-10-28T12:19:35.096Z
---

P2 服务端仓 = `https://git.tap4fun.com/p2/gs`（GitLab project id **1527**，默认分支 **bugfix**，Go，约 1.8 万文件）。本机无克隆，走 API 远程查。

**查法**（header `PRIVATE-TOKEN: $env:GITLAB_TAP4FUN_TOKEN`）：
- 搜码：`/api/v4/projects/1527/search?scope=blobs&search=<词>`，**搜中文注释最准**（如「运动会」），英文泛词会命中 `.claude/.cursor` skill 噪音
- 列树：`/repository/tree?recursive=true&per_page=100&ref=bugfix`，靠响应头 `X-Next-Page` 翻页（约 184 页，要把超时调长）
- 读文件：`/repository/files/<url编码路径>/raw?ref=bugfix`
- 权限史：2026-09-23 早先三路全 404，同日稍后就通了 ⇒ 404 先复测再下"没权限"的结论

**目录约定**：`cross/match/`=跨服匹配/分组；`game/play/internal/`=游戏服活动逻辑（`ctl_actv_*.go` 入口、`activity/actvc/` 逻辑、`activity/pdata/` 玩家数据）；`game/iproto/`=跨服协议；`battle/`=战斗地图。

**已知模块**：
- 深海探宝/深海挖宝 = `game/play/internal/domain/actvdom/treasuredivedom/htreasuredive/`（一期 board/rule/dive，二期 v2_*；活动 21129575，10-14 原地升级二期）→ 拆解见 `KB\产出-数值设计\X3_深海探宝搬运\README_深海探宝机制_P2.md`；☠iap 号段 201395xxxx 混着「闯关弹珠」，按 dim_iap 名称圈
- 帮派运动会 = `union_competition`/`uc` → 路径全表见 [[project_x3_alliance_mobilization]]（分组核心 `cross/match/internal/uc/mgr.go` + `group_test.go`）
- 联盟宴会/帮派宴会(活动21122209做菜/10宴会/11掉落) = `game/play/internal/domain/actvdom/unionfeastdom/`；礼包2013500340~352；数仓reason `union_feast_*`；只在2025-04 四个新服跑过一次 → 拆解+数据见 `KB\产出-数据分析\P2_联盟宴会_代码流程与数据_20261103\`。☠别和节日宴会`festivalfeastdom`(2013900001~016)混；JoinDesk参与上限传参疑似BUG
- 查码工具=`KB\方法论\tools\p2_gs_code.py`（search/file/tree/log）；Git Bash 下 curl 传中文搜索词会坏，别用 curl
- 节日宴会(21129531本体+21129532做菜BP,单人做菜养成+个人榜) = `game/play/internal/domain/actvdom/festivalfeastdom/hfestivalfeast/cook.go`；表event_cooking_dish/level；道具号写死在代码(币111130159/袋111130154/神秘食材111130152)；礼包2013900001~016+BP 2013450107；只上过2026周年庆(08-26~09-02,157服,$39k=节日24%) → `KB\产出-数据分析\P2_节日宴会_代码流程与数据_20261103\`
- **查 P2 活动 ID 和最新内容，最快的办法（11-18）**：读 `gdconf/def_activity_base.go`。全部活动都按「子活动ID: base模板ID, // 中文名」列在里面，按号排，末尾就是最新的节日（例如 21129621 起是感恩节/丰收节 2026，上线前就已经能看到）。配置组件类型和字段含义看 `gdconf/def_actvc.go`。
- 新增已知模块（11-18）：贬值转盘＝`festwheeldom/hfestwheel`（21129552）；掉落合成＝`actvdom/incubatordom`（21129576，组件 `dropmerge_*`）；农场大作战＝异族大富翁丰收节版（`monster_monopoly_harvest`）；丰收节 2026 新模块 `harvestrundom` / `superhomerundom` / `luckybagdom` / `harvestfarmdom` / `buildbuildingdom`。四项搬运 ID 总表见 `KB\产出-数值设计\X3_12月圣诞节\P2搬运配置ID_20261118\README.md`。
- 本机 P2 客户端仓 `E:\P2\client`（p2/client，bugfix 分支；11-18 前停在 07-09）。☠E 盘只剩约 13G，拉取时先 `GIT_LFS_SKIP_SMUDGE=1 git fetch`，量清楚要下多少大文件再合并。
- ☠P2 配置表在客户端仓的子模块 `E:\P2\client\client\Assets\P2\Config`（远端 p2/gdconfig，本地 pack 约 5.2G）。GSheet 凭证过期时就读这里，不用重新登录。在 Windows 上拉取会报 `cannot spawn git: Filename too long`，要先在子模块里设 `git config core.longpaths true`。11-18 主仓已拉到 origin/bugfix 11-18，但工作区还停在 07-09：落后 16.9 万个提交、要改 4.5 万个文件，E 盘只剩 7G，没有切过去；查东西用 `git show origin/bugfix:<路径>`。
- ☠11-18 实测：p2/gdconfig 子模块拉不了——SSH（git@）本机没权限；HTTPS 用 GITLAB_TAP4FUN_TOKEN 报「project not found」，说明令牌没有这个仓库的权限。本地配置停在 07-09（45513d5648）。要最新 P2 配置数值，两条路：①用户 `! gws auth login` 重登，读 GSheet；②找人给令牌加 p2/gdconfig 的读权限。
- 11-18 估算 P2 客户端从 07-09 更新到 11-18：LFS +5.2G、普通文件 +2.0G，连 LFS 缓存约 12~13G；E 盘当时剩 8G，还没切。工具 `KB\方法论	ools\git_update_space_estimate.py`。
- ☠11-18 P2 新发现：origin/bugfix 里 `client/Assets/P2/Config` 已经从子模块（gitlink 160000）改成主仓库里的普通目录（7,781 个文件，约 1G）⇒ 最新 P2 配置跟着主仓库走，不再需要 p2/gdconfig 权限。本地旧子模块挡路会报 untracked 冲突，处理办法是把旧目录挪到 `E:\P2\_bak_Config_submodule_20260709` 再 ff。git_update_space_estimate.py 跳过了 gitlink，类似「子模块转普通目录」的情况要另加这部分。
- ☠SVN（Slik）在 PowerShell 里收不到中文路径参数，会报 E000002 不存在；要先 Set-Location 进目录，再对 `.` 操作。`--set-depth exclude` 要连服务器，本机没存 SVN 凭据 ⇒ 让用户在自己的 cmd 里跑。
- ✅11-18 P2 客户端已 ff 到 bugfix f3cd46217381（11-18），工作区干净。最新配置在 `client/Assets/P2/Config/fo/config/*.tsv`（activity_config.tsv 的 A_ARR_activity_components 列存组件 ID）。旧子模块备份在 `E:\P2\_bak_Config_submodule_20260709`（07-09 配置，可删，删前先问用户）。lfs prune 干跑只能回收 140MB，不值得做。
