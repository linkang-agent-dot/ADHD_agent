#!/usr/bin/env python3
"""
可视化 demo: 在 wt 窗口中启动 monitor + 多个模拟 agent tab，
你可以亲眼看到 monitor 实时显示每个 agent 的进度、状态变化。

运行方式:
  cd .claude/skills/simple-harness
  python tests/demo_monitor_live.py

整个 demo 约 30 秒，全程可见:
  1. 弹出 wt 命名窗口，第一个 tab 是 monitor (--follow)
  2. 3 个 agent tab 依次加入同一窗口
  3. monitor 实时刷新: PENDING → RUNNING (heartbeat 进度) → 完成
  4. agent tab 完成后自动关闭
  5. monitor 显示 [closed] + AUDIT_PASS / FAILED
  6. monitor 检测到 all_done 后 10 秒自动退出
"""

import json
import os
import shutil
import subprocess
import sys
import textwrap
import time

SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
sys.path.insert(0, SCRIPTS_DIR)


def main():
    wt_path = shutil.which("wt")
    if not wt_path:
        print("[ERROR] wt.exe not found. Need Windows Terminal.")
        sys.exit(1)

    import tempfile
    base = tempfile.mkdtemp(prefix="sh_demo_")
    md = os.path.join(base, ".simple-harness")
    tasks_dir = os.path.join(md, "tasks")

    task_ids = ["analyze", "generate", "validate"]
    for tid in task_ids:
        os.makedirs(os.path.join(tasks_dir, tid), exist_ok=True)

    # 初始 mission.json: 全部 PENDING
    mission = {
        "phase": "EXECUTING",
        "tasks": [
            {"id": "analyze", "name": "Analyze Config Tables", "status": "PENDING"},
            {"id": "generate", "name": "Generate Validation", "status": "PENDING"},
            {"id": "validate", "name": "Run Validation", "status": "PENDING"},
        ],
    }
    mission_json = os.path.join(md, "mission.json")
    with open(mission_json, "w", encoding="utf-8") as f:
        json.dump(mission, f, ensure_ascii=False, indent=2)

    wt_window = "sh-demo-live"
    monitor_script = os.path.join(SCRIPTS_DIR, "monitor.py")

    # ---- Step 1: 启动 monitor tab ----
    print("=" * 60)
    print("  Simple-Harness Monitor Demo")
    print("  会弹出一个 Windows Terminal 窗口，请观察 monitor 面板")
    print("=" * 60)
    print()

    monitor_cmd = [sys.executable, monitor_script, "--mission-dir", md, "--follow", "--interval", "1"]
    wt_cmd = [wt_path, "-w", wt_window, "--title", "Monitor", "--"] + monitor_cmd
    subprocess.Popen(wt_cmd)
    time.sleep(2)
    print("[1/6] Monitor 窗口已启动 (window: {})".format(wt_window))

    # ---- Step 2: 逐个启动 agent tab (用假 CLI 模拟) ----
    agent_window_script = os.path.join(SCRIPTS_DIR, "agent_window.py")

    agent_configs = [
        {
            "id": "analyze",
            "delay": 0.8,
            "events": [
                _ev_text("正在分析 CItemCfg 表结构..."),
                _ev_tool("Read", "CItemCfg.tsv"),
                _ev_text("发现 42 个字段, 分析业务引用..."),
                _ev_tool("Grep", "item_type"),
                _ev_tool("Read", "CMonsterCfg.tsv"),
                _ev_text("分析完成, 输出文档中..."),
                _ev_tool("Write", "output/CItemCfg.md"),
                _ev_result("sess-analyze", 0.12),
            ],
            "exit_code": 0,
        },
        {
            "id": "generate",
            "delay": 1.0,
            "events": [
                _ev_text("读取配置表结构..."),
                _ev_tool("Read", "AI_Context_Schema.json"),
                _ev_text("生成校验脚本..."),
                _ev_tool("Write", "check_CItemCfg.py"),
                _ev_tool("Write", "check_CMonsterCfg.py"),
                _ev_result("sess-generate", 0.08),
            ],
            "exit_code": 0,
        },
        {
            "id": "validate",
            "delay": 1.2,
            "events": [
                _ev_text("执行校验脚本..."),
                _ev_tool("Bash", "python check_CItemCfg.py"),
                _ev_text("CItemCfg 校验通过, 继续..."),
                _ev_tool("Bash", "python check_CMonsterCfg.py"),
                _ev_text("发现 2 个警告!"),
                _ev_result("sess-validate", 0.05),
            ],
            "exit_code": 0,
        },
    ]

    fake_scripts = []
    for cfg in agent_configs:
        fake_path = os.path.join(base, "fake_{}.py".format(cfg["id"]))
        _write_fake_cli(fake_path, cfg["events"], cfg["delay"], cfg["exit_code"])
        fake_scripts.append(fake_path)

    # 逐个启动 agent tab，每个间隔 2 秒让用户看到 PENDING → RUNNING 变化
    for i, cfg in enumerate(agent_configs):
        tid = cfg["id"]

        # 更新 mission.json: 当前任务 → RUNNING
        mission["tasks"][i]["status"] = "RUNNING"
        with open(mission_json, "w", encoding="utf-8") as f:
            json.dump(mission, f, ensure_ascii=False, indent=2)

        task_dir = os.path.join(tasks_dir, tid)
        prompt_file = os.path.join(task_dir, "prompt.md")
        with open(prompt_file, "w", encoding="utf-8") as f:
            f.write("Demo task: {}".format(tid))

        cmd = json.dumps([sys.executable, fake_scripts[i]])
        window_cmd = [
            sys.executable, agent_window_script,
            "--task-id", tid,
            "--cmd", cmd,
            "--work-dir", base,
            "--ndjson-path", os.path.join(task_dir, "transcript.ndjson"),
            "--stderr-path", os.path.join(task_dir, "window_stderr.log"),
            "--sentinel-path", os.path.join(task_dir, "window_exit.json"),
            "--prompt-file", prompt_file,
            "--window-title", "Agent: {}".format(tid),
        ]

        wt_tab_cmd = [wt_path, "-w", wt_window, "new-tab", "--title", "Agent:{}".format(tid), "--"] + window_cmd
        subprocess.Popen(wt_tab_cmd)
        print("[{}/6] Agent tab '{}' 已加入窗口".format(i + 2, tid))

        # 模拟 AgentRunner 写 heartbeat（跟真实流程一样）
        _simulate_heartbeat_updates(task_dir, tid, cfg["events"], cfg["delay"])

        time.sleep(1)

    # ---- Step 3: 等所有 agent 完成 ----
    print("[5/6] 等待所有 agent 完成...")
    for cfg in agent_configs:
        tid = cfg["id"]
        sentinel_path = os.path.join(tasks_dir, tid, "window_exit.json")
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if os.path.isfile(sentinel_path):
                break
            time.sleep(0.5)

    time.sleep(1)

    # ---- Step 4: 更新 mission.json 为最终状态 ----
    final_statuses = ["AUDIT_PASS", "AUDIT_PASS", "FAILED"]
    for i, status in enumerate(final_statuses):
        mission["tasks"][i]["status"] = status
    with open(mission_json, "w", encoding="utf-8") as f:
        json.dump(mission, f, ensure_ascii=False, indent=2)

    print("[6/6] Mission 状态已更新 → AUDIT_PASS / FAILED")
    print()
    print("  请观察 monitor 窗口:")
    print("    - 每个 agent 的 Turn、Elapsed、Last Tool")
    print("    - [closed] 标记表示 tab 已自动关闭")
    print("    - AUDIT_PASS / FAILED 最终状态")
    print("    - monitor 会在 10 秒后自动退出")
    print()
    print("  临时目录: {}".format(base))


