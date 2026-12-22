# -*- coding: utf-8 -*-
"""
在途案子半天巡检 —— 自动把看板（memory/project_case_board.md）里已完成 / 暂时放下的案子挪对状态

  python case_board_monitor.py              巡检 + 写回看板 + 重新生成 HTML + 有变化弹气泡
  python case_board_monitor.py --dry-run    只打印建议，不写回
  python case_board_monitor.py --no-llm     只实查 MR，不调 claude 判断（报告里列事实）

为什么有它：用户 10-29 反馈看板里很多其实已经做完 / 暂时丢弃，人工「过看板」跟不上。
流程：①GitLab 实查每个案子正文里提到的 MR（x3-project=project 2859，!1000 以下是老 gdconfig 仓号不查）
     ②把案子原文 + MR 事实喂给无头 claude（sonnet），只输出 JSON 判定：done→✅待归档 / drop→⏸暂停 / update→改卡在·下一步
     ③写回前备份看板；案子块在调 claude 期间被别人改过就跳过不写（防覆盖在途编辑）
     ④改动行加「- 巡检: 日期 理由」，看板 HTML 详情里会显示；报告进 KB\\_自动流水\\案子巡检\\
计划任务 ClaudeCaseBoardMonitor：每天 09:30 / 14:30（2026-10-29 建）。
"""
import io, os, re, sys, json, glob, shutil, datetime, argparse, subprocess, urllib.request, ssl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import case_board as cb

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

OUT_DIR = r"C:\ADHD_agent\KB\_自动流水\案子巡检"
BAK_DIR = os.path.join(OUT_DIR, "bak")
KEEP_BAK = 30
GITLAB = "https://git.tap4fun.com/api/v4/projects/2859/merge_requests/"
HOME = os.path.expanduser("~")
CLAUDE = os.path.join(os.environ.get("APPDATA", os.path.join(HOME, "AppData", "Roaming")), "npm", "node_modules",
                      "@anthropic-ai", "claude-code", "bin", "claude.exe")
CHECK_STATUS = ("⏳等人", "🔨在做", "⏸暂停")
DROP_DAYS = 14

PROMPT = """你在无人值守模式下巡检「在途案子状态板」。不要调用任何工具，不要改文件，只输出结果块。
今天 {today}。下面每个案子给了：看板原文、正文里提到的 MR 的实查状态（GitLab 实时）、距上次更新天数，
以及【入口文档新进展】——案子引用的主题文档里、比看板更新日期还新的内容（末尾节选）。
⚠️ 看板经常落后：别的会话推进案子时只改主题文档、不回写看板（用户 10-29 反馈「挺多做完了的进度显示都不对」）。
所以入口文档新进展是第一证据：里面写了 ✅已合/已上线/已结案/已交付/已落库/已完成，或下一步已经被做掉，就按它改看板。
最后还附了用户近期在 x3-project 的全部提交标题，可用来认领看板没写 MR 号的案子（看标题对得上，比如「落库」「DK 注册」类下一步有对应提交=已做）。

逐个判断，只输出需要改的案子：
- done：案子已经完成。依据必须是硬事实：卡住它的 MR 都已 merged 且「下一步」没有别的未完成项；或原文自己写了已闭环/结案/已上线且没有待办。→ 状态改「✅待归档」
- drop：案子被暂时放下。依据：原文写了暂停/先别搞/不上/取消/放弃/搁置/等后面再说之类，而当前状态还是在做或等人。→ 状态改「⏸暂停」
- update：还没完，但卡点变了（例如等的 MR 已合、下一步已经做掉一部分）。→ 重写「卡在」「下一步」成当前真实情况（简短，保留原文里还没做的事）
- 也判 done：案子挂在某个节日/版本上而那个节日已经结束（如周年庆 10-05 已结束），剩下的下一步只服务于那次上线；或正文提到的 MR 全部 merged/closed、下一步只剩「验证/观察/可清 worktree」这类收尾。
- 也判 drop（用户 10-29：很多其实是暂时丢弃的）：状态在做/等人，超过 14 天没更新，且没有 14 天内合入的 MR —— 说明实际没人在推。理由里写清「N 天没动」。
- 其余拿不准就不输出（保持原样）。MR closed 不等于完成（可能被别的 MR 替代），要看原文。
- 「卡在」只用这些开头：无 / 用户(…) / Maintainer(…) / 他人(…) / 美术(…) / 领导(…)，多方用 + 连接。

输出格式（严格，块外不要写别的）：
===RESULT===
[{{"key": "案子 key", "action": "done|drop|update", "卡在": "…（update 必填，done/drop 可省）", "下一步": "…（可省）", "reason": "一句话依据，带 MR 号或原文关键词"}}]
===END===

{cases}
"""


