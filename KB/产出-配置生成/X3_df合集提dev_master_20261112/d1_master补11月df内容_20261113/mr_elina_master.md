## master 补 11 月 df 内容（非钓鱼、非星璃）

用户原话：「可以一起提一个MR，目前我们啥11月内容，除了钓鱼以外，还要MR过去的」；本单内容由用户逐项放行（「可以没问题这块一起提了」）。

| # | 内容 | 文件 | 来源（df） |
|---|---|---|---|
| 1 | 艾琳娜 104703 俱乐部互动四语配音（en/de/fr/ru） | `client/Assets/Res/Audio/HeroClubQte/104703/voice/{en,de,fr,ru}/` 含目录与 ogg 的 .meta，共 20 个（LFS 真文件） | 4d340880ed7 |
| 2 | 俱乐部 QTE 进包校验白名单（json / ogg / voice ogg） | `client/ProjectSettings/TFW Settings/Editor/BuildConfigValidatorSettings.asset` +3 | 78545df95ff |
| 3 | 集卡册鉴赏证预览按配置汇总黑金奖励（原写死四项） | `client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs` +85/-7 | 5055c3435b9（df !5505） |

- #3 只搬 5055c3435b9 对这个文件的 diff（git apply 到 master 版本上），**保留 master 上 e630dc9b7ce 的礼包曝光埋点**，不整文件同步。自动直达 guard 已在 master（!5501），不重复。
- 不带：钓鱼全部、星璃 104404 全部、任何 tsv（逐行三方核对：df 独有行只剩钓鱼 / 星璃文案）。master 已比 df 新的文件（tableResInfo、AtlasItmeIcons、Tools.cs、UIActvMainPanel）不动。
- 不含 `VideoRes/HeroSkin/elina_skin02_entrance_sbs.mp4`（e9 在核，另行处理）。

### 生效方式
- **只发客户端 DLC**（音频资源 + 一个 CS 热更文件）。
- 服务端不动；不改配置表；不涉及协议 / MESSAGE_VERSION，老包不受影响。
- #2 只作用于 Editor 打包校验，无运行时影响。

### 验证
- 客户端离线全量编译（7601 源 / 343 引用）：exit 0，0 错误，305 警告；日志 `D:\X3Compile\d1_elina_master\client_compile.log`。
- 本地 ExportTable（本 worktree，X3_CLIENT_ROOT=worktree/client）：exit 0，InputPath 指向本 worktree；`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated` 三签名齐，0 Exception/Traceback（本单不改 tsv，仅留证）。
- `git merge-tree` 对 origin/master（edd23aba64a）：无冲突。
- 未实机。
