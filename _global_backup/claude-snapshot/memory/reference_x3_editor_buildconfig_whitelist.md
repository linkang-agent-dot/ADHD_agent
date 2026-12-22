---
name: reference_x3_editor_buildconfig_whitelist
description: X3 按路径加载的资源走自定义打包收集时，Editor 里 ResourceMgr.Exists 判 false——用 BuildConfigValidatorSettings 白名单放行（11-12 艾琳娜 QTE !5510）
metadata:
  node_type: memory
  type: reference
  originSessionId: 3eafe077-0376-4435-8dae-867b671ecc45
  modified: 2026-11-12T13:15:50.273Z
---

**现象**：资源真机能进包（自定义 AssetBundleCollect + BundleMarkConfig 标记），但在 Unity Editor 里 `ResourceMgr.Exists/Load` 判「不在打包配置」→ 入口按钮不出 / 功能退回兜底分支。

**原因**：Editor 的 `EditorBuildConfigValidator.IsAssetInBuildConfig`（com.tfw.resources 包）只认 `TFWConfig/BuildConfig/BundleConfig.asset` 的目录规则（另有 DK、精确缓存、远端 manifest、图集兜底），**不认自定义收集代码**。

**修法（只影响 Editor）**：在 `client/ProjectSettings/TFW Settings/Editor/BuildConfigValidatorSettings.asset` 的 `whitelistPatterns` 里加路径规则，`*` 只匹配单段目录（`[^/]+`，不跨 `/`），多层目录要逐个形状写。先例：HeroStoryOverview、HeroClubQte（`*/*.json`、`*/*.ogg`、`*/voice/*/*.ogg`）。加完拿 df 的文件清单用同一个正则核一遍，确认全部命中。

**判断该加白名单还是 BundleConfig 规则**：已经有自定义收集的，加白名单就够了（避免两套规则重复收集）。没有任何收集的，要加 BundleConfig 规则，或者走 DK 注册（[[workflow_x3_dk_registration]]）；真机打包都要请打包负责人过目并真打一次包。

**为什么要记下来**：6c 录屏时是在 Play 内存里临时加白名单绕过的，没保存，所以代码合进 df 以后，Editor 里看不到互动预览按钮。

另有一条同轮踩坑：派单 / 交接信息可能已经过时（这次派单说的「要合 df / 接界面 / 进包」早已随 !5478 合入）。开工前先用 `git log --cherry-pick` 和 LFS sha256 核对 df 实况，再决定做什么（[[feedback_check_live_status_before_reporting]]）。
