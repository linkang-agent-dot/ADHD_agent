# 两款俱乐部基础资源 · master合入方案

负责人关心：哪一个独立提交可合入 master，是否要附带配置或代码，以及正式包还差什么。

## 11-20执行结果

用户已授权直接提master MR，已从最新master `e07709a9491e80ed2f70203490a6302f83a4cc64` 建D盘稀疏WT（含/.agents/），逐路径携入40资源文件，未cherry-pick整提交。

- MR：[!5939](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5939) → master，当前opened/mergeable，未合并、未启用自动合并，交zhangli合。
- 分支：`feature/club-two-skins-master-20261120`；commit：`716260d67c26d370faf61de518400757c9fae59a`。
- 离线172项通过，40个Git blob与df源一致；20 LFS/20 meta GUID/18完整解码已核。当前master现役路径与收集规则兼容，无需额外DK、代码、配置改动。
- 本地/ls-remote/GitLab branch API的提交SHA相同，正常hooks push已确认。
- 未做共享Unity实机，仍待排期；生效需随发版DLC。证据：[本轮交付](master_MR_20261120/README.md)。

## 11-19原始方案与当时证据（历史时点）

资源提交：`9f87b21ea052c908d305f993d02d5674f2393a91`，共 40 个新增文件（18 mp4 + 2 点击遮罩 + 20 meta）。df 远端核验：通过，提交在远端分支祖先链且20个LFS指针与FINAL文件一致。实际明细见 repository_delivery.json。

11-19方案制定时 master 核对点：`6797fa948e063175686f3bdbb530939210560e0c`。本次仅提供 master 合入方案，未合入或推送 master/dev。

1. 从最新 origin/master 创建自己的稀疏资源 WT/分支，只带入上述独立资源提交。目标目录已存在，不新增无关目录；保留每个媒体文件的 .meta/GUID。
2. 核对 payload_expected_files.json 的 40 文件及 LFS 指针；若目标已由其他人补入同名文件，逐项比较，不批量覆盖。
3. 现役 ResolveClubVideoPath/BuildMaskPath 按自己的皮肤ID拼接路径；HeroClubVideo 和 Club/images 按目录收集。源加载/导入/收集文件与当前 master 比较结果如下。无需改 HeroSkin、HeroClubInteract 或新增 DK。
4. 跑现行视频和资源闸门，提交 master 资源 MR。随后按项目发布流程构建/发布 AB/DLC，并更新 ResourceMgr 实际索引；只有仓库新增文件，运行时 Exists(path,false) 还不能命中未发布资源。
5. Unity/游戏验证另向 leader 排时段，核对两款九动作与点击头/手/身体自己的加载路径。共享 Unity 本轮未使用；现有离线日志不是运行时日志。

- `client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs`：与 master 对象相同。
- `client/Assets/GameMainLogicEditor/AssetPostprocessor/CustomizeAssetPostprocessor.Texture.cs`：与 master 对象相同。
- `client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs`：文件有其他功能更新，本次不附带覆盖代码。
- `client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.cs`：文件有其他功能更新，本次不附带覆盖代码。

11-19时点master差异已读：Tools只新增钓鱼路径；AssetBundleCollect新增海妖药浴/深海等其他目录处理，HeroClubVideo分组与Club/images收集未改变；俱乐部加载与遮罩导入器对象相同。

视频为 1620×1080/H264/yuv420p/30fps/无音轨；样片24fps只留审样历史。遮罩为自己造型的RGB分区，沿现役可读R8导入规则。首帧取景按同英雄高度951、脚底Y1004对齐，循环idle首尾SSIM为哈妮0.967610/赛米拉0.951598。没有共饮/耳语/QTE，没有配置修改。
