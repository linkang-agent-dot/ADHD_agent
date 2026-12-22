"""X3 本人提交定期审查：计划任务 X3CommitReview（每周二 20:00 / 周四 09:30）调用。

用户 2026-10-22：「每周二晚上、每周四早上都扫一下，有时候我忘记扫了」。
做法＝起一个无头 claude（cwd=家目录，带 CLAUDE.md+memory），只读审查「上次扫描以来」linkang 在 x3-project 各分支的提交，
按模块分路 + 跨分支一致性，结论写 KB\\_自动流水\\周提交审查\\周提交审查_<日期>.md，再用 x3_dingtalk_report.py 私聊发林康。
☠ 只读：不改表、不提 MR；修不修由用户在对话里拍板（范例＝10-22 那轮：纪念卡110少15张/L60重复行/109401漏同步）。
用法：python x3_commit_review_scan.py [--since 2026-10-19] [--dry]
"""
import datetime, json, os, pathlib, re, subprocess, sys

KB = pathlib.Path(r"C:\ADHD_agent\KB")
OUT_DIR = KB / "_自动流水" / "周提交审查"
STATE = pathlib.Path.home() / ".x3-commit-review.json"
CLAUDE = os.path.join(os.environ["APPDATA"], "npm", "node_modules", "@anthropic-ai", "claude-code", "bin", "claude.exe")
TIMEOUT_MIN = 100

PROMPT = """你在无人值守模式下做「X3 本人提交审查」，结果会钉钉私聊发给林康，由他回复哪些要修。全程**只读**：不改文件、不 commit/push/checkout、不提 MR。
范围：作者 linkang、{since} 之后，在 C:\\x3-project 的 origin/dev_festival、origin/dev、origin/qa、origin/master（先 `git -C C:\\x3-project fetch origin dev dev_festival qa master`；另有在用的节日分支如 dev_festival_11 也一起 fetch）上的非 merge 提交。
做法（照 2026-10-22 那轮）：
1. `git log --since={since} --author=linkang --no-merges` 列提交，按模块分组（猜酒杯/远航赛/大富翁/礼包/客户端代码…），提交少于 10 条就自己看，多了用 Agent 工具按模块并行派 2~4 个只读子代理。
2. 每个模块逐条看 diff，重点查：配置断链（Reward/Item/Pack/Task/DK/Text 引用不存在）；同一字段多次改后最终值和最新 commit 说明不一致；撤回不干净；数量合计不对（如纪念卡总投放≠满级张数、同组重复行）；给的东西值多少（见 2b）；新文案 16 语和占位符；客户端/服务端代码空引用与边界。宽表按表头英文字段名定位列，禁数列；Reward 只认 ItemID 不认备注。
2b. **数值对账（必做，2026-10-26 加：万圣勋章回收按钥匙价多补 1.41 亿钻；结构全对、数值没人查，克隆源本身就是错值）**：凡改了 Reward 道具/数量、Pack 内容、ItemRecycle 补偿、兑换价/限购的提交，判「这东西本身值多少、给出去多少」，不是「和谁一致」——①从道具用途现算单价（兑换币/勋章=兑换店换出物折钻÷消耗数；抽奖券/钥匙=锚点礼包售价÷张数；养成料查 memory reference_x3_roi_valuation），不许拿克隆源/上一期配置值当单价；②数量×单价，回收补偿高于单价必报；③会触发的人数×人均量×单价算总敞口（回收类用 dl_active_user_asset_balance_d 现查持有量），≥1000 万钻单列。证据写「道具 单价怎么算的 给出多少 敞口」。和克隆源一致不算通过理由。
3. 跨分支：`python C:\\ADHD_agent\\KB\\方法论\\tools\\x3_week_rows_crossbranch.py --since {since}` 找 df/dev/qa 漏同步；commit 说明写明「只改df/不修dev」的算有意。
4. 每条疑点必须拿 git show 实际证据验证；拿不准写「待核」。上一轮报过且没修的照报，标「上轮已报」。
输出：最后一条消息只输出下面这个块（中文、说人话、先结论）：
===REPORT===
# X3 提交审查 {today}（{since} 起，共 N 条提交）
一句话结论。
| # | 严重度 | 模块 | 问题 | 证据(commit/表:ID) | 建议修法 |
（按严重度排，最多 12 条；没问题就写「本轮未发现问题」）
已查无问题：一行列模块名。
===END===
"""


