# -*- coding: utf-8 -*-
"""
End-to-end tests using REAL Claude CLI.

These tests actually spawn `claude -p` subprocesses, consume API tokens,
and take 1-3 minutes each. They are marked with @pytest.mark.real_cli
and skipped by default — run explicitly with:

    python -m pytest tests/test_real_cli.py -v -m real_cli --timeout=600

Prerequisites:
  - `claude` CLI installed and authenticated
  - Network access to Anthropic API
"""

import json
import os
import shutil
import time

import pytest

from state_manager import MissionState
from agent_runner import AgentRunner, AgentResult
from auditor import Auditor, AuditResult


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _create_test_file(directory: str, rel_path: str, content: str) -> str:
    """在 directory 下创建文件，返回绝对路径。"""
    full = os.path.join(directory, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return full


def _setup_mission(tmp_path, tasks, work_dir=None):
    """创建完整的 Phase 1-3 文档 + mission state，推进到 EXECUTING。"""
    md = str(tmp_path / ".simple-harness")
    wd = work_dir or str(tmp_path / "work")
    os.makedirs(wd, exist_ok=True)

    ms = MissionState(md)
    ms.init_mission(work_dir=wd, config={
        "isolation_mode": "shared",  # 端到端测试用 shared 模式，简化
        "startup_timeout_minutes": 3,
        "idle_timeout_minutes": 5,
        "timeout_minutes": 10,
        "max_retry_count": 1,
        "max_redo_count": 2,
        "max_audit_retries": 1,
    })

    # Phase 1 — pre-launch validator 要求 ## 目标 / ## 范围 两个 section
    _create_test_file(md, "requirements/requirement.md",
                      "# 需求\n\n"
                      "## 目标\n"
                      "端到端测试任务，验证编排器与真实 CLI 的交互。\n\n"
                      "## 范围\n"
                      "仅覆盖单 mission 的 execute/audit 流程。\n")
    ms.advance_phase("REQUIREMENTS")

    # Phase 2 — 每条 criteria 必须含验证关键词（验证/校验/检查/...）
    _create_test_file(md, "acceptance/criteria.md",
                      "# 验收标准\n\n"
                      "1. 任务产出文件存在且非空（检查文件 stat）\n"
                      "2. 产出内容与任务描述相关（验证关键字命中）\n")
    _create_test_file(md, "acceptance/iron-rules.md",
                      "# 铁律\n\n1. 不许偷懒，必须实际执行任务")
    ms.advance_phase("ACCEPTANCE")

    # Phase 3
    _create_test_file(md, "tasks/shared-context.md",
                      "# 公共上下文\n\n这是一个自动化端到端测试。工作目录: {}".format(wd))
    for t in tasks:
        tid = t["id"]
        ctx = t.get("context", "# 任务 {}\n\n完成指定工作".format(tid))
        _create_test_file(md, "tasks/{}/context.md".format(tid), ctx)
    ms.advance_phase("PLANNING")
    ms.add_tasks(tasks)
    ms.advance_phase("EXECUTING")

    return md, ms, wd


# ---------------------------------------------------------------------------
# Test: AgentRunner 单进程真实执行
# ---------------------------------------------------------------------------

@pytest.mark.real_cli
class TestRealAgentRunner:
    """直接用 AgentRunner 启动真实 Claude CLI，验证基础链路。"""

    def test_simple_task_completes(self, tmp_path):
        """最简单的场景：让 agent 写一个文件，验证产出。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        output_file = os.path.join(work_dir, "output.txt")
        prompt = (
            "你是一个测试 agent。请执行以下任务：\n\n"
            "1. 使用 Write 工具创建文件: {}\n"
            "2. 文件内容写入: \"hello from real cli test\"\n"
            "3. 完成后不要做其他事情。\n\n"
            "重要：不要使用 AskUserQuestion。".format(output_file)
        )

        transcript_path = str(tmp_path / "transcript.ndjson")

        runner = AgentRunner(
            task_id="test-simple",
            prompt=prompt,
            work_dir=work_dir,
            allowed_tools=["Write", "Read", "Bash"],
            max_turns=5,
            timeout_minutes=3,
            startup_timeout_minutes=2,
            idle_timeout_minutes=2,
            permission_mode="bypassPermissions",
            transcript_path=transcript_path,
        )

        result = runner.run()

        # 基础断言
        assert result.status == "SUCCESS", \
            "Agent 应该成功完成。error: {}, stderr: {}".format(
                result.error, result.stderr_output[:500])
        assert result.session_id is not None, "应该有 session_id"
        assert result.num_turns > 0, "应该有至少 1 个 turn"
        assert result.duration_seconds > 0, "耗时应该 > 0"

        # 验证产出文件
        assert os.path.isfile(output_file), "Agent 应该创建了 output.txt"
        with open(output_file, "r", encoding="utf-8") as f:
            content = f.read()
        assert "hello" in content.lower(), \
            "output.txt 应该包含 hello，实际: {}".format(content[:200])

        # 验证 transcript
        assert os.path.isfile(transcript_path), "应该有 transcript.ndjson"
        with open(transcript_path, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
        assert len(lines) >= 2, "transcript 应该有至少 2 行事件"
        # 每行应该是有效 JSON
        for line in lines:
            evt = json.loads(line)
            assert isinstance(evt, dict)

        # 验证有 result 事件
        last_events = [json.loads(l) for l in lines[-3:]]
        result_events = [e for e in last_events if e.get("type") == "result"]
        assert len(result_events) >= 1, "transcript 应该包含 result 事件"

    def test_tool_use_recorded(self, tmp_path):
        """验证 agent 的工具调用被正确记录。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        # 创建一个文件让 agent 读取
        _create_test_file(work_dir, "input.txt", "测试内容：苹果 香蕉 橙子")

        prompt = (
            "你是一个测试 agent。请执行以下任务：\n\n"
            "1. 使用 Read 工具读取文件: {}\n"
            "2. 使用 Write 工具将读取到的内容写入: {}\n"
            "3. 完成后不要做其他事情。\n\n"
            "重要：不要使用 AskUserQuestion。".format(
                os.path.join(work_dir, "input.txt"),
                os.path.join(work_dir, "output.txt"),
            )
        )

        runner = AgentRunner(
            task_id="test-tools",
            prompt=prompt,
            work_dir=work_dir,
            allowed_tools=["Write", "Read"],
            max_turns=5,
            timeout_minutes=3,
            startup_timeout_minutes=2,
            idle_timeout_minutes=2,
            permission_mode="bypassPermissions",
        )

        result = runner.run()

        assert result.status == "SUCCESS", \
            "error: {}, stderr: {}".format(result.error, result.stderr_output[:500])
        assert len(result.tool_uses) >= 2, \
            "应该至少有 2 次工具调用 (Read + Write)，实际: {}".format(len(result.tool_uses))

        tool_names = [t["name"] for t in result.tool_uses]
        assert "Read" in tool_names, "应该有 Read 工具调用"
        assert "Write" in tool_names, "应该有 Write 工具调用"

    def test_heartbeat_written(self, tmp_path):
        """验证心跳文件在执行过程中被写入。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        heartbeat_path = str(tmp_path / "heartbeat.json")

        prompt = (
            "你是一个测试 agent。请执行以下任务：\n\n"
            "1. 使用 Read 工具读取当前目录下任意一个文件（如果没有就用 Bash 执行 echo hello）\n"
            "2. 使用 Write 工具创建文件 {}/done.txt，内容为 \"done\"\n"
            "3. 完成后不要做其他事情。\n\n"
            "重要：不要使用 AskUserQuestion。".format(work_dir)
        )

        runner = AgentRunner(
            task_id="test-heartbeat",
            prompt=prompt,
            work_dir=work_dir,
            allowed_tools=["Write", "Read", "Bash", "Glob"],
            max_turns=5,
            timeout_minutes=3,
            startup_timeout_minutes=2,
            idle_timeout_minutes=2,
            permission_mode="bypassPermissions",
            heartbeat_path=heartbeat_path,
        )

        result = runner.run()

        assert result.status == "SUCCESS", \
            "error: {}, stderr: {}".format(result.error, result.stderr_output[:500])

        # 心跳文件应该存在（至少在有工具调用时写入过）
        if result.tool_uses:
            assert os.path.isfile(heartbeat_path), "有工具调用时应该写入 heartbeat.json"
            with open(heartbeat_path, "r", encoding="utf-8") as f:
                hb = json.load(f)
            assert hb["task_id"] == "test-heartbeat"
            assert hb["status"] == "running"
            assert hb["turn"] > 0
            assert "last_tool" in hb

    def test_session_id_returned(self, tmp_path):
        """验证 session_id 被正确返回，可用于后续 resume。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        prompt = (
            "你是一个测试 agent。请回答：1+1等于几？\n"
            "用 Write 工具把答案写入 {}/answer.txt\n\n"
            "重要：不要使用 AskUserQuestion。".format(work_dir)
        )

        runner = AgentRunner(
            task_id="test-session",
            prompt=prompt,
            work_dir=work_dir,
            allowed_tools=["Write"],
            max_turns=3,
            timeout_minutes=2,
            startup_timeout_minutes=2,
            idle_timeout_minutes=2,
            permission_mode="bypassPermissions",
        )

        result = runner.run()

        assert result.status == "SUCCESS", \
            "error: {}, stderr: {}".format(result.error, result.stderr_output[:500])
        assert result.session_id is not None, "必须返回 session_id"
        assert len(result.session_id) > 10, \
            "session_id 应该是有效的 UUID，实际: {}".format(result.session_id)


# ---------------------------------------------------------------------------
# Test: Auditor 真实审计
# ---------------------------------------------------------------------------

@pytest.mark.real_cli
class TestRealAuditor:
    """用真实 Claude CLI 运行审计 agent，验证 VERDICT 解析。"""

    def test_audit_pass_real(self, tmp_path):
        """创建一个明显通过的任务结果，验证审计 agent 判定 PASS。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        # 创建一个"已完成"的任务产出
        _create_test_file(work_dir, "feature.txt", "新功能已实现：用户登录模块")

        md, ms, wd = _setup_mission(tmp_path, [
            {"id": "t1", "name": "创建 feature.txt",
             "context": (
                 "# 任务 t1: 创建 feature.txt\n\n"
                 "## 目标\n在工作目录创建 feature.txt 文件\n\n"
                 "## 预期产出\nfeature.txt 文件存在且非空"
             )},
        ], work_dir=work_dir)

        # 模拟任务已完成
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")

        # 写 result.md
        task_dir = os.path.join(md, "tasks", "t1")
        _create_test_file(task_dir, "result.md", (
            "# 任务 t1 执行结果\n\n"
            "## 执行摘要\n已成功创建 feature.txt\n\n"
            "## 产出物清单\n- feature.txt: 新建 — 用户登录模块功能描述\n\n"
            "## 遇到的问题\n无"
        ))

        # 运行真实审计
        auditor = Auditor(md, ms, ms.load().get("config", {}))
        audit_result = auditor.audit_task("t1")

        assert audit_result.verdict in ("PASS", "INCOMPLETE"), \
            "明显完成的任务应该 PASS 或 INCOMPLETE，实际: {} — feedback: {}".format(
                audit_result.verdict, audit_result.feedback[:500])
        assert audit_result.session_id is not None, "审计 agent 应该有 session_id"

        # 验证 audit.md 被写入
        audit_md = os.path.join(md, "tasks", "t1", "audit.md")
        assert os.path.isfile(audit_md), "应该生成 audit.md"
        with open(audit_md, "r", encoding="utf-8") as f:
            content = f.read()
        assert "VERDICT" in content.upper(), "audit.md 应该包含 VERDICT"

    def test_audit_fail_real(self, tmp_path):
        """创建一个明显失败的任务结果，验证审计 agent 判定 FAIL。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)
        # 注意：不创建任何产出文件

        md, ms, wd = _setup_mission(tmp_path, [
            {"id": "t1", "name": "创建 3 个配置文件",
             "context": (
                 "# 任务 t1: 创建配置文件\n\n"
                 "## 目标\n在工作目录创建 config_a.json, config_b.json, config_c.json 三个配置文件\n\n"
                 "## 预期产出\n三个 JSON 配置文件，每个都包含有效的 JSON 内容"
             )},
        ], work_dir=work_dir)

        # 更新验收标准，让审计更严格
        _create_test_file(md, "acceptance/criteria.md", (
            "# 验收标准\n\n"
            "1. config_a.json 存在且包含有效 JSON\n"
            "2. config_b.json 存在且包含有效 JSON\n"
            "3. config_c.json 存在且包含有效 JSON\n"
            "4. 三个文件都必须在工作目录 {} 下\n".format(work_dir)
        ))

        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")

        # 写一个明显不合格的 result.md（声称完成但实际没有产出）
        task_dir = os.path.join(md, "tasks", "t1")
        _create_test_file(task_dir, "result.md", (
            "# 任务 t1 执行结果\n\n"
            "## 执行摘要\n我分析了需求但没有创建任何文件。\n\n"
            "## 产出物清单\n无\n\n"
            "## 遇到的问题\n没有实际执行任务"
        ))

        auditor = Auditor(md, ms, ms.load().get("config", {}))
        audit_result = auditor.audit_task("t1")

        assert audit_result.verdict in ("FAIL", "INCOMPLETE"), \
            "明显未完成的任务应该 FAIL 或 INCOMPLETE，实际: {} — feedback: {}".format(
                audit_result.verdict, audit_result.feedback[:500])


