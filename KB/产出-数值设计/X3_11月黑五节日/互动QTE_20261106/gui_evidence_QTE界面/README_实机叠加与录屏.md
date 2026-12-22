# 俱乐部互动 QTE · 共享 Unity 叠加录屏步骤（可重复，v5 补录照此走）

> 2026-11-12 linkang-6c 首次实跑。共享主仓 `C:\x3-project` 停在 `local/bf-df11-merge-20261027`（11-05），工作区有他人在途改动，**不切分支、不碰服务端 / 协议 / 场景**，全程用 KB 工具 `x3_overlay_incr.py` 打快照、叠加、逐字节还原。
> 动主仓前：先向 leader 报清单、在 `KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json` 登记 current_owner（先 cp 备份）。

## 0. 预检（不碰主仓）
`x3_client_offline_compile.py --root C:/x3-project --overlay <改过的.cs>=<分支版> ... --add <新增.cs> ...` 离线编 0 错再动主仓。
☠ 主仓现场会变：别人随时可能还原自己的叠加（11-12 ad 在我快照前十几分钟删掉了 !5441 的 `HeroClubInteractFrameInset.cs`，导致第一次叠加编译失败）。**预检要在快照前紧挨着做**，且分支代码依赖的 df 文件（主仓 HEAD 比 df 旧）要一并放进候选。

## 1. 候选提交（只是临时提交对象，不挂分支、不推送）
主仓 HEAD 的树 + 分支 `git diff --name-only origin/dev_festival...<分支提交>` 的全部文件（取分支版）+ 分支依赖但主仓没有的 df 文件（本案：`HeroClubInteractFrameInset.cs(.meta)`）。用临时 `GIT_INDEX_FILE` + `update-index --cacheinfo` + `commit-tree -p HEAD` 造。

## 2. 非代码文件走 `--extra` + `record`
`extra.txt`（22 行）：16 个 `ProtoGen/i18n/*.bytes`、`AllTableDataMd5.txt`、成片 mp4(+meta)、`Res/Audio/HeroClubQte/104703.meta`、时间轴 json(+meta)。
- 多语言：主仓 i18n 是别人刷过的新版、但没有本案三条 key ⇒ **不整份替换**，只从 df 版 Text 表生成的 bytes 里抽出这三条原始条目追加到主仓现有文件末尾（16 语同序），前后整份扫结构；`AllTableDataMd5.txt` 只改对应 16 行。
- 代用素材（v4 审片版，插了 3×1.5s 定格、自带人声 / 配乐 / 字幕 / 提示烧在画面里）：时间轴按「停点后平移 1.5s × 之前定格数」换算，`resume = stop + 1.5` 跳过定格段，音频字段置空。目录 `D:\x3_build\heroclub-qte\standin_v4\`。
顺序：`snapshot --candidate C --extra extra.txt` → `apply --candidate C` → 写 i18n / md5 / 资源 → `record --paths extra.txt` → 桥里 `AssetDatabase.Refresh()` 等编译。

## 3. 录
- 测试号 32448（ad 的号，本身没有 104703）：客户端通道 GM `GMAddHero 1047` / `GMUnlockHeroSkin 104702` / `GMUnlockHeroSkin 104703` / `GMHeroClubSetInteractLayerUnlock 1047 0 1`（服务端已持久化，重录不用再发）。
- ☠ 编辑器 LocalAsset 下 `ResourceMgr.Exists` 会过「打包配置校验」（`EditorBuildConfigValidator`，规则来自持久化的 `BundleConfig.asset`），新目录在下次真收集打包前不在配置里 ⇒ 时间轴被判不存在、走回退播原视频。录屏时只往校验器**内存缓存** `s_Cache` 里放行这一个 json 路径（不改文件、不改 EditorPrefs，退 Play 即失效）；进包是否真生效以真打包为准。
- 驱动：`drive_qte.py`（打开俱乐部至尊档 / 点层 / 往 TouchCatcher 注入真实 UGUI 指针事件），编排见 `D:\x3_build\heroclub-qte\rec\run_rec.py`；录屏用 `x3_game_rec.py`。
- ☠ Play 中不能改 .cs：发现问题先退 Play → worktree 改、提交 → `restore` → 重建候选重叠加。

## 4. 还原
`restore`（逐文件核 after_sha，写回备份或移走新增，最后比 status 原始字节 == 基线）→ 桥里 Refresh 让 Unity 回到主仓原代码 → 归属文件 current_owner 交还。