REVIEW=KB/'产出-工具与可视化/项目工作台/X3Night'
def fixed_prompt():
    text=(REVIEW/'固定三审清单.md').read_text(encoding='utf-8-sig')
    return '\n每次强制执行以下三轮，按本次实际覆盖的分支核对。每个编号在 ===REPORT=== 内单独一行，格式 C01 | 通过/不通过/未核/不适用 | 表ID、路径行号、提交或明确排除原因。最多12条限制只针对去重后问题，不能省略检查条目。已知事故同类要横扫，缺图缺版本写未核。DF 资产机检见同版本 X3Night/runs 对应目录 assets-check，缺失或错版不得沿用。\n'+text
def complete_review(body):
    ids=set(re.findall(r'\*\*([CKN]\d+)\*\*',fixed_prompt()))
    rows=re.findall(r'(?m)^\s*\|?\s*([CKN]\d+)\s*\|\s*(通过|不通过|未核|不适用)\s*\|\s*([^\r\n|]{3,})',body)
    return len(ids)>=44 and len(rows)==len(ids) and set(x[0] for x in rows)==ids

def out_text(path):
    raw = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    parts = []
    for line in raw.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "assistant":
            parts += [c.get("text", "") for c in d.get("message", {}).get("content", []) if c.get("type") == "text"]
    return "\n".join(parts) if parts else raw


def main():
    args = sys.argv[1:]
    now = datetime.datetime.now()
    st = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    if "--since" in args:
        since = args[args.index("--since") + 1]
    else:  # 上次扫描时间往前多盖 1 天防漏；首次默认 5 天
        last = st.get("last")
        base = datetime.datetime.fromisoformat(last) - datetime.timedelta(days=1) if last else now - datetime.timedelta(days=5)
        since = base.strftime("%Y-%m-%d")
    today = now.strftime("%Y-%m-%d")
    prompt = PROMPT.format(since=since, today=today) + fixed_prompt()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = OUT_DIR / ("_raw_%s.jsonl" % now.strftime("%Y%m%d_%H%M"))
    if "--dry" in args:
        print(prompt); return
    cmd = [CLAUDE, "-p", prompt, "--output-format", "stream-json", "--verbose", "--permission-mode", "bypassPermissions",
           "--settings", json.dumps({"hooks": {"Stop": []}})]
    env = dict(os.environ, X3_HEADLESS_LOOP="1")  # 收工闸门见此变量放行（同 BUG 闭环）
    with open(raw, "wb") as fo:
        try:
            subprocess.run(cmd, cwd=str(pathlib.Path.home()), stdout=fo, stderr=subprocess.STDOUT,
                           stdin=subprocess.DEVNULL, env=env, timeout=TIMEOUT_MIN * 60)
        except subprocess.TimeoutExpired:
            pass
    txt = out_text(raw)
    m = re.search(r"===REPORT===(.*?)===END===", txt, re.S)
    body = m.group(1).strip() if m else "# X3 提交审查 %s\n\n⚠️ 本轮没产出报告（超时或异常），原始输出：%s" % (today, raw)
    valid = bool(m and complete_review(body))
    if not valid: body="⚠️ 三审清单证据不完整，未通过验收，不推进扫描时间。\n"+body
    rep = OUT_DIR / ("周提交审查_%s.md" % now.strftime("%Y%m%d_%H%M"))
    rep.write_text(body + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(KB / "方法论" / "tools" / "x3_dingtalk_report.py"), str(rep),
                    "--title", "X3提交审查 %s" % today])
    if valid:
        st["last"] = now.isoformat(timespec="seconds")
        STATE.write_text(json.dumps(st), encoding="utf-8")
    print(rep)
    if not valid:sys.exit(2)


if __name__ == "__main__":
    main()
