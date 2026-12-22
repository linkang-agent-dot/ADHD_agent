103603 哈妮黑金、101705 窖藏侍酒师·赛米拉此前缺少专用俱乐部基础动作与点击遮罩，现役加载规则会回退原皮。本 MR 补齐两款各 9 支专用 SBS 基础动作及配套遮罩，沿用现有按皮肤 ID 加载和目录收集规则。

本次只带 **40 个新增资源文件**：

| 内容 | 文件 |
|---|---|
| 18 支基础动作视频 | `client/Assets/Res/Video/HeroClubVideo/RoleF1036_103603_*_sbs.mp4`、`RoleF1017_101705_*_sbs.mp4`，各 9 支：greet、idle、reject、touch_head/hand/body 的 high/low |
| 2 张点击部位遮罩 | `client/Assets/Res/UI/Spirits/Club/images/mask/RoleF1036_103603_mask.png`、`RoleF1017_101705_mask.png` |
| 20 个配套导入文件 | 上述每个资源的 `.meta`，GUID 原样保留 |

资源已在 df 提交 [9f87b21ea05](https://git.tap4fun.com/x3/x3-project/-/commit/9f87b21ea052c908d305f993d02d5674f2393a91)，18 支已获 leader 验收。本分支从最新 `origin/master` 新建，逐路径搬入该提交的精确资源内容，未 cherry-pick 整个 df 提交；不含代码、配置、DK 或其他资源改动，也不包含共饮、耳语或 QTE。

验证：20 个 LFS 指针的 OID/大小及实际资源字节、20 个 `.meta` 和 GUID 均与 df 原提交一致；18 支视频完整解码通过，规格为 1620×1080、H.264、yuv420p、30fps、无音轨；离线 172 项检查通过。已读当前 master 的路径拼接、R8 可读遮罩导入及 HeroClubVideo/Club images 收集规则，兼容现有实现，无需额外 DK/收集配置或代码修改。

**未做共享 Unity 实机核（待排期）**。离线核对不代表运行时已播放；待排期后检查两款九动作及头/手/身体点击是否走自己的皮肤路径。

**生效需随发版 DLC**：合入仓库后仍需构建/发布资源并更新运行时索引，未发布时 `ResourceMgr.Exists(path, false)` 仍可能回退原皮。master 由 zhangli 合并；本单仅提 MR，不合并、不启用自动合并。
