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
DEADLINE = dt.datetime(2026, 12, 11, 23, 30)  # 第二阶段（12-11 白天，用户：「你先跟codex改吧，圣诞节就上」）
CODEX_ROUND_MAX = 3 * 3600      # 单轮 Codex 最长 3 小时
REVIEW_MAX = 50 * 60            # 单轮验收最长 50 分钟
MAX_ROUNDS = 9  # 夜间已用 3 轮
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


REVIEW_PROMPT = """你是这个功能的验收人（只验不改代码、不提交、不推送、不碰 MR 状态；可以起本地服 / 跑 GM / 跑 batchmode / ffprobe / 抽帧看图 / 无头浏览器截 demo 来取证）。
用户原话：「目前来看我觉得问题挺多，你看看之前活动的踩坑记录」「你先跟codex改吧，圣诞节就上」→后改为「这个累充改到1月份吧，12月来不及堆了，直接改1月」（不挂圣诞，节日无关化，本地用 26 元旦组 131 当替身）。
背景：第 3 轮验收曾判全部通过，被用户和独立复查推翻（复查报告 {review}）。上次放过问题的原因：只看有无不看像不像、没和 demo 逐状态并排、没读客户端 diff。这次不许再犯。
这是第 {rnd} 轮验收。请：
1. 读验收标准 {std}（A~F），复查报告 {review}，错题本 {mistakes}，任务书 {brief}，Codex 报告 {report}（只当线索），Codex 本轮最后一条消息 {last}。
2. 亲自取证：读客户端/配置 diff；用无头浏览器截 demo 各状态，和录屏抽帧（只看左半游戏画面）逐状态并排；A~F 每条给出 通过/不通过 + 证据（文件:行号、命令输出摘要、抽帧图片路径）。复查报告每条 P0/P1/P2 逐条核销。
3. 把验收记录写到 {rec}（中文，逐条表格 + 复查报告核销表 + 打回意见）。
4. 最后输出且只输出一个块：
===VERDICT===
{{"pass": true/false, "passed": ["A1",...], "failed": ["F6",...], "fixes": "给 Codex 的打回意见，逐条：哪条/现象/证据位置/怎么改", "summary": "一句话现状"}}
===END===
A~F 全部通过、复查报告 P0/P1 全部已修（或用户已定可不修）才 pass=true。拿不准就判不通过。
"""


def run_review(rnd, last_file):
    rec = OUT / f"验收记录_r{rnd}.md"
    prompt = REVIEW_PROMPT.format(mistakes=r"C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md", review=CASE / "独立复查_20261211" / "复查报告_第3轮后.md", rnd=rnd, std=STD, brief=BRIEF, report=REPORT, last=last_file, wt=WT, rec=rec)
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
       "离截止 {deadline:%H:%M} 还剩约 {mins} 分钟，先修 P0 和 F 类，再修其余。")


def main():
    st = json.loads(STATE.read_text("utf-8")) if STATE.exists() else {"thread": None, "round": 0, "verdicts": []}
    ding("十日充值签到·第二阶段开始", f"按独立复查打回，Codex 返工 + Claude 验收循环已启动，截止 {DEADLINE:%H:%M}。日志：{OUT}")
    fixfile = OUT / f"r{st['round'] + 1}_fix_prompt.md"
    prompt = FIRST.format(brief=BRIEF, std=STD) if st["round"] == 0 else (fixfile.read_text("utf-8") if fixfile.exists() else None)
    v = None
    while st["round"] < MAX_ROUNDS and left() > REVIEW_MAX + 600:
        st["round"] += 1; rnd = st["round"]
        if prompt is None:
            prev = st["verdicts"][-1] if st["verdicts"] else {"fixes": "继续未完成的部分"}  # noqa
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
    final = CASE / "验收汇总_十日充值签到_第二阶段_20261211.md"
    lines = [f"# 验收汇总（第二阶段）（{dt.datetime.now():%m-%d %H:%M}）", "",
             f"- 结论：{'✅ 全部通过' if v and v.get('pass') else '❌ 未全部通过（见最后一轮记录）'}",
             f"- 轮数：{st['round']}；Codex 会话：{st['thread']}", f"- Codex 报告：{REPORT}", ""]
    for i, x in enumerate(st["verdicts"], 1):
        lines.append(f"## 第 {i} 轮：{'通过' if x.get('pass') else '打回'}\n- {x.get('summary', '')}\n- 未过：{x.get('failed', [])}\n- 记录：{OUT / f'验收记录_r{i}.md'}\n")
    final.write_text("\n".join(lines), "utf-8")
    log("结束，汇总：" + str(final))
    ding("十日充值签到·第二阶段结束", "\n".join(lines[:5]))


if __name__ == "__main__":
    main()