def _simulate_heartbeat_updates(task_dir, task_id, events, delay):
    """在后台线程中模拟 AgentRunner 写 heartbeat.json。"""
    import threading

    def _writer():
        hb_path = os.path.join(task_dir, "heartbeat.json")
        turn = 0
        tool_count = 0
        last_tool = "-"
        start = time.monotonic()

        for ev_str in events:
            time.sleep(delay * 0.8)
            ev = json.loads(ev_str)
            turn += 1

            msg = ev.get("message", {})
            content = msg.get("content", [])
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    tool_count += 1
                    name = block.get("name", "?")
                    inp = block.get("input", {})
                    first_val = next(iter(inp.values()), "") if isinstance(inp, dict) else ""
                    last_tool = '{}("{}")'.format(name, str(first_val)[:40])

            hb = {
                "task_id": task_id,
                "turn": turn,
                "tool_count": tool_count,
                "last_tool": last_tool,
                "elapsed_sec": round(time.monotonic() - start, 1),
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+00:00"),
            }
            try:
                tmp = hb_path + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(hb, f, ensure_ascii=False)
                os.replace(tmp, hb_path)
            except OSError:
                pass

    t = threading.Thread(target=_writer, daemon=True)
    t.start()


def _ev_text(text):
    return json.dumps({"type": "assistant", "message": {
        "content": [{"type": "text", "text": text}]}})


def _ev_tool(name, arg):
    if isinstance(arg, str):
        inp = {"file_path": arg} if name in ("Read", "Write", "Edit") else \
              {"pattern": arg} if name in ("Grep", "Glob") else \
              {"command": arg}
    else:
        inp = arg
    return json.dumps({"type": "assistant", "message": {
        "content": [{"type": "tool_use", "name": name, "input": inp}]}})


def _ev_result(session_id="sess-1", cost=0.05):
    return json.dumps({"type": "result", "subtype": "success",
                        "is_error": False, "session_id": session_id,
                        "total_cost_usd": cost})


def _write_fake_cli(path, event_lines, delay, exit_code):
    data_path = path + ".data.json"
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump({
            "stdout_lines": event_lines,
            "exit_code": exit_code,
            "delay": delay,
        }, f, ensure_ascii=False)

    script = textwrap.dedent("""\
        import json, sys, time, os
        data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 os.path.basename(__file__) + ".data.json")
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for line in data["stdout_lines"]:
            sys.stdout.write(line + chr(10))
            sys.stdout.flush()
            time.sleep(data["delay"])
        sys.exit(data["exit_code"])
    """)
    with open(path, "w", encoding="utf-8") as f:
        f.write(script)


if __name__ == "__main__":
    main()
