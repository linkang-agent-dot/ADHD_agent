# DF 客户端第二轮复查 · 2026-12-21
DF f8c7e15eca8，dev 3bd2f8da5b5，master 79c705479b8。按各自分叉点筛 DF 改动，再排除目标已相同的文件。dev 最后追加的 3 个客户端脚本属于任务计数，与候选无交集。代码静态复查，未验证线上二进制、旧服联机或 DLC 实包。

## 已提范围
[dev !7913](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7913) 和 [master !7914](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7914) 各 53 个文件，未发现新增服务端部署依赖。冬日公主进场、商店表现和典藏演出已覆盖。两条 MR 不开活动。团购购买红点 2d71bceda2a 在 dev 侧可反向应用，不重复搬。

## 可继续拆取
1. 典藏返场 [c0017457862](https://git.tap4fun.com/x3/x3-project/-/commit/c0017457862) 只改 UIPayGachaRerun.cs。抽前记录会弹专属窗的物品，回包后过滤通用奖励展示。当前 MR 缺少其依赖的 quiet 飘字分支，不能直接套补丁。建议先按旧版 FlushEndowItems 移植，回归首次获得、重复获得、跳过、混合奖励。15d51f293b2 中概率按钮和跳过演出需连同 prefab 与生成器复核，排除服务器改时保留进度部分。
2. 大富翁 ccb9f74eed6、542852e441e。两条目标均已有视频目录登记、37 条视频，预制体 Clips 为空。可只提 SeparateOnDemandVideoFolders 的 MonsterMonopoly 一行，配套检查播放等待、选角预览、生成器及预制体。不要整取同提交的 XmasCannon。验证冷缓存、下载中跳过、重进和弱网。旧 [!7653](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7653) 冲突，仅指向 dev。未实测节省量。
3. 夜蕾炮姬 104011（b2922441128、f0a2e1c8229）、赛米拉 101711（117f74af405、40298521831）、圣夜号和航迹（bce08655720、6340122b193）可以先评估资源预载。两套各有 9 个俱乐部视频。目标 HeroSkin 表均未含两个新 ID。只取资源、meta、必要映射与图集，核对打包收集及下载标记，预载不会自动解锁。101711 的互动边距可单独取，钓鱼表和玩法逻辑排除。

## 继续隔离
圣夜截击 2704 与旧服 2703 不兼容。84aa6753722 兑换刷新引用 UIXmasCannon.Hidden，93ba0a87f4a 红点优化也随玩法留后。钓鱼字段 16–20、发奖回退和典藏 59d4e438267 满级纪念卡判定需两端配套。不要用整分支 !7633 替代客户端批次。
