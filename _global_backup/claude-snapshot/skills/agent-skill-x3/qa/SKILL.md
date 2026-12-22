---
name: qa_skills
description: 测试与项目管理技能索引 - 功能测试、性能测试、项目管理、版本规划、Bug追踪、测试用例生成。触发场景：测试用例、Bug追踪、项目计划、版本排期、Jira操作。
alwaysApply: false
ignore: true
---

# 测试与项目管理技能索引 (QA Skills)

## 🧪 测试技能

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [slg-qa-testing](slg-qa-testing/SKILL.md) | SLG游戏测试 - 功能/性能/兼容性/自动化测试 | 编写测试用例、性能压测、自动化脚本、Bug追踪、测试报告、上线验收 |
| [slg-testcase-generator](slg-testcase-generator/SKILL.md) | SLG 测试用例生成 V22 **双模式** - 有 PRD 出黑盒 6 列表（→ Google Sheets）／按分支 diff 出灰盒 `cases.yaml`（44 张判据卡 + 三维覆盖门禁 + 喂 airtest/casesuits） | 写测试用例、批量生成用例、按分支出用例、灰盒、基于代码测、PRD 分析、填变更记录 |
| [qa-test-doc](qa-test-doc/SKILL.md) | QA 测试文档结构抽取 - 从设计稿生成测试点/用例 | 生成测试点、把设计文档转成 QA 用例、format qa tab |
| [x3-testcase-run](x3-testcase-run/SKILL.md) | **测试点 → 自动化跑测 → 覆盖矩阵**：拿到 QA 测试点后，airtest 为主、casesuits 为辅拆成用例并跑测，结果按测试点写回计划文件 `plans/<feature>.yml`，生成矩阵页 | 跑这份测试点、测试计划自动化、测试点拆用例、哪些点能自动化、覆盖矩阵、通过了多少、mark 结果、生成矩阵页、FS_xxx 编号 |

## 🐛 Bug 管理

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [jira-bug-fix-workflow](jira-bug-fix-workflow/SKILL.md) | **Jira Bug修复工作流（强制）** - 修完bug后自动添加评论、标记完成、规范commit | 通过Jira链接修bug、解决Jira工单、fix Jira issue |
| [jira-bug-creator](jira-bug-creator/SKILL.md) | Jira Bug提交 - 自动创建/分析Bug | 提Jira、创建Bug、Bug报告、Jira工单 |
| [jira-integration](jira-integration/SKILL.md) | Jira集成 - 查询/更新/评论/Sprint管理 | Jira查询、JQL搜索、工单管理、Sprint操作 |
| [beta-gm-helper](beta-gm-helper/SKILL.md) | Beta GM助手 - GM指令查询与使用 | GM指令、游戏后台操作、GM命令 |
| [x2-jenkins-builder](x2-jenkins-builder/SKILL.md) | X2 Jenkins 打包 - 双打包机、A3/老包路由、导配置、watch 监听 | 打包、Jenkins、正式包、测试包、DLC、A3、导配置 |

## 🔍 测试辅助

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [feature-owner-map](feature-owner-map/SKILL.md) | 功能负责人地图 - 查找功能对应的负责人 | 找负责人、功能Owner查询、@谁 |

## 🛠️ 平台工具

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [tgs-skill](tgs-skill/SKILL.md) | TGS平台操作 - 9微服务801接口（认证/支付/防沉迷/聊天/邮件/推送/DLC） | TGS、认证、支付、退款、防沉迷、聊天记录、禁言、发邮件、推送、DLC更新 |
| [x3-dlc-update](x3-dlc-update/SKILL.md) | X3 DLC 热更发布 SOP - 双分支 entrance 批量更新（master/dev_merge_mj 互刷防护）+ 钉钉通知 + 发布表回退log/Revision log | X3发dlc、dlc发布、gold发版、beta发dlc、批量改hotfix、entrance版本更新、回退log、Revision log |

## 📋 项目管理

| 技能 | 说明 | 触发场景 |
|------|------|----------|
| [slg-project-manager](slg-project-manager/SKILL.md) | SLG项目管理 - 版本规划/里程碑/风险控制 | 项目计划、版本排期、资源协调、进度跟踪、风险评估、OKR制定 |

---

**技能总数**: 11个
