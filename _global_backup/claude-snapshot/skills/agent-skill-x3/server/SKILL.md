---
name: server_skills
description: 服务器开发技能索引 - 派生 worktree（建/列/删 + tmux + env init + MakeLink）、tmux session（任意目录起 code/run 布局）、Git 提交（JIRA X3NEW-xxxxx 单号关联 + #comment/#time）、JIRA 远程通信（issue/search/comment/worklog/sprint）、x2→x3 服务端迁移、logcli 日志查询、beta 错误/异常汇总导出、C#/Go 代码审查、casesuits 集成测试用例编写、mod 标签提取生成模块文档、线上(gold)服务器热更全流程。触发场景：开 fa 分支、派生工作区、起 tmux、提交代码、push 代码、JIRA 单号查询、迁 x2 模块、查日志、beta 报错汇总、code review、写测试用例、mod 标签、提取模块文档、热更 master 配置到线上、线上热更、gold 热更、ReloadGameServer。
alwaysApply: false
ignore: true
---

# 服务器开发技能索引 (Server Skills)

## 🌿 Git 工作流

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [x3-svr-worktree](x3-svr-worktree/SKILL.md) | 派生 worktree 全流程：创建（含 tmux + 环境初始化 `local_conf.ini` + `MakeLink.py`）、列清单、回收销毁 | 开 fa 分支、建 worktree、列 worktree、删 worktree |
| [svr-tmux](svr-tmux/SKILL.md) | 针对任意目录新建 tmux session（code 三 pane + run 2x2 布局），已存在则保留现场 | 起 tmux、给某目录建 session |
| [x3-svr-commit](x3-svr-commit/SKILL.md) | 智能生成 Git 提交信息，从分支提取 `X3NEW-xxxxx` 自动关联 JIRA 单 + 子单服务器映射 + 推送 | 提交代码、生成 commit 信息、git commit、push |

## 🔗 JIRA 通信

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [jira-communication](jira-communication/SKILL.md) | JIRA REST API 工具集：issue 查询/创建、JQL 搜索、comment、worklog、sprint、transition、attachment、user/fields | JIRA 单号查询、JQL 搜索、添加评论/工时、状态流转、x3-svr-commit 依赖 |

