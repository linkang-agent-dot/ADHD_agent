---
name: reference-x3-dlc-eligibility
description: X3 判断一批改动能不能只发 DLC、还是必须出整包（热更程序集清单 / AOT 例外目录 / 只能整包的路径 / 基线怎么取）
metadata:
  node_type: memory
  type: reference
  originSessionId: 1d054dd0-b371-4cc6-99ab-14df1590f6b9
  modified: 2026-11-12T11:58:53.017Z
---

**用户问「哪些不能用 DLC 发」时，基线取「上一个整包」的提交**：在 Jenkins 172.20.110.29 的 `x3-android-aab` / `x3-ios` 构建 console 里 grep `gitCommitID=`（例：10-14 qa gold #586 = f19cc46f8a6），然后 `git diff --name-only <它>..origin/qa`。用户口径是「昨晚进 qa 之后的新内容」。

- 热更程序集清单：`client/HybridCLRData/HotDllInfo.txt`（Framework / LoopScrollRect.Runtime / water-system / GameBoot.Hotfix / Poco.UGUI.X3 / GameMainLogic / TGS）。
- `client/Assets/Scripts/**` 属于 GameMainLogic，可热更。**AOT 例外**：`Scripts/CSShared/Map/Common/Libs`（SharedMapLibs）、`Scripts/Utils/Triangle`，还有 GameBoot.Install / FrameworkConfig / Framework.SDK / Localization / Adjust / UWA。
- 只能出整包的路径：`/Resources/`、`StreamingAssets`、`/Plugins/`、`client/Packages`、`ProjectSettings`、`.asmdef`、`link.xml`、原生库、EditorBuildSettings 里 enabled=1 的场景（只有 GameBoot.unity；其他场景都是 0，走 AB）。
- `client/Assets/Res/**` 打 AB，可以走 DLC。配置走「同步配置」，不需要 DLC（R:x3_client_resources）。🔴10-23 改正：这只对服务端和测试环境成立；**线上客户端的配置在 DLC 的 `x3.config.ab` 里**，要出新 DLC 才能到玩家。查线上指向哪个 DLC：`curl "https://9058af16802e2fx3-tgsus3.a3games.com/tgs/gateway2/entrance?client_id=x3:<包号>&bundle_id=<bundle>"`，看 bundle_source。服务端 GameServer.Hotfix 走服务端热更。
- 🟡 Shader 新增 include 或关键字时，老包可能缺对应变体，要上真机看。`ActivityImg_Download` 里的新图发出去后要真机复核（挖孔那次出过新图 null）。
- 在 x3-project 仓里 `git show origin/qa:.claude/...` 要加 `MSYS_NO_PATHCONV=1`，否则 Git Bash 会把 `:.claude` 转成 Windows 路径并报错。
- 工具：`KB\方法论\tools\x3_dlc_eligibility_check.py --base <sha>`（一条命令出分类，exit 1 = 有必须整包的）
- 案例归档：`KB\产出-数值设计\X3_8-10月节日需求\万圣DLC可发性审查_20261015.md`

## 2026-10-15 找「线上母包」的方法（用户更正：别拿卡审的包当基线）
- 最近一个整包可能还卡在审核，**基线要取已经上线的那个**。用户主要关心 iOS。
- 110.29 的 `x3-ios` / `x3-android-aab` 只保留最近约 14 个构建，再早的查不到 console。要往前追，就扫 `x3-gold-dlc-regression` 各次构建的 console：「上游：x3-ios #N … branch=…」和「上游 x3-ios#N 构建版本 0.10.xxxx」能把整包号和版本对上；安卓老包列表在「【3/6】老包 AAB 列表」段。
- 拿不到 gitCommitID 时，用构建时间去近似：`git rev-list -1 --before=<构建开始前> origin/<分支>`，结论里要写明是近似值。
- 还要查方向 B：资源框架等 AOT 包新增的 public 方法，在热更代码（Scripts/、GameBootLogic/Hotfix、TFWCore/Script）里有没有调用。没有调用，老包才安全。
- 10-15 iOS 链：#1552（10-10，0.10.3873）→ #1559（10-13 master，ba673440ed3）→ #1566（10-14 qa，卡审）。
- 构建号对不上提交号时，按「结束时间减去构建时长（iOS 约 75~97 分钟）」推出开工时间区间，再查这段区间里有没有只能整包的改动（`git diff --name-only <区间头> <区间尾> | grep Packages|ProjectSettings|Plugins|Resources|link.xml|asmdef`）。没有的话，区间里取哪个提交当基线结论都一样（10-15 #1552 实证）。
- 方向 B 的落地做法：把热更启动和下载代码（Boot.Res / OnDemandManifestPuller / Boot.CDN / OnDemandAssetsMgr）里新增调用的 `ResourceMgr|StreamingManager|BundleManifest*` 接口列出来，逐个 `git grep (public|internal).*\b名\b` 比对基线和现在的签名；**两边都没搜到时会显示「签名未变」，这是假象**，要另外数一下基线里出现了几次。

