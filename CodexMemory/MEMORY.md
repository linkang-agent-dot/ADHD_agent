# Codex Memory Index

> Codex 专属持久记忆，位于 `C:\ADHD_agent` Git 仓库中并随仓库定期同步。项目事实与业务知识仍以 CLAUDE.md 路由到的共享 KB 为真源；这里主要记录 Codex 的能力边界、工具恢复链、模型协作反馈和专属工作流。

## 高频教训（开工必看）
- [LESSONS 规则卡](errata/LESSONS.md) — 409 条 errata 蒸馏的高频踩坑清单，SessionStart hook 自动注入（`[CODEX_LESSONS]`）；再犯的坑在卡上计数 +1 不新建 errata，新坑第 2 次出现当场提炼进卡
- [RECIPES 成功配方卡](RECIPES.md) — 已定稿验证的固定结构路由，随 LESSONS 注入（`[CODEX_RECIPES]`）；派媒体/生成任务前先扫，定稿即回写
- [FIXLOG 基建修复台账](FIXLOG.md) — **撞到似曾相识的问题先查这里**：症状→根因→修复落点；GRFal 管线/handoff/errata/push 验证/worker 纪律的修复全在此登记，别重新发明

## 工具与运行时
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
