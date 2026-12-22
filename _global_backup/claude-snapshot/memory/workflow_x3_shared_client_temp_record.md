---
name: workflow_x3_shared_client_temp_record
description: 主仓 client 挂着别人在途分支时，临时放入另一分支的配置/图/DK 在 Unity 里录屏验收、录完逐字节还原的流程
metadata:
  node_type: memory
  type: workflow
  originSessionId: 5d9ac2b9-c94a-4788-ab6b-8e0f1ef1f4a7
  modified: 2026-11-12T08:44:06.338Z
---

场景：要在 Unity Play 里录某分支（如 dev_festival）的新内容，但 `C:\x3-project` 主仓 client 挂着别的分支、有几百个在途改动、不能切分支。2026-10-13 万圣门头礼包录屏实做一遍，全程可逆（还原后 `git status --porcelain | wc -l` 不变）。

**步骤**
1. **先问人**：Unity 在 Play、本地服日志里有别人的 GM ⇒ 是别的会话在用，打断前必须用户确认（[[reference_x3_local_server_truth]] 第四问）。
2. **备份清单**：要动的每个已有文件（ProtoGen 的表 + `AllTableDataMd5.txt` + i18n/*.bytes、Display_/Path_*.asset、tableResInfo.txt、图集）`cp -p` 到 scratchpad，路径写进 `_list.txt`；新加的文件写进 `_new_files.txt`。备份的是**工作区当前版**（含别人在途改动），不是 HEAD。
3. **配置**：`git cat-file -p origin/<b>:<path> | git lfs smudge` 取文件，按该分支 manifest 自证 md5；client manifest 里 i18n 行是 `i18n\xx.bytes`（反斜杠），df 的是 `i18n/xx.bytes`，匹配时要兼容。服务端用 `KB\方法论\tools\x3_server_bin_feed.py`。
4. **图 + .meta**：png 走 LFS smudge，**.meta 不是 LFS，用 `git show` 直取**（smudge 非指针会报错写坏）。
5. **DK**：两分支的 Display/Path 差太多时 `git apply` 打不上（它是原子的，失败不改任何文件）⇒ 手工追加：Display 末尾追加；Path 的 keys 段、values 段各追加到段末，并逐下标校验平行。☠ values 段里可能有长路径折行（下一行是缩进的续行），找段末要取最后一条 `objPath`，别遇到异常行就停。图集在 Editor Play 不影响显示，可以跳过。
6. **白名单**：`client\Assets\Editor\Config\tableResInfo.txt` 追加 DK 行（CRLF）。之后**退出 Play → AssetDatabase.Refresh → 重进 Play**（白名单是静态缓存），用 `x3_actv_shot.py --dk` 探新 DK 是否解析到路径。
7. **录**：`x3_game_rec` + `x3_review_rec`，输出 D 盘（[[feedback_recording_drafts_on_d]]）。点按钮时，带 onClick 回调的控件（ItemUnitView）要反射调委托；每一步都要拿服务端日志核真发生了。
8. **还原**：服务端 `x3_server_bin_feed.py restore`，多次 feed 要按逆序还原，再 reload；client 按 `_list.txt` 拷回、删除 `_new_files.txt` 里的文件；Unity 退 Play + Refresh；最后核对 `git status` 条数和开始前一样。GM 开的活动实例、加的道具先删掉。

**Why**：直接切分支或整份替换会冲掉别人的在途改动；这套做法只动自己要的行和文件，而且每一步都能还原。

- ☠ **2026-10-19「没人在用」也要现查、并在录制中途再查**：用户说没人用，叠加 + 录了两段后，另一会话（猜酒杯）在主仓新建了 `UIWineCup.GrandPrize.cs` 且编译不过，Play 被挡（`All compiler errors have to be fixed before you can enter playmode`）。判据：`ls -lt --time-style=full-iso client/Assets/Scripts/UI/*/` 看最近几分钟有没有不是自己写的文件、`git status --porcelain | wc -l` 是否在自己没动时变了。发现就停手还原，别去修别人的 WIP 文件。
- 叠加的新 .cs：Unity 的 `refresh_unity(scope=scripts)` 不会导入新文件（报 CS0246 找不到类型），要 `AssetDatabase.ImportAsset(<路径>, ForceUpdate)` 再 Refresh。还原时删掉新文件后也要 Refresh 一次。

- ☠ 2026-10-19：别的会话（猜酒杯）修好编译后立刻进 Play，**用的也是测试号 30978**。判据：`isPlaying=True` 但不是自己进的 + game 日志出现自己没发的 `OnLoginReq ... playerID: 30978`。这时绝不叠加文件、不进 Play；等「连续 10 分钟不在 Play 且主工程 10 分钟无新改动」再动。

- ☠2026-11-03：还原时直接把打开着的场景文件（GameBoot.unity）拷回去，Unity 会弹模态框「The open scene(s) have been modified externally」，bridge 被一起卡死，只能人工点 Reload。正确做法：还原 .unity 场景之前，先通过 bridge 退出 Play，并 EditorSceneManager.NewScene 或打开别的场景，把它卸掉；拷回之后再打开原场景。模态框真弹出来了，就点 Reload（硬盘上是原版），别点 Ignore。

- ☠2026-11-03 R2 实测：为了切登录服去改硬盘上的 GameBoot.unity，会反复弹「modified externally」模态框，还可能把正在运行的 Play 打断。正确做法是根本不往叠加清单里放场景文件，登录服、启动参数都用 bridge 在内存里设，不保存场景。

- ☠2026-11-03 3733 实测：共享主仓分支（local/bf-df11-merge-20261027）比 df11 旧时，**带协议变更的功能**（3733 阶段奖：proto 2646→2649）没法临时叠加。整份目标协议会把现场别的在途改动（多倍券 couponExtraInfo、远航赛 personalRankId）一起冲掉。派实机验收前先比一下主仓和目标分支的协议版本，不一致就改走 beta，或者等主仓分支合上 df11。

- ☠11-04 第三次撞墙（3733→海妖挖孔）：共享主仓 Editor 协议 2646（MD5 438D65C9），df11 tip f771 已 2649（MD5 C848CCE4，activity/gift/msgid 变、fishing78→80、新增 unionRecharge79）。**凡合进 df11 且依赖新协议的功能都无法在共享 Unity 临时叠加录**。派录屏前先比两边 MessageVersion，不一致就别派共享 Unity，改走 beta 出包+MuMu 或等主仓升版（用户拍板）。
- ☠11-04 非黑五窗口（远航赛 Claude fd27fab4）未登记归属文件就往主仓放代码/配置、让共享 Unity 编译、本地服重载，主仓 status 1318→1325。归属文件只约束黑五派出的窗口，管不住其他案子的窗口。叠加前必须现场重盘 status，不一致就停、查是谁（grep 近 40 分钟 ~/.claude/projects/*.jsonl 与 ~/.codex/sessions 的文件名/关键词），基线以开工瞬间观测值为准，不删别人的文件凑旧基线。
- 11-04 起协议不一致的录屏走受控整合工具（见 reference_x3_kb_tools_catalog：x3_controlled_integration.py），用户拍板「录屏直接用 unity」，不走 beta+MuMu。
- ☠11-04 受控整合首次真跑：apply 297 文件后编译 6 错且 restore 被 index 字节断言卡住，主仓一度带叠加停服。教训：apply 前离线双端编译必须 0 错；restore 断言比 ls-files -s 语义；出事第一优先还原，第二轮整合延后。细节见 KB\方法论\tools\X3受控整合与还原_步骤说明.md。
- ☠11-04 受控整合实测代价：主仓在途与 df11 分叉到 297 文件/80 未决时，12:15→13:50 一个半小时两轮仍编不过（client 6 错、server 新错），主仓被叠加态挂住 1 小时+、3 服停。结论：分叉大时受控整合不划算，应向用户提 beta 出包+MuMu 或升级主仓分支；受控整合只适合少量文件的小分叉。
- ✅11-04 leader 亲手还原受控整合叠加的做法（可复用）：按 applied.json 逐条——before_sha256 有值→从 original\ 拷回并校验 SHA；无值（叠加新增）→**移到 D 备份目录而非删除**，再清掉因此变空的目录（否则 Unity 会给空目录生成 .meta 改变 status）；不写 .git/index；用 baseline_initial.json 的全量文件 SHA + scene_sha256 复核，status 与 1318 基线逐行比；本地服按 server_processes_before.json 原命令重启（Center 走 dotnet run --no-build，cwd=server；Game/Map 直接 exe，cwd=server\Resource）。小叠加缺 DK 登记时优先 Play 期间 bridge 运行时登记，不动 Path/Display asset。
- 11-05 黑五钓鱼(10072106)无叠加录屏可复用：①派录前先比「主仓 vs 目标分支」该功能的 AO/Cfg 行 + 协议差，一致就直接跑不叠加；②本地 GM `GMAddServerActivityByCfgId` 建的是**服务端实体**，`GMRemoveServerActivityByCfgId` 对非 AllServerActivityTypes(如 501 钓鱼)**只删玩家那份**，重登又回来 ⇒ 实体要服务端 REPL 反射 `Play.ActivityMgr.ForceEndAndDeleteServerActivity(id)`（id 从私有 `mCid2Ids` 取）；③开主 AO 会自动带出关联子活动，别再手动开子 AO（会出两个页签）；④需要「把握时机」的点击玩法用 EditorApplication.update 回调在命中窗口调界面自己的私有方法（钓鱼 Hit），不控电脑。驱动脚本范本 `D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\钓鱼_3749_实机录屏_20261105\fish.py`。
- ☠11-10 星辰命运轮 R7 第3轮（录成，还原逐字节 328 条）：开工前**先读 KB `X3受控整合与还原_步骤说明.md` 末尾**（上一个窗口刚写的坑，这次漏读又撞 cwd）。三服 cwd 一律 server/Resource、直接起 exe；内存 3~4G 时 apply 前台分步串行（每步查空闲 ≥2.5G），后台整段跑会被回收；协议「取目标版」要覆盖同 proto 全部生成件（含 CSSharedHotfix 那份）。可复用脚本 `KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/P2界面搬运_R7_20261109/tools/r7b_run.py`（R7_OUT/R7_EXPORT 环境变量换轮）。
- 11-12 福箱互动预览 3 轮叠加录屏（x3_overlay_incr）新坑：
  - ☠ 新资源目录不在 `TFWConfig/BuildConfig/BundleConfig.asset` 时，Editor 的 `EditorBuildConfigValidator` 会让 `ResourceMgr.Exists` 返回 false，资源「明明在却加载不到」。录屏时可以在 Play 内存里往 `BuildConfigValidatorSettings.whitelistPatterns` 加通配再 ClearCache，不保存；正式做法是在 MR 里补 BundleConfig 的登记。
  - 录干净版：左上 Fps 是 `DevelopTools` 用 OnGUI 画的，不是 UI Text，要把这个组件 `enabled=false`；GM 按钮隐藏文字为「GM」的那个 Selectable。
  - 叠加新 .cs 后 Unity 会生成 .cs.meta，手写的 ogg.meta 也会被它补全重写，还原时 verify 会报「多出 / 未放行」。把这些 meta 拷回分支一起提交，主仓里多出来的移走。
  - 共享主仓的 i18n bytes 不等于用工作区 tsv 重新生成的结果，只能在末尾追加：工具 `KB/方法论/tools/x3_i18n_bytes_append.py <tsv> <前缀>`。
  - push 时报 pre-receive「LFS objects are missing」：先 `git lfs push origin <分支>` 再 push。
  - 录制期间有人手动点 Game 视图，会让 QTE 被「自动通过」、小窗被重开。录完一定要抽帧核步骤。
- 11-12 只缺新文案时不用全量导表：取 `origin/<分支>:gdconfig/Tools/table_exporter/gen_i18n.py` + `gdconfig/tsv/i18n/Text__Text.tsv` 到临时目录，`python -I -c "import gen_i18n; gen_i18n.GenI18n(<tsv>, <out>, <data>)"` 直接出 16 个 `i18n/*.bytes`（+LangInfo.json）；叠加时替换这 16 个文件并只改 `AllTableDataMd5.txt` 里对应 16 行（客户端会校验），按 x3_overlay_incr 的 record 补登、录完还原。叠加预检先用 `x3_client_offline_compile.py --root C:/x3-project --overlay ... --add ...` 离线编 0 错再动主仓。
- ☠11-17 钓鱼规则页 v3：持有共享 Unity 期间，另一个窗口（钓鱼 Codex，!5696）往主仓提交了 42cf8fcaf8e，还叠了未提交的 UIRuleDesc/Text.tsv。我二次叠加时没比对就直接 cp，覆盖了它在主仓的 RankColumn.cs 和 i18n bytes，原内容丢失、无法确认。**每次往主仓叠文件前（不只是第一次）**：先 `git -C C:\x3-project rev-parse HEAD`、`git status --porcelain`，和接手时的备份（head.txt / git_status_before.txt）比；再逐个比对要覆盖的文件，sha256 必须等于「上次自己叠进去的版本」或「基线」。发现漂移就先停手报 leader，备份后再动。还原目标以 leader 定的为准，例如「基线 + 别人已提交的 commit」。
- 11-17 HybridCLR AOT 检查（HotFixILPostProcessor）只在 Unity 里跑，离线 csc 查不出：`Where(dict.ContainsKey)` 这类方法组转成的委托，如果指向 AOT 程序集里带值类型泛型参数的方法，会报 error。改写成 lambda `x => dict.ContainsKey(x)` 即可。

- ☠ 11-17 实证：共享主仓有文件是「HEAD 内容的 CRLF 版」（core.autocrlf=input 下 git status 视为干净）。叠完用 `git checkout -- <f>` 还原会写成 LF ⇒ status 字节相同但文件 sha256 不同。还原判据必须是逐文件 sha256 == 叠前基线（叠前先存每个目标文件的 sha256，最好直接备份原字节）；遇到这种情况按 CRLF 写回（`git show HEAD:<f> | sed 's/$/\r/' > <f>`）再 `git update-index --refresh -- <f>` 让 status 回到原样。
- 11-17 老虎机 v2 叠加（run4，`D:/x3slot_overlay/run4/overlay4.py` 复用 e3 的 run2/run3）：①`x3_table_bytes_splice.py table` 新增行进不了二级索引 ⇒ 有 PackType 索引的 **Pack 加新行必须整表换**（先核 CfgProtos 主仓=df）；②其 `i18n` 只能追加、遇已存在 key 报错停 ⇒ 改已有 key（如 ChainPack 改名）用 overlay4 的 `replace_key()` 原位替换 16 语再改 md5；③别读别人正在用的 worktree 取文件（e3 WT 已漂到新 tip 且有 8 个未提交），改从 `origin/<b>` git show/lfs smudge 镜像到自己目录。
- 11-17 run4 小坑：`x3_unity_bridge` 对 `EditorApplication.isPlaying` 做 set 回 ok=False 不生效 ⇒ 进 Play 用 `{"type":"UnityEditor.EditorApplication","member":"EnterPlaymode","kind":"call","args":[]}`（约 2 分钟进入）；「币不够弹获取途径」直接点 `UISlotMachine/Root/SlotPanel/Spin`（Fire）即走真实 CheckItemEnough(showObtain) 链路，驱动脚本 `D:/x3slot_overlay/run4/rec/run4_drive.py`（复用 e3 的 `D:/x3coupon_rec/drv.py`）。
- 11-17 `x3_client_offline_compile.py` 编「df tip + 分支」：主仓比 df 旧时，把 `git diff --name-only <主仓HEAD> origin/<b> -- client/Assets/Scripts` 的 .cs 全 overlay 成 df 版再叠自己的；☠主仓里已有的文件（别人叠加的未跟踪文件也算）必须用 `--overlay` 不能 `--add`，否则 CS0102 重复定义；☠参数文件在 Windows 用 Python 文本模式写会带 ，bash mapfile 前先 `tr -d `，否则 argparse 报 unrecognized arguments。参考 `KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/老虎机正式数值_20261104/tools/r6_compile_args_fix_20261117.py`。
- 11-17 本机常驻 Unity(6G)+三服时，后台 ExportTable 会被 Claude Code 低内存回收（日志停在「protoc 编译成功」后、写出的 exit=1 是包装脚本记的中断码，不是导表失败）；被回收的命令不得自行重跑，报 leader/用户确认后前台跑。

- 11-17 第6轮新做法：共享主仓落后于 MR 好几层（!5760、互动预览、第6轮）时，不要再在 run4/run5 上继续叠 patch。改成从 MR tip 用 `git show` 整文件取客户端文件，LFS 文件走 `git lfs smudge`；配置表从本分支官方导出整表替换，再重算 AllTableDataMd5。先跑 snapshot，再离线编译把关。新 GUID 先用 `comm` 对比 prefab 两版的 guid 集合，确认主仓都有。范本 `KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\老虎机正式数值_20261104\tools\r6_shared_unity_overlay6_20261117.py`。
