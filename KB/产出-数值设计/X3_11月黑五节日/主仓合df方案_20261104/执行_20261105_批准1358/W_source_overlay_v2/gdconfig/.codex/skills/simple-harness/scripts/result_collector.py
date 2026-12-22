#!/usr/bin/env python3
"""
ResultCollector — 从 NDJSON 事件流实时采集 LLM 推理过程，生成 result.md。

替代 result_writer.py 的机械式摘要，保留 worker 的完整 thinking 和 text 输出，
工具调用的 input 截断保留，tool_result 截断到 200 字。

挂载点: AgentRunner._process_event 中调用 collector.process_event(event)。
Worker 完成后调用 collector.flush(output_path) 写入 result.md。
"""

import json
import logging
import os
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

MAX_PENDING_TOOL_USES = 200


@dataclass
class _TurnData:
    """单个 Turn 的采集数据。"""
    thinking: str = ""
    text: str = ""
    tools: List[dict] = field(default_factory=list)


class ResultCollector:
    """从 NDJSON 聚合事件流实时采集 LLM 推理过程。

    处理两种聚合事件:
    - type=assistant: 含 thinking/text/tool_use content blocks
    - type=user: 含 tool_result content blocks（匹配到对应 tool_use）

    Turn 边界: 每次遇到包含 thinking block 的 assistant 事件时开启新 Turn。
    """

    def __init__(
        self,
        tool_result_max_chars: int = 200,
        tool_input_max_chars: int = 300,
        max_pending_tool_uses: int = MAX_PENDING_TOOL_USES,
        result_thinking_per_turn_chars: int = 2000,
        mission_dir: Optional[str] = None,
        task_name: Optional[str] = None,
    ):
        self._turns: List[_TurnData] = []
        self._current_turn: Optional[_TurnData] = None
        self._tool_result_max = tool_result_max_chars
        self._tool_input_max = tool_input_max_chars
        self._max_pending = max_pending_tool_uses
        self._thinking_per_turn_chars = result_thinking_per_turn_chars
        self._mission_dir = mission_dir
        self._task_name = task_name
        self._pending_tool_uses: "OrderedDict[str, dict]" = OrderedDict()
        self._evict_count: int = 0
        self._thinking_turn_index: int = 0

    @property
    def turn_count(self) -> int:
        count = len(self._turns)
        if self._current_turn is not None and self._current_turn not in self._turns:
            count += 1
        return count

    def process_event(self, event: dict) -> None:
        """处理单个聚合事件（assistant 或 user）。"""
        etype = event.get("type")

        if etype == "assistant":
            self._process_assistant(event)
        elif etype == "user":
            self._process_user(event)

    def _process_assistant(self, event: dict) -> None:
        content = event.get("message", {}).get("content", [])
        if not isinstance(content, list):
            return

        has_thinking = any(
            isinstance(b, dict) and b.get("type") == "thinking"
            for b in content
        )
        if has_thinking:
            self._start_new_turn()

        if self._current_turn is None:
            self._start_new_turn()

        for block in content:
            if not isinstance(block, dict):
                continue
            btype = block.get("type")
            if btype == "thinking":
                thinking_text = block.get("thinking", "")
                if thinking_text:
                    if len(thinking_text) > self._thinking_per_turn_chars:
                        half = max(1, (self._thinking_per_turn_chars - 50) // 2)
                        truncated_count = len(thinking_text) - 2 * half
                        self._thinking_turn_index += 1
                        self._write_thinking_full(self._thinking_turn_index, thinking_text)
                        thinking_text = (
                            thinking_text[:half]
                            + "\n[... thinking 截断 {} 字 ...]\n".format(truncated_count)
                            + thinking_text[-half:]
                        )
                    if self._current_turn.thinking:
                        self._current_turn.thinking += "\n"
                    self._current_turn.thinking += thinking_text
            elif btype == "text":
                text = block.get("text", "")
                if text:
                    if self._current_turn.text:
                        self._current_turn.text += "\n"
                    self._current_turn.text += text
            elif btype == "tool_use":
                tool_id = block.get("id", "")
                raw_input = block.get("input", {})
                input_str = json.dumps(raw_input, ensure_ascii=False)
                if len(input_str) > self._tool_input_max:
                    input_str = input_str[:self._tool_input_max] + "..."
                # Evict oldest entry if at capacity
                if len(self._pending_tool_uses) >= self._max_pending:
                    oldest_id, oldest_info = self._pending_tool_uses.popitem(last=False)
                    self._evict_count += 1
                    logger.warning(
                        "[result_collector] _pending_tool_uses 已达上限 %d，驱逐最旧条目 tool_id=%s name=%s（第 %d 次驱逐）",
                        self._max_pending, oldest_id, oldest_info["name"], self._evict_count,
                    )
                    evicted_entry = {
                        "name": oldest_info["name"],
                        "input": oldest_info["input"],
                        "result": "（未匹配到 tool_result，可能因中断丢失）",
                    }
                    if self._current_turn is not None:
                        self._current_turn.tools.append(evicted_entry)
                    elif self._turns:
                        self._turns[-1].tools.append(evicted_entry)
                self._pending_tool_uses[tool_id] = {
                    "name": block.get("name", "unknown"),
                    "input": input_str,
                }
                if len(self._pending_tool_uses) % 50 == 0:
                    logger.info(
                        "[result_collector] _pending_tool_uses 当前条目数: %d",
                        len(self._pending_tool_uses),
                    )

    def _process_user(self, event: dict) -> None:
        content = event.get("message", {}).get("content", [])
        if not isinstance(content, list):
            return

        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") != "tool_result":
                continue

            tool_id = block.get("tool_use_id", "")
            result_content = block.get("content", "")

            if isinstance(result_content, list):
                text_parts = []
                for item in result_content:
                    if isinstance(item, dict) and item.get("type") == "text":
                        text_parts.append(item.get("text", ""))
                result_text = "\n".join(text_parts)
            elif isinstance(result_content, str):
                result_text = result_content
            else:
                result_text = str(result_content)

            if len(result_text) > self._tool_result_max:
                result_text = result_text[:self._tool_result_max] + "..."

            # R3 P-WORK-3.9: 保留 is_error 标志。Claude API tool_result block 可能携带
            # is_error=True 表示工具调用失败（文件不存在、命令出错等）。旧实现只取 content
            # 文本不传播 is_error，审计 agent 在 result.md 看到的"工具结果"无法区分成功/失败，
            # 例如 Write 失败被当成成功，提高 false-PASS 概率。
            is_error = bool(block.get("is_error", False))

            tool_info = self._pending_tool_uses.pop(tool_id, None)
            if tool_info:
                tool_entry = {
                    "name": tool_info["name"],
                    "input": tool_info["input"],
                    "result": result_text,
                    "is_error": is_error,
                }
                if self._current_turn is not None:
                    self._current_turn.tools.append(tool_entry)
                elif self._turns:
                    self._turns[-1].tools.append(tool_entry)

    def _write_thinking_full(self, turn_num: int, content: str) -> None:
        """将完整 thinking 内容追加写入 task 目录下的 thinking-full.md（供事后调试，不参与审计）。"""
        if not self._mission_dir or not self._task_name:
            return
        task_dir = os.path.join(self._mission_dir, self._task_name)
        try:
            os.makedirs(task_dir, exist_ok=True)
            thinking_path = os.path.join(task_dir, "thinking-full.md")
            with open(thinking_path, "a", encoding="utf-8") as f:
                f.write("## Turn {} (full thinking)\n\n".format(turn_num))
                f.write(content)
                f.write("\n\n")
        except OSError as e:
            logger.warning("[result_collector] 写入 thinking-full.md 失败: %s", e)

    def _start_new_turn(self) -> None:
        if self._current_turn is not None and self._current_turn not in self._turns:
            self._turns.append(self._current_turn)
        self._current_turn = _TurnData()

    def flush(self, output_path: str) -> None:
        """将采集的所有 turn 写入 result.md。"""
        if self._current_turn is not None and self._current_turn not in self._turns:
            self._turns.append(self._current_turn)
            self._current_turn = None

        # Drain any remaining pending tool uses that never received a tool_result
        if self._pending_tool_uses:
            unmatched_count = len(self._pending_tool_uses)
            logger.warning(
                "[result_collector] flush 时发现 %d 条未匹配的 tool_use，写入 result.md 并标记为丢失",
                unmatched_count,
            )
            target_turn = self._turns[-1] if self._turns else None
            while self._pending_tool_uses:
                orphan_id, orphan_info = self._pending_tool_uses.popitem(last=False)
                orphan_entry = {
                    "name": orphan_info["name"],
                    "input": orphan_info["input"],
                    "result": "（未匹配到 tool_result，可能因中断丢失）",
                }
                if target_turn is not None:
                    target_turn.tools.append(orphan_entry)
                else:
                    # No turn exists yet; create a placeholder turn
                    placeholder = _TurnData()
                    placeholder.tools.append(orphan_entry)
                    self._turns.append(placeholder)
                    target_turn = placeholder

        # R3 P-WORK-3.3: 若 output_path 形如 "/result.md" 或 "C:\\result.md"，
        # dirname 返回 "/" 或 "C:\\"，os.makedirs 可能在受限环境抛 PermissionError。
        # 用 abspath 后再判断是否为根目录，根目录跳过 makedirs。
        parent = os.path.dirname(os.path.abspath(output_path))
        if parent and parent != os.path.abspath(os.sep):
            os.makedirs(parent, exist_ok=True)
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                if not self._turns:
                    f.write("（无采集到的推理过程）\n")
                    return

                for i, turn in enumerate(self._turns, 1):
                    f.write("## Turn {}\n\n".format(i))

                    if turn.thinking:
                        f.write("### Thinking\n\n")
                        f.write(turn.thinking)
                        f.write("\n\n")

                    if turn.text:
                        f.write("### Output\n\n")
                        f.write(turn.text)
                        f.write("\n\n")

                    for tool in turn.tools:
                        f.write("### Tool: {}\n\n".format(tool["name"]))
                        f.write("input: {}\n\n".format(tool["input"]))
                        # R3 P-WORK-3.9: is_error=True 时显式标注 [ERROR]，让审计 agent
                        # 能区分工具调用成功/失败，避免把 Write 失败当作成功放过。
                        if tool.get("is_error"):
                            f.write("result: [ERROR] {}\n\n".format(tool["result"]))
                        else:
                            f.write("result: {}\n\n".format(tool["result"]))
        except OSError as e:
            import sys
            sys.stderr.write("[result_collector] flush 写入失败，结果未保存: {}\n".format(e))

    def reset(self) -> None:
        """清空所有采集数据，用于新一轮执行。"""
        self._turns.clear()
        self._current_turn = None
        self._pending_tool_uses.clear()