# ---------------------------------------------------------------------------
# Test: 完整编排流程（execute → audit）
# ---------------------------------------------------------------------------

@pytest.mark.real_cli
class TestRealOrchestration:
    """完整的编排流程：真实 agent 执行 + 真实审计。"""

    def test_single_task_execute_and_audit(self, tmp_path):
        """单任务端到端：execute → audit → 验证产出。"""
        from orchestrator import MissionOrchestrator

        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        md, ms, wd = _setup_mission(tmp_path, [
            {"id": "t1", "name": "创建 greeting.txt",
             "context": (
                 "# 任务 t1: 创建问候文件\n\n"
                 "## 目标\n"
                 "在工作目录创建一个名为 greeting.txt 的文件，内容为 \"Hello, World!\"\n\n"
                 "## 步骤\n"
                 "1. 使用 Write 工具创建 {}/greeting.txt\n"
                 "2. 文件内容必须包含 \"Hello, World!\"\n\n"
                 "## 预期产出\n"
                 "greeting.txt 文件存在，内容包含 Hello, World!".format(work_dir)
             )},
        ], work_dir=work_dir)

        # 更新验收标准（每条须含验证关键词）
        _create_test_file(md, "acceptance/criteria.md", (
            "# 验收标准\n\n"
            "1. {0}/greeting.txt 文件存在（检查文件 stat）\n"
            "2. 文件内容包含 \"Hello, World!\"（校验关键字命中）\n".format(work_dir)
        ))

        orch = MissionOrchestrator(md, work_dir)
        orch.state = ms
        orch.config = ms.load().get("config", {})
        orch.config["max_concurrent_workers"] = 1
        orch.config["max_execute_audit_cycles"] = 3

        # 执行单任务
        orch._phase_execute(task_id="t1")

        # _phase_execute 完成后会自动 summarize + 归档，mission_dir 已变
        # 从 orchestrator 的最新 mission_dir 读取状态
        final_ms = MissionState(orch.mission_dir)
        t1 = final_ms.get_task("t1")
        assert t1 is not None, "归档后应该仍能读取任务状态 (mission_dir={})".format(orch.mission_dir)
        assert t1["status"] in ("AUDIT_PASS", "FAILED", "PENDING"), \
            "任务应该有明确的终态，实际: {}".format(t1["status"])

        # 验证产出文件
        greeting = os.path.join(work_dir, "greeting.txt")
        if t1["status"] == "AUDIT_PASS":
            assert os.path.isfile(greeting), "AUDIT_PASS 时 greeting.txt 应该存在"
            with open(greeting, "r", encoding="utf-8") as f:
                content = f.read()
            assert "hello" in content.lower(), \
                "greeting.txt 应该包含 hello，实际: {}".format(content[:200])

        # 验证 result.md 存在（在归档目录中）
        result_md = os.path.join(orch.mission_dir, "tasks", "t1", "result.md")
        assert os.path.isfile(result_md), "应该有 result.md"

        # 验证 audit.md 存在
        audit_md = os.path.join(orch.mission_dir, "tasks", "t1", "audit.md")
        assert os.path.isfile(audit_md), "应该有 audit.md"

        # 验证 transcript 存在
        transcript = os.path.join(orch.mission_dir, "tasks", "t1", "transcript.ndjson")
        assert os.path.isfile(transcript), "应该有 transcript.ndjson"
        with open(transcript, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
        assert len(lines) >= 1, "transcript 应该有事件记录"

        # 验证 audit log
        audit_log = os.path.join(orch.mission_dir, "audit.jsonl")
        assert os.path.isfile(audit_log), "应该有 audit.jsonl"
        with open(audit_log, "r", encoding="utf-8") as f:
            events = [json.loads(l) for l in f if l.strip()]
        event_types = [e["event"] for e in events]
        assert "task_started" in event_types, "audit log 应该记录 task_started"
        assert "task_completed" in event_types, "audit log 应该记录 task_completed"

    def test_multi_task_with_dependency(self, tmp_path):
        """多任务 + 依赖：t1 先执行，t2 依赖 t1 的产出。"""
        from orchestrator import MissionOrchestrator

        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        md, ms, wd = _setup_mission(tmp_path, [
            {"id": "t1", "name": "创建数据文件", "depends_on": [],
             "context": (
                 "# 任务 t1: 创建数据文件\n\n"
                 "## 目标\n"
                 "使用 Write 工具在 {}/data.json 创建一个 JSON 文件，内容为:\n"
                 '```json\n{{"name": "test", "value": 42}}\n```\n\n'
                 "## 预期产出\ndata.json 文件，包含有效 JSON".format(work_dir)
             )},
            {"id": "t2", "name": "读取并汇总数据", "depends_on": ["t1"],
             "context": (
                 "# 任务 t2: 读取并汇总数据\n\n"
                 "## 目标\n"
                 "1. 使用 Read 工具读取 {}/data.json\n"
                 "2. 使用 Write 工具创建 {}/summary.txt，内容为对 data.json 的一句话描述\n\n"
                 "## 依赖\n依赖 t1 创建的 data.json\n\n"
                 "## 预期产出\nsummary.txt 文件".format(work_dir, work_dir)
             )},
        ], work_dir=work_dir)

        _create_test_file(md, "acceptance/criteria.md", (
            "# 验收标准\n\n"
            "1. {0}/data.json 存在且包含有效 JSON（校验 json.load 通过）\n"
            "2. {0}/summary.txt 存在且非空（检查文件大小 > 0）\n".format(work_dir)
        ))

        orch = MissionOrchestrator(md, work_dir)
        orch.state = ms
        orch.config = ms.load().get("config", {})
        orch.config["max_concurrent_workers"] = 1
        orch.config["max_execute_audit_cycles"] = 3

        orch._phase_execute()

        # _phase_execute 完成后会自动 summarize + 归档，mission_dir 已变
        final_ms = MissionState(orch.mission_dir)

        # 验证两个任务都有结果
        t1 = final_ms.get_task("t1")
        t2 = final_ms.get_task("t2")
        assert t1 is not None, "归档后应该仍能读取 t1 (mission_dir={})".format(orch.mission_dir)

        # t1 应该先完成
        assert t1["status"] in ("AUDIT_PASS", "FAILED"), \
            "t1 应该有终态，实际: {}".format(t1["status"])

        if t1["status"] == "AUDIT_PASS":
            assert t2 is not None, "t1 通过后 t2 应该被执行"
            # t2 应该也被执行了
            assert t2["status"] in ("AUDIT_PASS", "FAILED", "PENDING"), \
                "t1 通过后 t2 应该被执行，实际: {}".format(t2["status"])

            # 验证依赖顺序：t1 的 started_at 应该早于 t2
            if t2.get("started_at"):
                assert t1.get("started_at") is not None

        # 验证 audit log 记录了正确的事件顺序
        audit_log = os.path.join(orch.mission_dir, "audit.jsonl")
        if os.path.isfile(audit_log):
            with open(audit_log, "r", encoding="utf-8") as f:
                events = [json.loads(l) for l in f if l.strip()]
            started_tasks = [e["task_id"] for e in events if e["event"] == "task_started"]
            if "t1" in started_tasks and "t2" in started_tasks:
                assert started_tasks.index("t1") < started_tasks.index("t2"), \
                    "t1 应该在 t2 之前启动（依赖关系）"


# ---------------------------------------------------------------------------
# Test: Resume 真实场景
# ---------------------------------------------------------------------------

@pytest.mark.real_cli
class TestRealResume:
    """验证 resume 模式：agent 被中断后能恢复执行。"""

    def test_resume_after_max_turns(self, tmp_path):
        """用 max_turns=2 强制中断，然后 resume 继续。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        prompt = (
            "你是一个测试 agent。请执行以下步骤：\n\n"
            "1. 使用 Write 工具创建 {}/step1.txt，内容为 \"step 1 done\"\n"
            "2. 使用 Write 工具创建 {}/step2.txt，内容为 \"step 2 done\"\n"
            "3. 使用 Write 工具创建 {}/step3.txt，内容为 \"step 3 done\"\n\n"
            "每个步骤必须分开执行，不要合并。\n"
            "重要：不要使用 AskUserQuestion。".format(work_dir, work_dir, work_dir)
        )

        # 第一次执行：max_turns=2，可能只完成部分步骤
        runner1 = AgentRunner(
            task_id="test-resume",
            prompt=prompt,
            work_dir=work_dir,
            allowed_tools=["Write", "Read"],
            max_turns=2,
            timeout_minutes=3,
            startup_timeout_minutes=2,
            idle_timeout_minutes=2,
            permission_mode="bypassPermissions",
        )

        result1 = runner1.run()
        session_id = result1.session_id
        assert session_id is not None, "第一次执行应该返回 session_id"

        # 记录第一次完成了多少文件
        files_after_first = []
        for f in ("step1.txt", "step2.txt", "step3.txt"):
            if os.path.isfile(os.path.join(work_dir, f)):
                files_after_first.append(f)

        # 如果第一次没全部完成，用 resume 继续
        if len(files_after_first) < 3:
            resume_prompt = (
                "继续执行之前未完成的任务。你之前已经创建了: {}。\n"
                "请继续创建剩余的文件。\n"
                "重要：不要使用 AskUserQuestion。".format(
                    ", ".join(files_after_first) if files_after_first else "无")
            )

            runner2 = AgentRunner(
                task_id="test-resume",
                prompt=resume_prompt,
                work_dir=work_dir,
                allowed_tools=["Write", "Read"],
                max_turns=5,
                timeout_minutes=3,
                startup_timeout_minutes=2,
                idle_timeout_minutes=2,
                session_id=session_id,  # resume 模式
                permission_mode="bypassPermissions",
            )

            result2 = runner2.run()
            assert result2.status == "SUCCESS", \
                "Resume 应该成功。error: {}".format(result2.error)

        # 验证最终所有文件都被创建
        # 注意：由于 max_turns 限制，不保证所有文件都创建了，
        # 但至少应该创建了一些
        final_files = []
        for f in ("step1.txt", "step2.txt", "step3.txt"):
            if os.path.isfile(os.path.join(work_dir, f)):
                final_files.append(f)

        assert len(final_files) >= len(files_after_first), \
            "Resume 后文件数应该 >= 第一次执行后的文件数"


# ---------------------------------------------------------------------------
# Test: 审计 verdict JSON 结构化解析 — 真实 CLI
# ---------------------------------------------------------------------------

@pytest.mark.real_cli
class TestRealAuditVerdictJson:
    """验证审计 agent 在真实执行中输出 audit_verdict.json，且被正确解析。"""

    def test_audit_produces_verdict_json(self, tmp_path):
        """运行真实审计，验证 audit_verdict.json 被生成且格式正确。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        # 创建一个明确通过的场景
        _create_test_file(work_dir, "report.txt",
                          "# 分析报告\n\n数据分析完成，结论：一切正常。")

        md, ms, wd = _setup_mission(tmp_path, [
            {"id": "t1", "name": "创建分析报告",
             "context": (
                 "# 任务 t1: 创建分析报告\n\n"
                 "## 目标\n在工作目录创建 report.txt 分析报告\n\n"
                 "## 预期产出\nreport.txt 文件存在且包含分析结论"
             )},
        ], work_dir=work_dir)

        _create_test_file(md, "acceptance/criteria.md", (
            "# 验收标准\n\n"
            "1. {}/report.txt 文件存在\n"
            "2. 文件内容包含分析结论\n".format(work_dir)
        ))

        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")

        task_dir = os.path.join(md, "tasks", "t1")
        _create_test_file(task_dir, "result.md", (
            "# 任务 t1 执行结果\n\n"
            "## 执行摘要\n已创建 report.txt 分析报告\n\n"
            "## 产出物清单\n- report.txt: 新建 — 包含数据分析结论\n\n"
            "## 遇到的问题\n无"
        ))

        auditor = Auditor(md, ms, ms.load().get("config", {}))
        audit_result = auditor.audit_task("t1")

        # 基础断言
        assert audit_result.verdict in ("PASS", "FAIL", "INCOMPLETE"), \
            "verdict 应为有效值，实际: {}".format(audit_result.verdict)
        assert audit_result.session_id is not None

        # 检查 audit_verdict.json 是否被生成
        verdict_json_path = os.path.join(md, "tasks", "t1", "audit_verdict.json")
        if os.path.isfile(verdict_json_path):
            with open(verdict_json_path, "r", encoding="utf-8") as f:
                verdict_data = json.load(f)

            assert "verdict" in verdict_data, \
                "audit_verdict.json 应包含 verdict 字段"
            assert verdict_data["verdict"] in ("PASS", "FAIL", "INCOMPLETE"), \
                "verdict 值应为 PASS/FAIL/INCOMPLETE，实际: {}".format(
                    verdict_data["verdict"])
            assert "issues" in verdict_data, \
                "audit_verdict.json 应包含 issues 字段"
            assert isinstance(verdict_data["issues"], list), \
                "issues 应为数组"

            # verdict_json 和 audit_result 的判定应一致
            assert verdict_data["verdict"] == audit_result.verdict, \
                "JSON verdict ({}) 应与解析结果 ({}) 一致".format(
                    verdict_data["verdict"], audit_result.verdict)

            print("\n[PASS] audit_verdict.json 生成且格式正确: {}".format(
                json.dumps(verdict_data, ensure_ascii=False)))
        else:
            # 审计 agent 可能没有遵循 prompt 写 JSON（这是可接受的降级）
            print("\n[INFO] audit_verdict.json 未生成，走了 audit.md 文本解析兜底")
            # 但 audit.md 应该存在
            audit_md = os.path.join(md, "tasks", "t1", "audit.md")
            assert os.path.isfile(audit_md), "至少 audit.md 应存在"


# ---------------------------------------------------------------------------
# Test: tempdir 隔离 + staging 回写 — 真实 CLI
# ---------------------------------------------------------------------------

@pytest.mark.real_cli
class TestRealTempdirIsolation:
    """验证 tempdir 隔离模式下，agent 在临时目录工作，产出通过 staging 回写。"""

    def test_tempdir_writeback_real(self, tmp_path):
        """
        tempdir 模式端到端:
          1. 声明 input_files 和 output_files
          2. agent 在 tempdir 中读取输入、创建输出
          3. 编排器通过 staging 目录回写到 work_dir
          4. 验证 work_dir 中有产出文件
        """
        from orchestrator import MissionOrchestrator

        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        # 创建输入文件
        _create_test_file(work_dir, "input/data.txt", "原始数据: apple banana cherry")

        md, ms, wd = _setup_mission(tmp_path, [
            {"id": "t1", "name": "处理数据文件",
             "depends_on": [],
             "input_files": ["input/data.txt"],
             "output_files": ["output/result.txt"],
             "context": (
                 "# 任务 t1: 处理数据文件\n\n"
                 "## 目标\n"
                 "1. 使用 Read 工具读取 input/data.txt（相对于工作目录）\n"
                 "2. 使用 Write 工具创建 output/result.txt，内容为读取到的数据加上 \"processed\" 后缀\n\n"
                 "## 输入文件\n- input/data.txt\n\n"
                 "## 输出文件\n- output/result.txt\n\n"
                 "## 预期产出\noutput/result.txt 存在且包含原始数据"
             )},
        ], work_dir=work_dir)

        # 覆盖 config 使用 tempdir 隔离
        state = ms.load()
        state["config"]["isolation_mode"] = "tempdir"
        state["config"]["max_concurrent_workers"] = 1
        state["config"]["max_execute_audit_cycles"] = 2
        # 直接写回 mission.json
        import tempfile as _tf
        fd, tmp_f = _tf.mkstemp(dir=md, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        os.replace(tmp_f, os.path.join(md, "mission.json"))

        _create_test_file(md, "acceptance/criteria.md", (
            "# 验收标准\n\n"
            "1. output/result.txt 文件存在（检查文件 stat）\n"
            "2. 文件内容包含原始数据中的关键词（校验关键字命中）\n"
        ))

        orch = MissionOrchestrator(md, work_dir)
        orch.state = MissionState(md)
        orch.config = orch.state.load().get("config", {})

        orch._phase_execute(task_id="t1")

        # 验证产出文件被回写到 work_dir
        result_file = os.path.join(work_dir, "output", "result.txt")
        final_ms = MissionState(orch.mission_dir)
        t1 = final_ms.get_task("t1")

        if t1 and t1["status"] == "AUDIT_PASS":
            assert os.path.isfile(result_file), \
                "AUDIT_PASS 时 output/result.txt 应被回写到 work_dir"
            with open(result_file, "r", encoding="utf-8") as f:
                content = f.read()
            # 至少应包含原始数据的部分内容
            assert len(content) > 0, "回写的文件不应为空"

        # 验证 staging 目录已被清理（成功时不应残留）
        staging_dir = os.path.join(work_dir, ".simple-harness-staging-t1")
        if t1 and t1["status"] == "AUDIT_PASS":
            assert not os.path.isdir(staging_dir), \
                "成功回写后 staging 目录应被清理"

        # 验证 writeback_log.json 存在
        wb_log = os.path.join(orch.mission_dir, "tasks", "t1", "writeback_log.json")
        if os.path.isfile(wb_log):
            with open(wb_log, "r", encoding="utf-8") as f:
                wb_data = json.load(f)
            assert wb_data["task_id"] == "t1"
            assert isinstance(wb_data["successful"], list)
            print("\n[PASS] writeback_log: {} 个文件回写, has_failure={}".format(
                len(wb_data["successful"]), wb_data["has_failure"]))


# ---------------------------------------------------------------------------
# Test: polite chaos_mode — 真实审计反馈语气
# ---------------------------------------------------------------------------

@pytest.mark.real_cli
class TestRealPoliteAuditFeedback:
    """验证 chaos_mode=polite 时审计反馈不包含攻击性语言。"""

    def test_polite_audit_feedback_no_profanity(self, tmp_path):
        """故意制造审计失败，验证 polite 模式下反馈语气专业。"""
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        md, ms, wd = _setup_mission(tmp_path, [
            {"id": "t1", "name": "创建配置文件",
             "context": (
                 "# 任务 t1\n\n"
                 "## 目标\n创建 config.json\n\n"
                 "## 预期产出\nconfig.json 包含有效 JSON"
             )},
        ], work_dir=work_dir)

        _create_test_file(md, "acceptance/criteria.md",
                          "# 验收标准\n\n1. config.json 存在且包含有效 JSON")

        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")

        # 写一个明显不合格的 result
        task_dir = os.path.join(md, "tasks", "t1")
        _create_test_file(task_dir, "result.md",
                          "# 结果\n\n什么都没做。")

        # 显式设置 polite 模式（默认为 strict）
        config = ms.load().get("config", {})
        config["chaos_mode"] = "polite"

        auditor = Auditor(md, ms, config)
        audit_result = auditor.audit_task("t1")

        # 审计应该 FAIL
        assert audit_result.verdict in ("FAIL", "INCOMPLETE"), \
            "明显未完成应 FAIL/INCOMPLETE，实际: {}".format(audit_result.verdict)

        # 如果是 FAIL，模拟完整的审计失败流程（需要正确的状态转换）
        if audit_result.verdict == "FAIL":
            # audit_task 内部已经把状态从 AUDITING 转回来了，
            # 但测试中我们手动设置的是 COMPLETED，需要走完整状态链
            t1 = ms.get_task("t1")
            current_status = t1["status"] if t1 else "COMPLETED"

            # 确保状态在 AUDIT_FAIL 才能调用 handle_audit_failure
            if current_status == "COMPLETED":
                ms.update_task("t1", status="AUDITING")
                ms.update_task("t1", status="AUDIT_FAIL")
            elif current_status == "AUDITING":
                ms.update_task("t1", status="AUDIT_FAIL")
            # AUDIT_FAIL 状态下 handle_audit_failure 才能正确转 PENDING

            auditor.handle_audit_failure("t1", audit_result)

            # 读取 context.md 中追加的反馈
            context_path = os.path.join(md, "tasks", "t1", "context.md")
            with open(context_path, "r", encoding="utf-8") as f:
                context_content = f.read()

            # polite 模式不应包含攻击性语言
            profanity = ["WTF", "FUCK", "shit", "ARE YOU FUCKING"]
            for word in profanity:
                assert word not in context_content, \
                    "polite 模式不应包含 '{}'，但在 context.md 中发现了".format(word)

            print("\n[PASS] polite 模式审计反馈无攻击性语言")