def fetch_mr(iid, token, cache):
    if iid in cache:
        return cache[iid]
    req = urllib.request.Request(GITLAB + iid, headers={"PRIVATE-TOKEN": token})
    try:
        with urllib.request.urlopen(req, timeout=20, context=ssl.create_default_context()) as r:
            d = json.load(r)
        v = {"state": d.get("state"), "target": d.get("target_branch"), "merged_at": (d.get("merged_at") or "")[:16],
             "title": (d.get("title") or "")[:60]}
    except Exception as ex:
        v = {"state": "查询失败", "err": str(ex)[:80]}
    cache[iid] = v
    return v


MEM_PREFIX = {"P": "project_", "R": "reference_", "W": "workflow_", "F": "feedback_"}
KB_ROOT = r"C:\ADHD_agent"
REPO = r"C:\x3-project"
DOC_TAIL = 1800


def _case_day(c):
    try:
        return datetime.datetime.fromisoformat(c["fields"].get("更新", "")[:10])
    except ValueError:
        return datetime.datetime(2000, 1, 1)


def entry_docs(c):
    """案子引用的入口文档（P:/R:/W:/F: memory 文件、反引号里的 KB 路径）里，比看板「更新」日期新的那些。
    10-29 用户：看板显示的进度不对——别的会话推进时只改了入口文档，没回写看板；这是巡检最主要的证据。"""
    raw = "".join(c["raw"])
    paths, sections = [], {}
    # F:（feedback 规则）不是进度，不读；P:idx_ovf#N 是超长行溢出索引，只取「## #N」那一节
    for pre, name, sec in re.findall(r"\b([PRW]):([A-Za-z0-9_\-]+)(?:#(\d+))?", raw):
        for cand in (MEM_PREFIX[pre] + name, name):
            p = os.path.join(cb.MEM, cand + ".md")
            if os.path.isfile(p):
                if name == "idx_ovf":
                    if not sec:
                        break
                    sections.setdefault(p, []).append(sec)
                paths.append(p); break
    for p in re.findall(r"`((?:KB|[A-Za-z]:)\\[^`]+?)`", raw):
        full = os.path.join(KB_ROOT, p) if p.startswith("KB\\") else p
        full = full.split(" ")[0].rstrip("\\")
        if os.path.isdir(full):
            hits = sorted(glob.glob(os.path.join(full, "*目录说明*.md")) + glob.glob(os.path.join(full, "README*.md")))
            if hits:
                paths.append(hits[0])
        elif os.path.isfile(full) and full.endswith((".md", ".txt")):
            paths.append(full)
    since = _case_day(c)
    out, seen = [], set()
    for p in paths:
        if p in seen or os.path.abspath(p) == os.path.abspath(cb.BOARD):
            continue
        seen.add(p)
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(p))
        if mt < since:
            continue
        txt = io.open(p, encoding="utf-8", errors="replace").read()
        if p in sections:  # 溢出索引：整文件 mtime 不代表这一节变了，但节内容短，照样给
            txt = "\n".join(m.group(0) for s in sections[p]
                            for m in [re.search(r"^## #%s\b.*?(?=^## #|\Z)" % s, txt, re.S | re.M)] if m)
            if not txt:
                continue
        out.append((p, mt, txt[-DOC_TAIL:]))
    return out[:3]


def my_recent_commits(since):
    """我在 x3-project 各远端分支上的近期提交（同标题跨分支去重，留最新一条）。
    不用 GitLab MR 列表接口：10-29 实测 per_page=100 / updated_after 直接 500，翻页还会吐坏 JSON。"""
    subprocess.run(["git", "-C", REPO, "fetch", "origin", "--quiet"], capture_output=True, timeout=180)
    r = subprocess.run(["git", "-C", REPO, "log", "--remotes=origin", "--author=linkang", f"--since={since}", "--no-merges",
                        "--format=%cd|%D|%s", "--date=format:%m-%d %H:%M"], capture_output=True, timeout=60)
    out, seen = [], set()
    for ln in r.stdout.decode("utf-8", "replace").splitlines():
        when, _, subj = ln.split("|", 2) if ln.count("|") >= 2 else (ln, "", ln)
        if subj in seen:
            continue
        seen.add(subj)
        out.append(f"{when} {subj[:90]}")
    return out[:400]


def mr_line(iid, v):
    if v["state"] == "查询失败":
        return f"!{iid} 查询失败"
    s = f"!{iid} {v['state']} → {v['target']}"
    if v.get("merged_at"):
        s += f" 合于 {v['merged_at'].replace('T', ' ')}"
    return s + f"《{v['title']}》"


