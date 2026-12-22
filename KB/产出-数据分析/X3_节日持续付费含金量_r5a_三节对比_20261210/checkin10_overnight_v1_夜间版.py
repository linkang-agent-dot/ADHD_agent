"""十日充值签到 夜间开发循环（2026-12-10 用户：「然后他给你的反馈，你做到明早要有完美验收版本的要求来，就想相当于下班后我们完成这个开发」）
Codex 开发 → 无头 Claude 按 验收标准 独立取证验收 → 不通过就把打回意见 resume 给 Codex → 循环，直到通过或到 DEADLINE。
计划任务 X3_Checkin10_Codex 02:00 启动本脚本。日志/产物都在本目录 overnight 子目录下。"""
import os, sys, json, re, subprocess, datetime as dt, pathlib, time

CASE = pathlib.Path(r"C:\ADHD_agent\KB\产出-数据分析\X3_节日持续付费含金量_r5a_三节对比_20261210")
OUT = CASE / "overnight"; OUT.mkdir(exist_ok=True)
BRIEF = CASE / "codex落地任务书_十日充值签到_20261211.md"
STD = CASE / "验收标准_十日充值签到_20261211.md"
REPORT = CASE / "codex落地报告_十日充值签到_20261211.md"
WT = r"D:\X3Worktrees\checkin10-route-20261211"
APPDATA = os.environ.get("APPDATA", r"C:\Users\linkang\AppData\Roaming")
CODEX_JS = os.path.join(APPDATA, "npm", "node_modules", "@openai", "codex", "bin", "codex.js")
CLAUDE = os.path.join(APPDATA, "npm", "node_modules", "@anthropic-ai", "claude-code", "bin", "claude.exe")
DWS = str(pathlib.Path.home() / "bin" / "dws.exe"); ROBOT = "dingjmwomovvvles2xfc"; DING_USER = "6469094858846336"
DEADLINE = dt.datetime(2026, 12, 11, 8, 40)
CODEX_ROUND_MAX = 3 * 3600      # 单轮 Codex 最长 3 小时
REVIEW_MAX = 50 * 60            # 单轮验收最长 50 分钟
MAX_ROUNDS = 8
STATE = OUT / "state.json"


