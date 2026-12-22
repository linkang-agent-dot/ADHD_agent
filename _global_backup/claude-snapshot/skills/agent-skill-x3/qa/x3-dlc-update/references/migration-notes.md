# 从 X2 迁移到 X3 的差异说明

> 📦 **历史存档，日常用不到。** 本 skill 由 `skills/qa/x2-tgs-skill` 改写而来，这里记录当年的
> 迁移差异，只在「为什么 X3 不这么做」这类考古问题上有用。新人不必读。
> ⚠️ 其中「TGS 认证复用 tgs_call.py」的说法**已过时**：2026-11 起 mcp-tgs v0.0.9 移除 mcporter / tgs_call.py，
> 本 skill 统一走 `scripts/tgs-mcp-call.js`（读用户级 MCP 配置直连），见 SKILL.md。

## 架构层面的本质改变

| 维度 | X2 老 skill | X3 本 skill |
| ------ | ------------ | ------------- |
| TGS 认证 | 自带 `tgs-query.js` 拼 JWT + 裸 HTTP，需 `~/.tgs-auth.json` | 复用 mcp-tgs 的 `tgs_call.py`，认证走 mcporter |
| Name Server | 脚本里硬编码 X2 beta/gold 地址 | 由 mcporter 接管，本 skill 不涉及 |
| client_id | 硬编码 `x2:tgs.26.3.4` | tgs_call.py 内部处理，本 skill 不涉及 |
| 渠道配置 | 脚本里硬编码全部 bundle_id/版本/gate_addr/cdn_url（200~228 等 id） | **运行时 entrance-query 动态拉取**，零硬编码 |
| route 表 | 自带 `tgs-routes.json`(234KB) + `route-table.js` | 不需要，路由由 mcp-tgs 提供 |

**未迁移的 X2 文件**（X3 不需要，已被 mcp-tgs 覆盖）：
`tgs-query.js`、`src/route-table.js`、`tgs-routes.json`、`setup-auth.sh`、
以及一次性脚本 `update-dynamic.js` / `update-android-hotfix.js` / `update-ios-hotfix.js` /
`batch-hotfix-update.js` / `update-dlc-20260331-night.js`（这些是 X2 某次发布的快照，逻辑已通用化进 `update-dlc.js`）。

> ⚠️ **2026-09-12 复核：下面两节是 2026-06 迁移时的待办清单，大部分已完成**——
> channels / dingtalk / gsheet / branches 都已填入实测值并经多轮真实发布验证。
> **仍未完成的两项**：config.json 的 `gitlab_compare_url_tpl`（还是 `<x3 group>/<x3 client repo>` 占位符）
> 与 `gsheet.apps_script_id`（还是 `<...>`）——用到时再填，不要拿 X2 的值顶替。
> 保留是为了留下迁移决策的来龙去脉，**读的时候别当成"还没配"**。
> 另注：第 44 行「批量更新只动通配符 + default」那条 X2 经验**在 X3 已被推翻**，
> 见 config.json 的 `version_update_policy.update_wildcard_and_default: false`。

## X3 必填（config.json 占位符）

动手发版前必须把这些 `<...>` 换成 X3 真实值，否则脚本会报错拒绝执行：

1. `channels[]` 的 `branch` / `bundle_id` / `platform` —— **X3 的渠道分支映射我没有**，
   需从 X3 的构建/发布流程确认（X2 是 master_bugfix→老包、master_a3→A3 包，X3 不一定同构）。
2. `dingtalk.webhook` / `at_mobile` —— X3 发布群机器人，**严禁复用 X2 的**。
3. `gsheet.*` —— X3 版本发布表 ID / 页签 / Apps Script ID。
4. `gitlab_compare_url_tpl` —— X3 客户端仓库的 compare 路径。

## X3 待确认（标注在各 references 的【X3 待补】）

- 构建通知截图里 X3 的版本号格式，hotfix 数字怎么取（X2 是末尾段）。
- JIRA project key / commit 前缀：X3 用 `X3-` / `X3NEW-`（已按 CLAUDE.md 写入 prefill-sop.md），
  但发布表登记口径需与 X3 团队对齐。
- 发布表列结构、回退log/Revision log 是否与 X2 同构。
- Revision log "主发布分支" 对应 X3 哪条渠道。
- `version_update_policy.skip_specific_version_regex` 默认 `^\d+\.\d+\.\d+$`，
  需确认 X3 版本号格式是否匹配（若 X3 用四段版本号要改正则）。

## 没改动的通用经验（X2 验证过，X3 大概率成立，但建议首次发版时复核）

- 钉钉 text 内容禁用 markdown 语法，否则 \n 换行失效。
- entrance 用 patch 而非全量 edit，避免漏字段 `xxx is blank`。
- 批量更新只动通配符 + default，跳过具体版本号条目。