def run_claude(prompt):
    os.makedirs(OUT_DIR, exist_ok=True)
    pf = os.path.join(OUT_DIR, "_last_prompt.txt")
    of = os.path.join(OUT_DIR, "_last_claude_out.txt")
    io.open(pf, "w", encoding="utf-8").write(prompt)
    # prompt 带入口文档证据后 >100KB，超 Windows 命令行 32K 上限 ⇒ 走 stdin，python 直接喂 UTF-8 字节
    # （stdin 乱码只发生在 PowerShell 管道转码，python subprocess 不经那一层）；
    # stream-json 拼全部 assistant 文本 + X3_HEADLESS_LOOP=1 防收工自检顶掉结果
    cmd = [CLAUDE, "-p", "--output-format", "stream-json", "--verbose", "--model", "opus",
           "--settings", json.dumps({"hooks": {"Stop": []}})]
    env = dict(os.environ, X3_HEADLESS_LOOP="1")
    r = subprocess.run(cmd, cwd=HOME, capture_output=True, env=env, timeout=1500, input=prompt.encode("utf-8"))
    raw = r.stdout.decode("utf-8", "replace")
    io.open(of, "w", encoding="utf-8").write(raw)
    parts = []
    for line in raw.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "assistant":
            parts += [c.get("text", "") for c in d.get("message", {}).get("content", []) if c.get("type") == "text"]
    txt = "\n".join(parts) or raw
    m = re.search(r"===RESULT===(.*?)===END===", txt, re.S)
    if not m:
        raise RuntimeError("claude 输出里没有 RESULT 块，原始输出见 " + of)
    body = m.group(1).strip()
    j = re.search(r"\[.*\]", body, re.S)
    return json.loads(j.group(0)) if j else []


def set_field(lines, name, value):
    """块内替换「- name: …」行；没有就插在「- 更新:」前（巡检行插在更新后）。"""
    pat = re.compile(r"- %s:" % re.escape(name))
    for i, ln in enumerate(lines):
        if pat.match(ln):
            lines[i] = f"- {name}: {value}\n"
            return
    idx = next((i for i, ln in enumerate(lines) if ln.startswith("- 更新:")), len(lines))
    if name == "巡检":
        idx = min(idx + 1, len(lines))
    lines.insert(idx, f"- {name}: {value}\n")


def apply(text, case, dec, now):
    old = "".join(case["raw"])
    if old not in text:
        return text, False
    lines = list(case["raw"])
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    act = dec["action"]
    if act == "done":
        set_field(lines, "状态", "✅待归档")
    elif act == "drop":
        set_field(lines, "状态", "⏸暂停")
    if dec.get("卡在"):
        set_field(lines, "卡在", dec["卡在"])
    elif act == "done":
        set_field(lines, "卡在", "无")
    if dec.get("下一步"):
        set_field(lines, "下一步", dec["下一步"])
    set_field(lines, "更新", now.strftime("%Y-%m-%d"))
    tag = {"done": "判完成", "drop": "判暂时放下", "update": "卡点更新"}[act]
    set_field(lines, "巡检", f"{now:%m-%d %H:%M} 自动{tag}：{dec.get('reason', '')}")
    return text.replace(old, "".join(lines), 1), True


def notify(msg):
    ps = ("Add-Type -AssemblyName System.Windows.Forms;$n=New-Object System.Windows.Forms.NotifyIcon;"
          "$n.Icon=[System.Drawing.SystemIcons]::Information;$n.Visible=$true;"
          "$n.ShowBalloonTip(10000,'案子巡检','%s',[System.Windows.Forms.ToolTipIcon]::Info);"
          "Start-Sleep 11;$n.Dispose()") % msg.replace("'", "")
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps])


