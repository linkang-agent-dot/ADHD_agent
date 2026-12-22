r"""批量建 x3-media 任务 json（主 agent 用；生成仍由 media-worker 执行）。

用法：python x3_media_task.py <spec.json>
spec.json = [{"tool": "...", "tool_params": {...}, "output_dir": "...", "output_filename": "...",
              "user_prompt": "...", "postprocess": "...(可选)"}, ...]
每条生成一个 task_id（yyyyMMdd-HHmmss-xxxx），写进 ~/.claude/skills/x3-media/state/tasks/（☠不是 .agents 那份），打印 task_id。
notes 自动带上：临时文件放 scratchpad\<task_id>\、提交后写 _grfal_task_id、绝不重复提交、未完成交回 pending_poll。

为什么（2026-11-10）：会话里反复手写 task json，Bash 下内联 python 写 Windows 路径会被反斜杠转义坏掉；统一成脚本＋spec 文件。
"""
import datetime
import json
import os
import secrets
import sys
import time

TASKS = os.path.expanduser("~/.claude/skills/x3-media/state/tasks/")


def main():
    specs = json.load(open(sys.argv[1], encoding="utf-8"))
    for s in specs:
        tid = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
        time.sleep(1.1)
        tp = dict(s["tool_params"])
        prompt = tp.get("prompt") or tp.get("text") or ""
        task = {
            "schema_version": 1, "task_id": tid, "status": "pending", "type": "general",
            "user_prompt": s.get("user_prompt", ""), "goal": s.get("goal", s.get("user_prompt", "")),
            "params": {
                "tool": s["tool"], "model": tp.get("model", ""), "prompt": prompt, "tool_params": tp,
                "output_dir": s["output_dir"], "output_filename": s["output_filename"],
                "postprocess": s.get("postprocess", "只保存 GRFal 原生返回文件，不裁不改速不合成。"),
                "notes": (f"仅一次 {s['tool']} 原子调用。临时文件放 scratchpad\\{tid}\\ 子目录，禁止固定文件名；"
                          "提交前打印参数前120字核对。提交后立刻把完整 grfal task_id 写进 params._grfal_task_id，"
                          "绝不重复提交；未完成就交回 TASK_DONE <id> pending_poll <grfal_task_id>。"),
            },
            "started_at": None, "finished_at": None,
            "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
            "error": None, "retry_count": 0, "created_by": "main-agent",
        }
        os.makedirs(s["output_dir"], exist_ok=True)
        json.dump(task, open(TASKS + tid + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(tid, s["output_filename"])


if __name__ == "__main__":
    main()
