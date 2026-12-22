#!/usr/bin/env python3
"""
Result Writer — 将 AgentResult 写入 result.md 文件。

DEPRECATED: 已被 result_collector.py 的 ResultCollector 替代。
ResultCollector 从 NDJSON 事件流实时采集 LLM 推理过程（thinking/text/tool_use/tool_result），
生成包含完整推理日志的 result.md，替代本模块的机械式摘要。

本模块仅作为兜底保留：当 ResultCollector 未采集到数据时（非 worker 角色或无事件），
orchestrator._handle_task_result 会 fallback 到此函数。
"""

import json
from typing import TYPE_CHECKING

from io_utils import write_text_atomic

if TYPE_CHECKING:
    from agent_runner import AgentResult


def write_result_md(result: "AgentResult", output_path: str) -> None:
    """将 AgentResult 写入 result.md 文件。"""
    lines = [
        "# 任务 {} 执行结果".format(result.task_id),
        "",
        "## 执行摘要",
        "",
        "状态: {}".format(result.status),
        "耗时: {:.1f}s".format(result.duration_seconds),
        "Turns: {}".format(result.num_turns),
        "工具调用: {} 次".format(len(result.tool_uses)),
        "费用: ${:.4f}".format(result.total_cost_usd),
        "",
    ]

    if result.timeout_type:
        lines.extend([
            "超时类型: {}".format(result.timeout_type),
            "",
        ])

    if result.error:
        lines.extend([
            "## 错误",
            "",
            result.error,
            "",
        ])

    if result.stderr_output:
        lines.extend([
            "## Stderr 输出",
            "",
            "```",
            result.stderr_output[:2000],
            "```",
            "",
        ])

    if result.output_text:
        lines.extend([
            "## Agent 输出",
            "",
            result.output_text[:5000],
            "",
        ])

    if result.tool_uses:
        lines.extend([
            "## 工具调用记录",
            "",
        ])
        for i, tool in enumerate(result.tool_uses[:50], 1):
            input_str = json.dumps(tool.get("input", {}), ensure_ascii=False)
            if len(input_str) > 100:
                input_str = input_str[:100] + "..."
            lines.append("{}. **{}**: {}".format(i, tool.get("name", "?"), input_str))
        lines.append("")

    lines.extend([
        "## 执行元信息",
        "",
        "- Session ID: {}".format(result.session_id or "N/A"),
        "- 耗时: {:.1f}s".format(result.duration_seconds),
        "- 工具调用次数: {}".format(len(result.tool_uses)),
    ])

    write_text_atomic(output_path, "\n".join(lines))