def main():
    ap = argparse.ArgumentParser(description="在途案子半天巡检")
    ap.add_argument("--dry-run", action="store_true", help="只打印建议，不写回看板")
    ap.add_argument("--no-llm", action="store_true", help="只实查 MR，不调 claude 判断")
    a = ap.parse_args()
    now = datetime.datetime.now()
    today = now.date()
    token = os.environ.get("GITLAB_TAP4FUN_TOKEN") or os.environ.get("X3_GITLAB_TOKEN") or ""
    text = io.open(cb.BOARD, encoding="utf-8").read()
    _, cases = cb.parse(text)
    targets = [c for c in cases if cb.status_of(c) in CHECK_STATUS]

    cache, blocks, facts, ndocs = {}, [], {}, {}
    for c in targets:
        k = cb._key(c)
        mrs = [m for m in cb.mrs_of(c) if int(m) >= 1000]
        fl = [mr_line(m, fetch_mr(m, token, cache)) for m in mrs] if token else ["（无 GitLab token，未实查）"]
        facts[k] = fl
        d = cb.days_old(c, today)
        docs = entry_docs(c)
        ndocs[k] = len(docs)
        doc_txt = "".join(f"\n【入口文档新进展】{p}（改于 {mt:%m-%d %H:%M}）末尾节选：\n{t}\n" for p, mt, t in docs)
        blocks.append(f"### key={k}｜{c['title']}｜状态 {cb.status_of(c)}｜{d if d is not None else '?'} 天没更新\n"
                      f"MR 实查：{'；'.join(fl) if fl else '无'}\n原文：\n{''.join(c['raw'][1:])[:2500]}{doc_txt}")
    since = min((_case_day(c) for c in targets), default=now)
    since = max(since, now - datetime.timedelta(days=30)).strftime("%Y-%m-%dT00:00:00")
    try:
        mine = my_recent_commits(since[:10])
    except Exception as ex:
        mine = [f"（git log 失败：{ex}）"]
    blocks.append("## 用户近期的提交（x3-project 各远端分支，同标题去重，最新在前）\n" + "\n".join(mine))

    decisions, err = [], ""
    if not a.no_llm:
        try:
            decisions = run_claude(PROMPT.format(today=today, cases="\n\n".join(blocks)))
        except Exception as ex:
            err = str(ex)
    bykey = {cb._key(c): c for c in targets}
    decisions = [d for d in decisions if d.get("key") in bykey and d.get("action") in ("done", "drop", "update")]
    # drop 的「14 天没动」用代码卡死，不信模型数天数（10-29 首跑把 13 天判成 drop）
    decisions = [d for d in decisions if d["action"] != "drop"
                 or (cb.days_old(bykey[d["key"]], today) or 0) >= DROP_DAYS]

    applied, skipped = [], []
    if decisions and not a.dry_run:
        os.makedirs(BAK_DIR, exist_ok=True)
        shutil.copy2(cb.BOARD, os.path.join(BAK_DIR, f"project_case_board_{now:%Y%m%d_%H%M}.md"))
        for f in sorted(glob.glob(os.path.join(BAK_DIR, "project_case_board_*.md")))[:-KEEP_BAK]:
            os.remove(f)
        cur = io.open(cb.BOARD, encoding="utf-8").read()  # 调 claude 期间可能有人改过，以最新为准
        for d in decisions:
            cur, ok = apply(cur, bykey[d["key"]], d, now)
            (applied if ok else skipped).append(d)
        io.open(cb.BOARD, "w", encoding="utf-8").write(cur)
        cb.cmd_html(cb.parse(cur)[1], cb.OUT)

    name = {"done": "✅ 判完成", "drop": "⏸ 判暂时放下", "update": "🔄 卡点更新"}
    rep = [f"# 案子巡检 {now:%Y-%m-%d %H:%M}", "",
           f"巡检 {len(targets)} 个案子（在做/等人/暂停），实查 MR {len(cache)} 个；"
           f"{'dry-run 未写回' if a.dry_run else f'写回 {len(applied)} 条'}" + (f"；⚠ {err}" if err else ""), ""]
    for d in decisions:
        c = bykey[d["key"]]
        flag = "（块被改过，跳过）" if d in skipped else ""
        rep.append(f"- {name[d['action']]}｜{c['title']}{flag}：{d.get('reason', '')}")
        if d.get("卡在") or d.get("下一步"):
            rep.append(f"  - 卡在 → {d.get('卡在', '（不变）')}；下一步 → {d.get('下一步', '（不变）')}")
    if not decisions:
        rep.append("- 无变化")
    rep += ["", "## MR 实查明细", ""]
    for c in targets:
        fl = facts[cb._key(c)]
        if fl:
            rep.append(f"- {c['title']}：" + "；".join(fl))
    out = "\n".join(rep) + "\n"
    print(out)
    if not a.dry_run:
        os.makedirs(OUT_DIR, exist_ok=True)
        io.open(os.path.join(OUT_DIR, "案子巡检_latest.md"), "w", encoding="utf-8").write(out)
        io.open(os.path.join(OUT_DIR, f"案子巡检_{now:%Y%m%d_%H%M}.md"), "w", encoding="utf-8").write(out)
        if applied or err:
            cnt = {k: sum(1 for d in applied if d["action"] == k) for k in name}
            notify(f"完成 {cnt['done']}、放下 {cnt['drop']}、卡点更新 {cnt['update']}" + ("；巡检出错" if err else "")
                   + "。看板已刷新")


if __name__ == "__main__":
    main()
