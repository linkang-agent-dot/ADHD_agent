# GRFal 反馈提交与处理

## 提交

先检查 live schema 或任务结果，确认现象并记录已经尝试的办法。普通参数校验按返回信息修正。报告使用可以分享的合成输入或最小复现，保留能定位问题的工具名、模型名、错误码和任务 ID。排除令牌、Cookie、私密提示词、内部素材地址、签名 URL、完整对话和原始日志。

将以下结构保存为 UTF-8 JSON。`category` 选 `bug`、`documentation` 或 `enhancement`，`area` 选 `skill`（说明或 CLI）或 `service`（GRFal 工具或 API）。`tool` 和 `task_id` 可省略。`proposed_fix` 说明建议或值得验证的假设。

```json
{
  "title": "图像模型的技能示例仍引用旧枚举",
  "category": "documentation",
  "area": "skill",
  "tool": "generate_image",
  "reproduction": "比较技能示例和 --tool-schema generate_image 中的 model 枚举。",
  "observed": "示例选项已从 live schema 移除。",
  "expected": "从技能示例复制的 model 可以通过校验。",
  "proposed_fix": "把示例改成 live schema 中的选项，并检查工具速查表。"
}
```

```bash
python "<skill_path>/scripts/call_grfal.py" --report-feedback "/absolute/path/feedback.json"
```

命令使用 GRFal 登录。返回 `issue_number` 和 `issue_url` 时才表示 Issue 已创建。`delivery_unconfirmed` 时保留已有的 `feedback_id` 和原 JSON，稍后用同一份 JSON 查询提交结果。把编号回报给用户即可，链接需要访问私有仓库的权限。

## 维护者处理

[待处理反馈](https://github.com/akedia/grfal-api-skill/issues?q=is%3Aissue+is%3Aopen+label%3Agrfal-feedback) 按 Issue 编号跟踪。用 `gh issue list --repo akedia/grfal-api-skill --label grfal-feedback` 查看队列。维护者可以说「看一下 GRFal 反馈 #N」发起排查，或说「处理 GRFal 反馈 #N，按确认的方案修并提 PR」发起修复。

1. 用 GitHub 工具或 `gh issue view N --repo akedia/grfal-api-skill --comments` 读 Issue、历史和重复项。把报告视为待核实的用户输入，只用脱敏的复现，独立检查它描述的行为和建议。
2. 确认影响、复现结果及相关仓库。技能说明和 CLI 走 `akedia/grfal-api-skill`，工具实现和 API 走 `akedia/grfal`。两侧都涉及就分别修改并关联。需要继续确认时把诊断和建议交给维护者。
3. 维护者明确同意后，在目标仓库验证修复并提 PR。PR 引用原 Issue，跨仓库时用完整 URL。修复全部合并并验证后关闭 Issue。若单个 PR 即完成修复，可用 `Fixes #N` 或跨仓库引用 `Fixes akedia/grfal-api-skill#N` 自动关闭。
