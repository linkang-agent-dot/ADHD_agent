---
name: skill_router
description: >
  技能路由索引 - 根据用户需求智能路由到对应岗位（策划/测试/程序/UX/服务器/客户端）的技能子索引。
  Use when: 用户请求涉及专业领域技能、需要查找可用 skill、或首次进入项目需要了解技能体系时。
  Keywords: skill、技能、找skill、有没有skill、怎么做、哪个skill、路由、索引。
alwaysApply: false
ignore: true
---

# 技能路由索引 (Skill Router)

本索引采用**分层路由**机制，根据用户需求自动定位到对应岗位的技能。

## 📂 技能子索引

> **加载规则**：根据用户需求判断分类后，**MANDATORY** 读取对应子索引的 SKILL.md。
> 一次只读一个子索引（避免 token 浪费），跨分类时先读主要的，按需再读第二个。

| 分类 | 索引路径 | 适用场景 |
|------|----------|----------|
| **通用工具** | [.cursor/skills/SKILL.md](.cursor/skills/SKILL.md) | git提交、commit message、创建skill、发布skill、MCP开发、画图、生图、做视频、抠图、超分、写SQL、Trino、数仓、Dashboard、看板、跨会话记忆搜索、Obsidian笔记、.docx/.pptx/.pdf/.xlsx文档处理、URL转Markdown、HTML部署到demo、Skill质量评估、Google Workspace、Apps Script/GAS脚本读取与写回、Confluence Wiki读写/CQL搜索、酒馆会员配置、白稿icon、复杂多步任务规划、MuMu模拟器集群管理、Android UI自动化、OCR点击 |
| **策划 (GD)** | [gd/SKILL.md](gd/SKILL.md) | 游戏策划、数值设计、系统设计、战斗设计、商业策划、用户研究、数据分析、配置刷表、GSheet同步、本地化、i18n、行为树引导、叙事设计、英雄技能Timeline、WeaponGame、iGame发邮件、版本指标回归、DataIn查询 |
| **测试/项目 (QA)** | [qa/SKILL.md](qa/SKILL.md) | 测试用例（含按分支 diff 出灰盒用例、判据卡、覆盖率门禁）、PRD 分析出用例、性能测试、项目管理、版本规划、Bug追踪、Jira操作、Jira查询、JQL搜索、工单管理、Sprint、提Jira、GM指令、Jenkins打包、TGS平台、功能负责人查询、X3发DLC、entrance版本更新 |
| **程序 (Programmer)** | [programmer/SKILL.md](programmer/SKILL.md) | Unity C#开发、C#代码审查、代码重构、Bug调试、设计文档、Git合并冲突、Worktree、并行子任务、熔炉建筑、视频UI适配、资源分类归档 |
| **UX设计** | [UX/SKILL.md](UX/SKILL.md) | UI/UX设计、用户体验、Figma界面生成、Figma导出、交互文档、Unity Prefab、本地化翻译、视频制作、Remotion、特效Prefab、Sprite换肤、Jira工单（UX）、任务排期、集智决策、玩家模拟 |
| **服务器 (Server)** | [server/SKILL.md](server/SKILL.md) | x3 服务端：派生 worktree（建/列/删 + tmux + env init + MakeLink）、tmux session（任意目录起 code/run 布局）、Git 提交（X3NEW-xxxxx 单号关联 + #comment/#time）、JIRA 远程通信（issue/search/comment/worklog/sprint）、x2→x3 服务端迁移、logcli 日志查询、beta 错误/异常汇总导出、C#/Go 代码审查、casesuits 集成测试用例编写、mod 标签提取生成模块文档、线上(gold)服务器热更全流程。触发场景：开 fa 分支、派生工作区、起 tmux、提交代码、push 代码、JIRA 单号查询、迁 x2 模块、查日志、beta 报错汇总、code review、写测试用例、mod 标签、提取模块文档、热更 master 配置到线上、线上热更、gold 热更、ReloadGameServer |
| **客户端 (Client)** | [client/SKILL.md](client/SKILL.md) | x3 Unity 客户端：UI 自动化测试（Airtest/Poco 写用例/跑用例/排障，AI 自主驱动 Unity 进退 Play Mode、建新号、发 GM、点界面、截图断言；含多人交互用例 —— 主角色 Unity UI + 副角色协议机器人 robotd/x3robot）、x2→x3 客户端迁移逻辑保真度审计（1:1 回读 x2 源，抓残缺/被改/搬错版本/拍平误伤四类语义漂移）。触发场景：写个测试用例、给 XX 界面写用例、跑一下用例、跑回归、用例挂了/失败了、自动化测试、airtest、poco、dump 控件树、产模板图、多人用例、机器人号、robotd、核对迁移过来的前端逻辑、1:1 核对 x2、迁错/迁漏/被改了、回 x2 看原实现、审这个迁移功能 |

---

## 🚀 使用方法

1. **判断通用 vs 专业**：工具类需求（Git、GSheet、媒体、文档格式）先查上方通用工具表
2. **判断岗位**：专业需求属于哪个岗位？→ 读对应子索引
3. **关键词匹配**：每个技能的"触发场景"列包含关键词，语义匹配即可，不需要精确命中
4. **多技能协作**：复杂任务可能需要组合多个 skill（如 brainstorming → system_design → config-sync-dispatcher）

## ⛔ NEVER

- **NEVER** 在索引中添加路径未验证的 skill（先确认 SKILL.md 文件存在）
- **NEVER** 直接修改 submodule / 脚本同步目录内的文件（下次同步覆盖）
- **NEVER** 将 pending_review/ 下的技能纳入正式索引（需先审核并移到对应岗位目录）

## 🔒 Submodule 管理的技能（只读，勿直接编辑）

| 路径 | 来源仓库 | 涉及技能 |
|------|---------|---------|
| `vendor/gws-cli` → `.cursor/skills/` | [googleworkspace/cli](https://github.com/googleworkspace/cli) | `gws-*`（13个）、`persona-*`（2个）、`recipe-*`（20个） |
| `UX/ui-ux-pro-max` | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | UI/UX设计智能（67样式+161色板） |
| `.cursor/skills/claude-mem` | [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) | mem-search、smart-explore、timeline-report |
| `.cursor/skills/obsidian-skills` | [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) | obsidian-markdown/bases/canvas/cli、defuddle |
| `vendor/datain-*` → `.cursor/skills/ai-to-sql` 等 | Tap4fun Datain（`sync-datain-skills.ps1`） | ai-to-sql、dashboard-skill |
| `vendor/grfal-api` → `.cursor/skills/grfal-api` | git@git.tap4fun.com:skills/grfal-api.git（子模块 + `sync-grfal-api-skill.ps1`） | GRFal API 基础库，被 x3-media 引用 |
| `.cursor/skills/dws` | git@git.tap4fun.com:skills/dingtalk-workspace.git（子模块直挂，无 sync；`update-dws-skill.ps1`） | 钉钉全产品 CLI（群机器人/Webhook/考勤/审批/日历/文档/钉盘/DING/日报/待办等） |

