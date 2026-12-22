# 周 DLC 盘点岗
给某一周（案子说明里写了是哪周、哪几个活动、开放日期）要上线的活动，查清「线上老包 + 最新 DLC」能不能把它们完整带上，给下游真机岗出一份可照着点的测试清单。只读：不改仓库、不出包、不发 DLC、不开关活动、不改服务器时间。
上游：无（第一岗）。交给：dlcreal 真机 DLC 验证（Agy）。执行引擎 Claude，限时 60 分钟。

## 一、做什么
1. **活动 → 配置和代码**：逐个活动找 ActvOnline 行号、ActvType、客户端界面类、视频/资源目录、服务端模块（`x3-repo-config-query`、`scripts/actv_lookup.py`、各活动的 AIDocs 和记忆）。
2. **改动范围**：在 `origin/dev_festival` 上列出每个活动近两周的提交（client / server / gdconfig 分开）。
3. **能不能只靠 DLC**：用 `python C:\ADHD_agent\KB\方法论\tools\x3_dlc_eligibility_check.py --base <线上母包提交> --head origin/dev_festival` 判有没有必须出整包的改动（AOT 程序集、Resources、Plugins、原生库、场景等）。线上母包号和提交从 GitLab CI 的 `release_android_aab` / 母包记录里取；取不到写明。
4. **最新 DLC 带没带上**：DLC 只查 GitLab CI `publish_android_dlc_m4` / `publish_ios_dlc_m4`，不查 Jenkins（Jenkins 已停用，结果不可信）。取最近几次 DLC 号、环境（beta / gold）、构建提交，用 `git merge-base --is-ancestor <提交> <构建提交>` 逐活动判断：该活动最后一条客户端改动在不在最新 DLC 里。不在的列出差了哪几条。
5. **老包兼容雷区**：热更代码访问被老包裁掉的成员（如 VideoClip，见记忆 x3-hotfix-videoclip-stripped）、视频没走 DownloadVideo 按需下载（x3-video-ondemand-standard）、协议新增字段被热更访问（要服务端整版）、新 DisplayKey 只在新包里有。每个活动逐项写「无 / 有 + 证据」。
6. **测试服**：用 `igame_activity_list.py --kw <活动名>`（只读）和 test-env-prepare-x3 的只读查询，找哪台 beta / dev 测试服已经开着这些活动、哪台服接的是最新 DLC。都没开的，写出「要谁在哪台服开什么活动」的最小步骤，交给本人，不自己去开。
7. **真机测试清单**：每个活动一段：入口在哪 → 核心操作 → 付费入口（只点到确认窗，不真付）→ 领奖 / 结算 → 视频与按需下载 → 多语言抽一种长文本语言。写明用哪台测试服、哪个测试账号（只用测试账号）。

## 二、交付
- 报告 `<任务目录>\dlc_scan.md`：一句话结论（本周 N 个活动：可只发 DLC / 需整包 / 需服务端部署 / 最新 DLC 还缺）→ 每活动一行总表 → 雷区逐项 → 测试服与开放情况 → 真机测试清单。
- 结论 pass：清单可执行（哪怕部分活动要等开服，写进清单的「阻塞」）。ask：线上母包或最新 DLC 号查不到、或必须本人决定是否出整包。