## 🛠️ 代码与测试

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [x3-svr-x2migrate](x3-svr-x2migrate/SKILL.md) | x2(Go) → x3(C# .NET 8.0) 服务端模块迁移 playbook：DataModel/proto 1:1 字段对齐、`IPersistentEntity` 落地、全服 KV / GlobalValueMgr 落地、脏集合+Flush、Meta partial 拆分等 | 迁结构、迁 mgr、迁 DataModel、迁 x2 服务端、把 playerdom/xxx 迁过来、GlobalValueMgr 落地 |
| [x3-code-review](x3-code-review/SKILL.md) | 审查 x3 服务器代码（C# .NET 8.0 主体 + Go gate）：发奖规范与幂等落库、热更兼容、合服与生命周期、并发安全、性能、内存泄漏、代码规范，强制两轮反馈 | code review、审代码、检查发奖、并发检查、性能 review |
| [x3-casesuits-writing](x3-casesuits-writing/SKILL.md) | x3 集成测试用例编写（client/casesuits/ 下 yml）：send/wait 指令、newrobot、GM 指令表 | 写测试用例、casesuits、yml 测试、集成测试、测试机器人 |
| [x3-mod-doc-extract](x3-mod-doc-extract/SKILL.md) | 从 Go/Proto 源码按 `// mod:模块名` 标签提取注释与关联代码，生成按模块组织的 Markdown 文档，辅助 x2 迁移与模块理解 | mod 标签、标签提取、模块文档、desctool、spec、stspec、提取注释、生成文档、mod 文档 |

## 🔥 热更与发布

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [x3-svr-hotfix](x3-svr-hotfix/SKILL.md) | X3 线上(gold)服务器热更全流程：改动范围确认 → 冻结 master 镜像构建(与 deploy 共用记录,收尾自动恢复) → kadmin 释放产物 → 取 md5 → igame ReloadGameServer(单服试水→全服) → Loki 日志逐项验证 → Google Sheets 登记 + 钉钉群结果通知,工具层门禁强制顺序,含回滚/定向热更与隐患清单 | 热更 master 配置到线上、线上热更、热更 xx 服、gold/beta 热更、ReloadGameServer、释放热更文件、灰度/试水热更、热更没生效/核热更结果、热更回滚、Center/Map 热更 |
| [x3-svr-deploy](x3-svr-deploy/SKILL.md) | X3 **版本发布**的停服部署通道：`run` 一条命令走完 iGame 维护单(自动分批 → 提交 → 只读盯盘 → Loki 逐 service 验活),X3 六步 round 跨维护单门禁,dev/beta/gold 三套,写操作默认 dry-run。**dev/beta/gold 均可发单(gold 2026-10-15 解封,未经 beta 六步彩排),也可网页发单后 round attach 只做门禁与验活**；部署 master 前冻结 kadmin 镜像构建（关自动触发 → 等在途构建 → 确认成功），部署完成自动恢复；闭环：部署前逐 MR 分析需停服 / 可热更 → 部署前钉钉通知 → 部署后 5/15/30 分钟监控（error 基线对比 + 放服后登录）→ 结果通知 | 六步自动部署、一键发版、自动推进、切导量、恢复导量、部署登记 Google Sheets、部署复盘、有没有漏部署 / 没起来(audit)、部署前分析、哪些能热更哪些要停服、部署通知、部署后监控、冻结构建、关闭 master 自动构建、发版部署、停服部署、挂维护部署、igame 发起部署、走维护窗口、开维护单、放服、改预计放服时间、查维护进度、部署进度 |

## 🔍 日志与诊断

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [x3-logcli](x3-logcli/SKILL.md) | 通过逐步引导构建 `logcli query` 命令查询 x3 服务器日志，AI 自主构造查询并解读结果 | 查日志、日志查询、logcli、查 log |
| [x3-beta-err](x3-beta-err/SKILL.md) | 拉取 beta 近 N 天全模块 error+warn 日志，去重整理后输出 `err.txt`（单行错误）+ `exception.txt`（C# 异常栈聚类） | beta error、beta 报错汇总、beta 异常、导出 beta 错误日志 |

---

## 📌 安装说明

把 `server/` 下所有技能软链到用户目录，让任意项目都能用：

```bash
# 将 <path-to-server> 替换为本仓库 server 目录的实际绝对路径
for skill in <path-to-server>/*/; do
  name=$(basename "$skill")
  ln -sfn "$skill" ~/.claude/skills/"$name"
done
```

当前推荐绝对路径：`/home/gaoyadong/Prc/x3/agent_skill/server`

## 🔗 其他推荐技能（需单独安装）

以下技能不在 `server/` 目录下，需要独立安装到 `~/.claude/skills/`。

| 技能 | 说明 | 安装方式 |
|------|------|----------|
| [ai-to-sql](https://git.tap4fun.com/skills/bi/datain-ai-to-sql) | Datain 数据平台自然语言生成 Trino SQL，覆盖玩家明细日志取数场景 | `npx skills add git@git.tap4fun.com:skills/bi/datain-ai-to-sql.git --skill 'ai-to-sql'`，然后软链接到 Claude Code：`ln -s ~/.agents/skills/ai-to-sql ~/.claude/skills/ai-to-sql` |
| [compound-engineering](https://github.com/EveryInc/compound-engineering-plugin) | 社区工程效率插件集 — 代码审查、PR 描述生成、计划制定、调试、前端设计等 | `git clone https://github.com/EveryInc/compound-engineering-plugin ~/.claude/skills/compound-engineering` |

---

**技能总数**：11 个（server 目录内）+ 2 个推荐外部技能
