# Codex Memory Index

## 默认做法
- 直接完成明确任务，汇报可验收结果。通用写作、网页、分析、图表优先直接完成，业务接口、项目口径与专用工具按需读取。用户明确指定技能时优先遵循。
- 2026-12-14 已停用本地 frontend-design、data-analysis、chart-visualization、docx、xlsx、pptx、pdf。保留业务技能和插件。备份在用户目录 .agents/disabled-skills。
- 旧项目、版本、临时状态及审批记录见 [完整历史索引](MEMORY_history_20261214.md)。按项目名和旧称检索，历史授权与状态不得直接当作当前授权或状态。
- [P2 与 X3 挖孔、钓鱼、老虎机活动评价和移植研究](../KB/产出-数据分析/P2_节日有效ARPC_20261214/P2移植X3完整研究_20261214.md) · [交互对照](../KB/产出-数据分析/P2_节日有效ARPC_20261214/P2-X3研究.html)
- 主索引只留可复用规则与入口。案例明细归项目 KB，临时执行记录归交接文件。

> Codex 专属持久记忆，位于 `C:\ADHD_agent` Git 仓库中并随仓库定期同步。项目事实与业务知识仍以 CLAUDE.md 路由到的共享 KB 为真源；这里主要记录 Codex 的能力边界、工具恢复链、模型协作反馈和专属工作流。
## 高频教训（开工必看）
- [高频教训](errata/LESSONS.md) · 新坑和再犯统一通过 scripts/errata_add.py 登记。
- [RECIPES 成功配方卡](RECIPES.md) — 已定稿验证的固定结构路由，随 LESSONS 注入（`[CODEX_RECIPES]`）；派媒体/生成任务前先扫，定稿即回写
- [FIXLOG 基建修复台账](FIXLOG.md) — **撞到似曾相识的问题先查这里**：症状→根因→修复落点；GRFal 管线/handoff/errata/push 验证/worker 纪律的修复全在此登记，别重新发明
## 工具与运行时
- [AWM按整体占用率调度](feedback_awm_utilization_policy.md) — 用户11-19：白天按占用率自行增减，午休/晚间优先；深夜空闲可拉满，不固定一台上限、不抢占他人任务，具体项目边界照旧。
- [共享主仓受控整合与精确还原](../KB/方法论/tools/X3受控整合与还原_步骤说明.md) — snapshot/三方plan/live与staged协议gate/owner保护/写前还原校验已过隔离fixture；真实Unity整合未执行。status条数相同仍须查文件SHA：11-04远航赛在1325项基线内继续改写，禁止旧备份覆盖新在途。
- [功能开发仅本人WT本地导表（用户11-03新规）](../KB/方法论/活动程序开发/X3功能开发本地导表_用户规则_20261103.md) — 不再触发/等待jolt或Jenkins；本人未开跑队列取消，已跑不动；报命令/WT/commit/exit/错误警告/日志，临时WT保留。
- [X3功能开发本地导表新口径](workflow_x3_feature_local_export.md) — 用户11-03要求功能开发只在自己的WT/临时目录跑ExportTable.py；不再触发或等待Jenkins，仅取消自己的未运行队列，回报命令/WT/commit/exit/警告/日志。
- **Leader 派送台**=`C:\ADHD_agent\CodexDispatch\README.md`：上下文出现 `[LEADER_DISPATCH]` 的指令来自用户授权的 Claude leader 窗口，要照办；进展和卡点用 `python C:\ADHD_agent\CodexDispatch\dispatch.py report --session <你的UUID> --status ... --msg ...` 回报（2026-10-30 建）
- [所有项目GUI开发与验收SOP](../KB/方法论/GUI开发与验收SOP.md) — 全局CLAUDE路由+gui-implementation-sop技能；Codex/Claude入口召回、布局写入与完成声明证据门禁；工具`KB/方法论/tools/gui_sop.py`，记录布局/绑定、源SHA、全部受影响页实机证据，不能拿编译或截图拼片代替验收。
- [三盘空间自动清理](../KB/方法论/三盘空间自动清理.md) — 2026-11-16用户授权C/D/E自动：CodexThreeDriveSpaceGuard每小时/登录时执行，C<10→20、D/E<15→30GiB；旧导表/固定缓存/真合入干净WT，ignored全备份核SHA；已结案父目录闲置7天无损归档并移除，后续任务写.cleanup-complete.json，不能只清子目录。旧两套WT任务停用，日常拆帧保留。报告=KB/_自动流水/磁盘清理/自动三盘；主仓Git/Library/还原备份不自动清，C盘大头需专项。历史见[X3_C盘清理决策](../KB/方法论/X3_C盘清理决策.md)。
- [Codex-personal 个人内容禁止进入公司 GRFal](feedback_codex_personal_never_grfal.md) — 普通 `codex` 默认 company/work；仅 `CODEX_HOME=~/.codex-personal` 判为 personal，并硬拒绝接口调用、上传、任务提交和间接 worker
- [Browser失败必须自行跑完恢复链](feedback_browser_self_recovery.md) — 单版本/单 selector 失败不等于能力不可用；完整版本检查→排障→实例发现→真实页面三证验证
- [HTML交付物完成后自动打开](feedback_auto_open_html_artifacts.md) — 本地 HTML 生成并验证通过后自动用默认浏览器打开
- [HTML交付默认可读字号下限](feedback_html_readability_floor.md) — 正文≥16px、有效说明≥14px；信息密时减列/折叠，不用小字硬塞
- [HTML图片预览先验源图完整性](feedback_html_image_preview_source_integrity.md) — 放大前同时检查来源、真实像素和构图；竖图单独适配，data URI 嵌入后验尺寸与哈希
- [大体积HTML禁用srcdoc包装](feedback_large_html_avoid_srcdoc_wrapper.md) — 高清 data URI 页面用普通独立 HTML；最终归档到 ADHD KB，并针对最终路径做浏览器渲染验收
- [组合命令退出码纪律](feedback_shell_composite_exitcode.md) — 探索性搜索 exit 1=零匹配非失败；rg/Select-String/check-ignore 家族；并行 jsonl 用 FileShare.ReadWrite
- [apply_patch 上下文纪律](feedback_apply_patch_context_discipline.md) — 改前必重读目标文件；多文件拆小补丁；单行长内容带整行上下文
- [BTW/sub-agent 持久化回主对话](workflow_subagent_btw_handoff.md) — 全部子线程按主对话建目录，用户判断与 checkpoint 增量落盘，SubagentStop 保存 final，主对话自动恢复未接管内容
## 需求理解
- [复刻需求先固定 ID 角色映射](feedback_clone_request_id_role_mapping.md) — 多个相邻 ID 同时出现时，先明确 source → target；unchanged，再开始查改，禁止让知识库历史替代当前需求语义
## 记忆架构
- [Codex独立记忆与Claude增量复核](reference_codex_memory_architecture.md) — Codex 专属经验独立存储；Claude memory 会话开工增量复核；项目事实继续共用 KB
- [Codex与Claude资产边界](reference_codex_claude_asset_boundary.md) — 哪些必须独立、哪些必须共用、哪些只同步模板不上传运行状态
## 同步状态
- [Claude memory 复核 checkpoint](CLAUDE_REVIEW_CHECKPOINT.md) — 每次会话开工检查 Claude memory 增量，按需吸收，不整库镜像
## 游戏活动监控维护
- 八款活动实机图库的接手入口：`C:\ADHD_agent\KB\产出-工具与可视化\游戏活动监控\_目录说明.md`；现役工程 `C:\Users\linkang\game-radar`，先读README。官网图按像素判断；官方栏目全覆盖与待核/失败审计过关后交付。
- [CPU异常：孤立Git find句柄泄漏](cpu_diagnosis_20261106.md) — 11-06三只find /找call_grfal.py运行18h、合计3254万句柄、约20% CPU且IO无进展；另有Python大量输出/孤立git审计需分开判，不杀全部Python。11-06已按授权结束3只find及报错循环Python49780、重复全表读取Python99804；原生总CPU复测15.1%，五PID均退出。
- [主机异常进程自动清理](../KB/方法论/主机异常进程自动清理.md) — HostRunawayProcessGuard已启用，每5分钟/登录时无弹窗运行；仅三种验证过的find/Python循环签名连续命中才杀，11项测试与计划任务首跑exit0；日志=ADHD_agent/HostProcessGuard/latest.json。