def log(s):
    line = f"[{dt.datetime.now():%m-%d %H:%M:%S}] {s}"
    print(line)
    with open(OUT / "overnight.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def ding(title, text):
    try:
        p = subprocess.run([DWS, "chat", "message", "send-by-bot", "--robot-code", ROBOT, "--users", DING_USER,
                            "--title", title, "--text", text, "--format", "json"], capture_output=True, timeout=120)
        if b'"success": true' not in p.stdout:
            log(f"钉钉发送失败 {p.stdout[-200:]!r}")
    except Exception as e:
        log(f"钉钉异常 {e}")


def left():
    return (DEADLINE - dt.datetime.now()).total_seconds()


def run_codex(prompt, thread_id, rnd):
    f = OUT / f"codex_r{rnd}.jsonl"
    base = ["node", CODEX_JS, "exec"]
    if thread_id:
        cmd = base + ["resume", thread_id, "--json", "--skip-git-repo-check", "--dangerously-bypass-approvals-and-sandbox", prompt]
    else:
        cmd = base + ["--json", "--skip-git-repo-check", "-C", r"D:\X3Worktrees", "--dangerously-bypass-approvals-and-sandbox", prompt]
    tmo = max(600, min(CODEX_ROUND_MAX, left() - REVIEW_MAX - 300))
    log(f"Codex 第 {rnd} 轮开始（{'resume ' + thread_id if thread_id else '新会话'}，限时 {tmo // 60:.0f} 分钟）")
    with open(f, "wb") as fo:
        p = subprocess.Popen(cmd, stdout=fo, stderr=subprocess.STDOUT, cwd=r"D:\X3Worktrees")
        try:
            p.wait(timeout=tmo)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            log(f"Codex 第 {rnd} 轮超时被终止")
    tid, last = thread_id, ""
    for ln in f.read_text("utf-8", "replace").splitlines():
        try:
            ev = json.loads(ln)
        except Exception:
            continue
        if ev.get("type") == "thread.started":
            tid = ev.get("thread_id") or tid
        it = ev.get("item") or {}
        if it.get("type") == "agent_message":
            last = it.get("text", "")
    (OUT / f"codex_r{rnd}_last.md").write_text(last, "utf-8")
    log(f"Codex 第 {rnd} 轮结束 exit={p.returncode} thread={tid}")
    return tid, last


REVIEW_PROMPT = """你是这个功能的验收人（只验不改代码、不提交、不推送、不碰 MR 状态；可以起本地服 / 跑 GM / 跑 batchmode / ffprobe / 抽帧看图来取证）。
用户原话：「然后他给你的反馈，你做到明早要有完美验收版本的要求来，就想相当于下班后我们完成这个开发」。
这是第 {rnd} 轮验收。请：
1. 读验收标准 {std}，任务书 {brief}，Codex 报告 {report}（可能不存在或过时），Codex 本轮最后一条消息 {last}。
2. 到工作区 {wt} 和录屏目录亲自取证，A~E 每条给出 通过/不通过 + 证据（文件路径、命令输出摘要、抽帧图片路径）。不能只信报告文字。
3. 把验收记录写到 {rec}（中文，逐条表格 + 打回意见）。
4. 最后输出且只输出一个块：
===VERDICT===
{{"pass": true/false, "passed": ["A1",...], "failed": ["B3",...], "fixes": "给 Codex 的打回意见，逐条：哪条/现象/证据位置/怎么改", "summary": "一句话现状"}}
===END===
全部 A~E 通过才 pass=true。
"""


def run_review(rnd, last_file):
    rec = OUT / f"验收记录_r{rnd}.md"
    prompt = REVIEW_PROMPT.format(rnd=rnd, std=STD, brief=BRIEF, report=REPORT, last=last_file, wt=WT, rec=rec)
    f = OUT / f"review_r{rnd}.jsonl"
    env = dict(os.environ, X3_HEADLESS_LOOP="1")
    cmd = [CLAUDE, "-p", "--output-format", "stream-json", "--verbose", "--model", "opus",
           "--permission-mode", "bypassPermissions", "--settings", json.dumps({"hooks": {"Stop": []}})]
    log(f"Claude 第 {rnd} 轮验收开始")
    try:
        with open(f, "wb") as fo:
            subprocess.run(cmd, input=prompt.encode("utf-8"), stdout=fo, stderr=subprocess.STDOUT, env=env,
                           timeout=REVIEW_MAX, cwd=str(CASE))
    except subprocess.TimeoutExpired:
        log(f"Claude 第 {rnd} 轮验收超时")
    text = ""
    for ln in f.read_text("utf-8", "replace").splitlines():
        try:
            ev = json.loads(ln)
        except Exception:
            continue
        if ev.get("type") == "assistant":
            for c in ev.get("message", {}).get("content", []):
                if c.get("type") == "text":
                    text += c["text"] + "\n"
        elif ev.get("type") == "result" and ev.get("result"):
            text += ev["result"] + "\n"
    m = re.findall(r"===VERDICT===\s*(\{.*?\})\s*===END===", text, re.S)
    if not m:
        log("验收没给出 VERDICT 块，按不通过处理")
        return {"pass": False, "failed": ["?"], "fixes": f"验收人本轮未给出结论，请对照 {STD} 全部条目自检并补齐证据", "summary": "验收无结论"}, rec
    try:
        v = json.loads(m[-1])
    except Exception:
        v = {"pass": False, "fixes": m[-1], "summary": "VERDICT 解析失败"}
    log(f"Claude 第 {rnd} 轮验收：pass={v.get('pass')} failed={v.get('failed')} | {v.get('summary', '')}")
    return v, rec


FIRST = ("你是 Codex，今晚无人值守开发。先完整读取任务书 {brief} 和验收标准 {std}，然后严格照任务书做完："
         "开 worktree、摸现状、实现服务端+配置+客户端、不打开 Unity 窗口的后台录屏验收、提 Draft MR（不合并）、写报告。"
         "做完后会有 Claude 按验收标准逐条独立取证验收，不通过会打回给你，所以每条都要留可复查的证据。"
         "任务书里的 skill 都给了 SKILL.md 绝对路径，自己读。")
FIX = ("验收人第 {rnd} 轮验收没通过。验收记录：{rec}（先读）。打回意见：\n{fixes}\n\n"
       "逐条修好、补齐证据、重录受影响的录屏、更新报告 {report}（加一节「第 {rnd} 轮返工」），提交并推到同一分支（MR 保持 Draft、不合并）。"
       "离截止 {deadline:%H:%M} 还剩约 {mins} 分钟，先修 A/C 类（功能/工程），再修 B/D/E。")


def main():
    st = json.loads(STATE.read_text("utf-8")) if STATE.exists() else {"thread": None, "round": 0, "verdicts": []}
    ding("十日充值签到·夜间开发开始", f"Codex 开发 + Claude 验收循环已启动，截止 {DEADLINE:%H:%M}。日志：{OUT}")
    prompt = FIRST.format(brief=BRIEF, std=STD) if st["round"] == 0 else None
    v = None
    while st["round"] < MAX_ROUNDS and left() > REVIEW_MAX + 600:
        st["round"] += 1; rnd = st["round"]
        if prompt is None:
            prev = st["verdicts"][-1] if st["verdicts"] else {"fixes": "继续未完成的部分"}
            prompt = FIX.format(rnd=rnd - 1, rec=OUT / f"验收记录_r{rnd - 1}.md", fixes=prev.get("fixes", ""),
                                report=REPORT, deadline=DEADLINE, mins=int(left() // 60))
        st["thread"], _ = run_codex(prompt, st["thread"], rnd)
        STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), "utf-8")
        v, rec = run_review(rnd, OUT / f"codex_r{rnd}_last.md")
        st["verdicts"].append(v); STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), "utf-8")
        ding(f"十日充值签到·第{rnd}轮验收{'通过' if v.get('pass') else '打回'}",
             f"{v.get('summary', '')}\n未过：{v.get('failed', [])}\n记录：{rec}")
        if v.get("pass"):
            break
        prompt = None
    final = CASE / "晨间验收汇总_十日充值签到_20261211.md"
    lines = [f"# 晨间验收汇总（{dt.datetime.now():%m-%d %H:%M}）", "",
             f"- 结论：{'✅ 全部通过' if v and v.get('pass') else '❌ 未全部通过（见最后一轮记录）'}",
             f"- 轮数：{st['round']}；Codex 会话：{st['thread']}", f"- Codex 报告：{REPORT}", ""]
    for i, x in enumerate(st["verdicts"], 1):
        lines.append(f"## 第 {i} 轮：{'通过' if x.get('pass') else '打回'}\n- {x.get('summary', '')}\n- 未过：{x.get('failed', [])}\n- 记录：{OUT / f'验收记录_r{i}.md'}\n")
    final.write_text("\n".join(lines), "utf-8")
    log("结束，汇总：" + str(final))
    ding("十日充值签到·夜间开发结束", "\n".join(lines[:5]))


if __name__ == "__main__":
    main()