## 2026-10-21 线上「已修好的 BUG 又被报」先查玩家 DLC 号含不含修复（X3NEW-3865 实例）
- 玩家 DLC 号看客服单 `version: 0.10.<包号>.<DLC号>`（如 0.10.4615.4627）；BI 登录表只有包号。
- DLC 号 → 构建提交：Jenkins 172.20.110.29 `x3_android_res_bundle`（iOS=`x3_ios_res_bundle`）匿名可读，`/job/<job>/api/json?tree=builds[number,timestamp,actions[parameters[name,value]]]` 列构建，`/<n>/consoleText` grep `0.10.46xx` + `gitCommitID=`。10-16~19 安卓：#970=4627@51964903c00 · #971=4630@bc287f46cae · #972=4632@a3e848f975c · #974=4635@77bb4f1a7fb。
- 再 `git merge-base --is-ancestor <修复sha> <DLC sha>` 判包没包含；工具一条命令：`KB/方法论/tools/x3_dlc_has_fix.py --fix <sha> --bug <sha>`。不含 = 玩家停在旧 DLC，**重启游戏（DLC 第二次启动才生效）即可，不用改代码**。
- 2026-10-31 ☠`x3_dlc_has_fix.py` 列出的 DLC 不一定是线上包：x3_android_res_bundle 也会跑 `opt-client-build` 等分支的 dev 测试包（env_build=dev），fix=Y 不代表线上已发。判断线上要看构建参数 `branch=master/qa` + `env_build`，查法：`/job/x3_android_res_bundle/<n>/api/json?tree=actions[parameters[name,value]]`。

## 2026-11-11 节日开前「第一周内容玩家拉到没有」查法（黑五 W1 实例）
- ①`x3_dlc_live_versions.py --since <昨晚>` 认线上 DLC 号（11-11：安卓 4766 / iOS 3978）→ ②110.29:8080 `x3_*_res_bundle` 最近 branch=master env_build=gold 的构建 console grep `gitCommitID=`+`versionCode:`（4766/3978=master fecb46ccd89）→ ③`git rev-list` 只能看出提交没进，**内容判断要逐行比 tsv（工具 `KB/方法论/tools/x3_tsv_row_diff.py`）**（df 的「dev 重做」提交换了 sha，内容可能早已上线）：比 ActvOnline/Pack/Item 等表的行（脚本思路=按首列 ID 对两 ref 的 tsv）+ `git diff --stat <DLC sha> origin/dev_festival -- <该活动的 UI 脚本/prefab>` → ④`x3_dlc_eligibility_check.py --base <DLC sha> --head origin/dev_festival` 看有没有只能整包的改动。
- 结论模板：已在 DLC 的 / 只在节日分支要走 DLC 的（按活动列）/ 另要服务端部署的（非 .Hotfix 程序集）。
- 11-12 复跑（4770/3981=master ca2d85a51d1）：结论在 `KB\产出-数值设计\X3_11月黑五节日\第一周×今日合入_审查_20261112\DLC依赖_第一周能不能按时开.md`。☠头号漏点：**当天合进 df 的配置改动**（例：每日充值加第2档、加白名单）也要等 DLC；活动的界面在线上了不代表能开，活动行和礼包行也要在线上 DLC 里。`x3_tsv_row_diff.py` 的文档串已经改成 raw（原来含 `C:\x3` 报 SyntaxError）。客户端日活里冒出新的 versionCode，先查 `x3-android-aab` 是不是送审整包（4774=audit 分支）。
- ☠比「某功能上没上 master」时 prefab 大段差异先排除重序列化噪声：`diff <(git show A:f | sed -E "s/&[0-9-]+|fileID: [0-9-]+//g" | sort) <(同 B)`，只剩 0.0→0/mEditorMode 之类=Unity 重存（11-11 远航赛 RegattaReward.prefab 来自 dda9f47b27c「meta 自动生成」），不算功能缺口。
