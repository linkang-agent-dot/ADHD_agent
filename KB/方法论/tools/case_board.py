# -*- coding: utf-8 -*-
"""
在途案子状态板 —— 真源 = memory/project_case_board.md

  python case_board.py html      生成看板 HTML（默认 KB\产出-工具与可视化\案子状态板\案子状态板.html）
  python case_board.py archive   把「✅待归档」块整块移进 project_x3_closed_cases_index.md
  python case_board.py stats     命令行打印各状态计数 + 卡在用户的案子

为什么有它：在途状态原来塞在 MEMORY.md，天天变、挤占铁律的字符额度（上限 24980 会静默截断）。
2026-10-26 拆出：状态进 board，MEMORY 只留规则+指针。
2026-10-29 html 改成「功能台账」版式（demo x3-story-ledger）：统计卡 + 待办分组 + 吸顶多维筛选 + 可展开表格 + 每案「复制任务 prompt」。
"""
import io, os, re, sys, html, datetime, argparse, hashlib

MEM = r"C:\Users\linkang\.claude\projects\C--Users-linkang\memory"
BOARD = os.path.join(MEM, "project_case_board.md")
CLOSED = os.path.join(MEM, "project_x3_closed_cases_index.md")
OUT = r"C:\ADHD_agent\KB\产出-工具与可视化\案子状态板\案子状态板.html"
TOOL = r"C:\ADHD_agent\KB\方法论\tools\case_board.py"

STATUS_ORDER = ["⏳等人", "🔨在做", "⏸暂停", "📌参考", "✅待归档"]
STALE_DAYS = 7
FIELDS = ("状态", "卡在", "下一步", "入口", "更新", "原文", "备注", "巡检")
WHO_KEYS = ("用户", "Maintainer", "美术", "领导", "他人")
GITLAB_MR = "https://git.tap4fun.com/x3/x3-project/-/merge_requests/"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def parse(text):
    """返回 (head, cases)。case = {title, group, fields, raw}；raw 是整块原文，archive 用。"""
    lines = text.splitlines(keepends=True)
    head, cases, group, cur = [], [], "", None
    for ln in lines:
        if ln.startswith("## "):
            group = ln[3:].strip()
            if cur:
                cases.append(cur); cur = None
            if not cases:
                head.append(ln)
            continue
        if ln.startswith("### "):
            if cur:
                cases.append(cur)
            cur = {"title": ln[4:].strip(), "group": group or "未分组", "fields": {}, "raw": [ln]}
            continue
        if cur is None:
            if not cases:
                head.append(ln)
            continue
        cur["raw"].append(ln)
        m = re.match(r"- (\S+?):\s?(.*)$", ln.rstrip("\n"))
        if m and m.group(1) in FIELDS:
            cur["fields"][m.group(1)] = m.group(2).strip()
    if cur:
        cases.append(cur)
    return "".join(head), cases


def status_of(c):
    s = c["fields"].get("状态", "")
    for k in STATUS_ORDER:
        if k in s:
            return k
    return "🔨在做"


def days_old(c, today):
    try:
        d = datetime.date.fromisoformat(c["fields"].get("更新", "")[:10])
        return (today - d).days
    except Exception:
        return None


def who_of(c):
    """「卡在」归类：按 + 拆段取段首关键词；自由文本里含「待用户确认/点头」也算等用户。
    （原来按子串含「用户」判，「他人(只差部署热更，用户10-26)」会误判成等用户）"""
    s = c["fields"].get("卡在", "").strip()
    if not s or s.startswith("无"):
        return ["无"]
    got = []
    for part in re.split(r"\s*\+\s*", s):
        for k in WHO_KEYS:
            if part.startswith(k) and k not in got:
                got.append(k)
    if not got:
        got = ["用户"] if re.search(r"待用户|用户(确认|点头|拍板|定)", s) else ["其他"]
    return got


def extra_lines(c):
    """块里不属于标准字段的 bullet（如「🔄用户10-28…」这类追加记录）。"""
    out = []
    for ln in c["raw"][1:]:
        t = ln.strip()
        m = re.match(r"- (\S+?):", t)
        if not t or (m and m.group(1) in FIELDS):
            continue
        out.append(t[2:] if t.startswith("- ") else t)
    return out


def mrs_of(c):
    return sorted(set(re.findall(r"!(\d{3,5})", "".join(c["raw"]))), key=int)


def cmd_stats(cases):
    today = datetime.date.today()
    cnt = {k: 0 for k in STATUS_ORDER}
    for c in cases:
        cnt[status_of(c)] += 1
    print(" · ".join(f"{k} {v}" for k, v in cnt.items()))
    print("\n卡在用户：")
    for c in cases:
        if "用户" in who_of(c) and status_of(c) != "✅待归档":
            print(f"  - {c['title']}：{c['fields'].get('卡在')}")
    print(f"\n超过 {STALE_DAYS} 天没更新（在做/等人）：")
    for c in cases:
        d = days_old(c, today)
        if status_of(c) in ("🔨在做", "⏳等人") and d is not None and d > STALE_DAYS:
            print(f"  - {c['title']}（{d} 天）")


def cmd_archive(head, cases, text):
    done = [c for c in cases if status_of(c) == "✅待归档"]
    if not done:
        print("没有 ✅待归档 的块"); return
    today = datetime.date.today().isoformat()
    add = [f"\n## {today} 从案子状态板归档\n"]
    for c in done:
        add.append(f"- {c['title']} — {c['fields'].get('原文', '')}\n")
    with io.open(CLOSED, "a", encoding="utf-8") as f:
        f.write("".join(add))
    new = text
    for c in done:
        new = new.replace("".join(c["raw"]), "", 1)
    with io.open(BOARD, "w", encoding="utf-8") as f:
        f.write(new)
    print(f"已归档 {len(done)} 块 → {CLOSED}")


MARK = {"done": ("✅待归档", "用户手动标完成"), "drop": ("⏸暂停", "用户手动标暂时放下"), "doing": ("🔨在做", "用户手动恢复在做")}


def cmd_mark(cases, text, keys_by_act):
    """看板网页上勾的「完成 / 放下 / 恢复」一键写回。key=看板行的 data-k（c+md5 前 8 位），也接受案子标题子串。
    10-29 用户：很多其实做完了 / 暂时丢了，进度显示不对 —— 巡检只看得到 GitLab 和文档，用户口头定的只能这样补。"""
    now = datetime.datetime.now()
    hit = []
    for act, keys in keys_by_act.items():
        st, note = MARK[act]
        for k in keys:
            m = [c for c in cases if _key(c) == k or (not k.startswith("c") or len(k) != 9) and k in c["title"]]
            if len(m) != 1:
                print(f"⚠ 「{k}」匹配到 {len(m)} 个案子，跳过"); continue
            c = m[0]
            old = "".join(c["raw"])
            lines = [ln if ln.endswith("\n") else ln + "\n" for ln in c["raw"]]
            def put(name, val, after_upd=False):
                for i, ln in enumerate(lines):
                    if ln.startswith(f"- {name}:"):
                        lines[i] = f"- {name}: {val}\n"; return
                idx = next((i for i, ln in enumerate(lines) if ln.startswith("- 更新:")), len(lines))
                lines.insert(min(idx + (1 if after_upd else 0), len(lines)), f"- {name}: {val}\n")
            put("状态", st)
            if act == "done":
                put("卡在", "无")
            put("更新", now.strftime("%Y-%m-%d"))
            put("巡检", f"{now:%m-%d %H:%M} {note}", after_upd=True)
            text = text.replace(old, "".join(lines), 1)
            hit.append(f"{st} {c['title']}")
    with io.open(BOARD, "w", encoding="utf-8") as f:
        f.write(text)
    print("\n".join(hit) or "没有改动")
    cmd_html(parse(text)[1], OUT)


CSS = """
:root{color-scheme:light dark;--bg:#fbfaf7;--fg:#1f1e1c;--mut:#6b6862;--line:#e3e0d8;--panel:#fff;--acc:#2f6fdb}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1c1b19;--fg:#ecebe7;--mut:#a39f97;--line:#3a3833;--panel:#262522;--acc:#7aa7ff}}
:root[data-theme="dark"]{--bg:#1c1b19;--fg:#ecebe7;--mut:#a39f97;--line:#3a3833;--panel:#262522;--acc:#7aa7ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.7 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:1180px;margin:0 auto;padding:32px 16px 80px}a{color:var(--acc)}code{font-size:12.5px}
h1{font-size:28px;margin:0 0 4px}.sub{color:var(--mut);margin:0 0 18px}.mut{color:var(--mut);font-size:13px}
.s-0{--c:#b5651d}.s-1{--c:#2f6fdb}.s-2{--c:#9a968e}.s-3{--c:#7a5cc0}.s-4{--c:#2e8b57}.w-u{--c:#c0392b}.w-o{--c:#6b6862}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin-bottom:14px}
.tile,.box,.todo{background:var(--panel);border:1px solid var(--line);border-radius:10px}.tile{padding:12px 14px}
.tile.click{cursor:pointer}.tile.click:hover{border-color:var(--acc)}.num{font-variant-numeric:tabular-nums}
.tile .num{font-size:28px;font-weight:600}.lbl{font-weight:600}
.todos{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:10px;margin-bottom:6px}
.todo{padding:10px 14px}.todo h3{font-size:15px;margin:0}.todo p{margin:0 0 4px}.todo ul{margin:0;padding-left:18px;font-size:14px;word-break:break-all}
.bar{position:sticky;top:0;z-index:2;background:var(--bg);padding:10px 0 8px;border-bottom:1px solid var(--line);margin-top:12px}
.top{display:flex;gap:10px;align-items:center}#q{flex:1;min-width:0;padding:8px 10px;border:1px solid var(--line);border-radius:8px;
background:var(--panel);color:var(--fg);font-size:14px}.clr{border:1px solid var(--line);background:var(--panel);color:var(--fg);
border-radius:8px;padding:6px 10px;cursor:pointer}.fg{display:flex;flex-wrap:wrap;gap:5px;align-items:center;margin-top:6px}
.fl{flex:0 0 68px;font-size:12px;color:var(--mut)}.fg button{border:1px solid var(--line);background:var(--panel);color:var(--fg);
border-radius:13px;padding:2px 9px;font-size:12.5px;cursor:pointer}.fg button i{font-style:normal;color:var(--mut)}
.fg button.on{background:var(--acc);border-color:var(--acc);color:#fff}.fg button.on i{color:#fff}.fg button.zero{opacity:.4}
.tw{overflow-x:auto}.mx{width:100%;border-collapse:collapse;margin-top:6px;font-size:14px}.mx th{text-align:left;
font-size:12px;color:var(--mut);border-bottom:1px solid var(--line);padding:6px 8px;white-space:nowrap}
.mx td{border-bottom:1px solid var(--line);padding:7px 8px;vertical-align:top}.mx .num{text-align:right;white-space:nowrap}
tr.st{cursor:pointer}tr.st:hover,tr.st.open{background:var(--panel)}.nm{font-weight:600}.nx{max-width:420px;font-size:13.5px}
.sort{cursor:pointer}.pill{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px;white-space:nowrap;margin:0 4px 2px 0;
color:var(--c);background:color-mix(in srgb,var(--c) 14%,transparent)}.old{color:#c0392b;font-weight:600}
tr.dt>td{background:var(--panel);padding:4px 8px 12px}.vbox{border-left:3px solid var(--c);padding:6px 10px;margin:8px 0;
background:color-mix(in srgb,var(--c) 8%,transparent);font-size:14px;word-break:break-all}.vbox b{color:var(--c);margin-right:6px}
.row{display:flex;gap:10px;padding:6px 0 0;align-items:baseline}.row>b{flex:0 0 60px;font-size:13px;color:var(--mut)}.row>div{min-width:0;word-break:break-all}
.chip{display:inline-block;margin:0 6px 6px 0;padding:2px 9px;border:1px solid var(--line);border-radius:12px;font-size:13px;
text-decoration:none}.chip.dir{font-family:Consolas,monospace;font-size:12px}.dl{margin:4px 0 6px;padding-left:20px;font-size:13px;word-break:break-all}.dl li{margin:2px 0}
.sub2{padding:2px 0 4px}.sub2>summary{cursor:pointer;color:var(--mut);font-size:13px}a.mr{text-decoration:none;font-family:Consolas,monospace}
footer{margin-top:30px;color:var(--mut);font-size:12px;word-break:break-all}
.cpy{margin-left:6px;border:1px solid var(--acc);background:transparent;color:var(--acc);border-radius:10px;font-size:11.5px;
padding:0 7px;cursor:pointer;white-space:nowrap;line-height:18px}.cpy:hover{background:var(--acc);color:#fff}
.task>summary{color:var(--acc)}.upd{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap;margin:-8px 0 14px}
.cpy.big{font-size:13px;padding:4px 12px;line-height:20px;margin:0}.pbar{display:flex;gap:8px;align-items:center;margin:6px 0}.pbar .cpy{margin:0;font-size:13px;padding:2px 10px}
.prompt{white-space:pre-wrap;font-size:12.5px;line-height:1.6;max-height:420px;overflow:auto;border:1px solid var(--line);background:var(--bg);padding:10px;border-radius:6px}
.mk{white-space:nowrap}.mkb{border:1px solid var(--line);background:var(--panel);color:var(--mut);border-radius:10px;font-size:11.5px;
padding:0 6px;margin:0 2px 2px 0;cursor:pointer;line-height:18px}.mkb:hover{border-color:var(--acc);color:var(--acc)}
.mkb.on{background:var(--acc);border-color:var(--acc);color:#fff}
#mkbar{position:fixed;right:16px;bottom:16px;z-index:5;display:flex;gap:8px;align-items:center;flex-wrap:wrap;background:var(--panel);
border:1px solid var(--acc);border-radius:10px;padding:8px 12px;box-shadow:0 4px 16px rgba(0,0,0,.15);font-size:13px}#mkbar[hidden]{display:none}
#toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);background:var(--fg);color:var(--bg);padding:8px 16px;
border-radius:8px;font-size:14px;opacity:0;transition:opacity .2s;pointer-events:none;z-index:9}#toast.on{opacity:.92}
@media(max-width:640px){.fl{flex-basis:100%}.hide-s{display:none}h1{font-size:22px}.todos{grid-template-columns:1fr}}
"""

JS = r"""
const rows=[...document.querySelectorAll('tr.st')],sel={};
function vals(r,g){return r.dataset[g].split('|')}
function match(r,skip){const q=document.getElementById('q').value.trim().toLowerCase().replace(/^!/,'');
if(q&&!r.dataset.text.includes(q))return false;for(const g in sel){if(g===skip||!sel[g].size)continue;
if(![...sel[g]].some(x=>vals(r,g).includes(x)))return false}return true}
function filt(){let n=0;rows.forEach(r=>{const ok=match(r);r.hidden=!ok;if(!ok)r.nextElementSibling.hidden=true;else if(r.classList.contains('open'))r.nextElementSibling.hidden=false;n+=ok});
document.getElementById('hit').textContent=n+' / '+rows.length;
document.querySelectorAll('.fg button').forEach(b=>{const g=b.dataset.g,v=b.dataset.v;
const c=rows.filter(r=>match(r,g)&&vals(r,g).includes(v)).length;
b.querySelector('i').textContent=c;b.classList.toggle('zero',!c&&!b.classList.contains('on'))})}
function pick(b){const g=b.dataset.g;sel[g]=sel[g]||new Set();b.classList.toggle('on');
b.classList.contains('on')?sel[g].add(b.dataset.v):sel[g].delete(b.dataset.v);filt()}
function clr(){for(const g in sel)sel[g].clear();document.querySelectorAll('.fg button.on').forEach(b=>b.classList.remove('on'));document.getElementById('q').value='';filt()}
function quick(q){clr();const[g,v]=q.split(':');const b=document.querySelector(`.fg button[data-g="${g}"][data-v="${v}"]`);if(b)pick(b);document.querySelector('.bar').scrollIntoView()}
function tog(r){r.classList.toggle('open');r.nextElementSibling.hidden=!r.classList.contains('open')}
function go(k){clr();const r=document.querySelector(`tr.st[data-k="${k}"]`);if(!r)return;if(!r.classList.contains('open'))tog(r);r.scrollIntoView({block:'center'})}
let dir={};function srt(k){dir[k]=-(dir[k]||1);const tb=document.getElementById('tb');
rows.slice().sort((a,b)=>((+a.dataset[k])-(+b.dataset[k]))*dir[k]).forEach(r=>{const d=r.nextElementSibling;tb.appendChild(r);tb.appendChild(d)})}
function toast(m){const t=document.getElementById('toast');t.textContent=m;t.classList.add('on');clearTimeout(t._h);t._h=setTimeout(()=>t.classList.remove('on'),1800)}
function cp(e,k){e.stopPropagation();e.preventDefault();const t=document.getElementById('p-'+k).textContent;
const row=document.querySelector(`tr.st[data-k="${k}"] .nm`);
const done=()=>toast(row?'已复制「'+row.textContent+'」的任务 prompt':'已复制「过看板」prompt');
const legacy=()=>{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();
try{document.execCommand('copy');done()}catch(_){toast('复制失败，请展开详情手动复制')}a.remove()};
if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t).then(done,legacy);else legacy()}
const marks={};
function mk(e,b,k){e.stopPropagation();b.parentElement.querySelectorAll('.mkb').forEach(x=>{if(x!==b)x.classList.remove('on')});
b.classList.toggle('on');if(b.classList.contains('on'))marks[k]=b.dataset.a;else delete marks[k];mkui()}
function mkui(){const c={done:0,drop:0,doing:0};Object.values(marks).forEach(a=>c[a]++);
document.getElementById('mkbar').hidden=!Object.keys(marks).length;
document.getElementById('mkn').textContent=`已选：完成 ${c.done} · 放下 ${c.drop} · 恢复 ${c.doing}`}
function mkclr(){for(const k in marks)delete marks[k];document.querySelectorAll('.mkb.on').forEach(b=>b.classList.remove('on'));mkui()}
function mkcopy(){const g={done:[],drop:[],doing:[]};for(const k in marks)g[marks[k]].push(k);
let t='python "TOOLPATH" mark';for(const a in g)if(g[a].length)t+=` --${a} ${g[a].join(',')}`;
const ok=()=>toast('已复制：在 Claude 对话框输入 ! 再粘贴回车，或在终端运行');
const legacy=()=>{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();
try{document.execCommand('copy');ok()}catch(_){toast('复制失败')}a.remove()};
if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t).then(ok,legacy);else legacy()}
filt();if(location.hash)go(location.hash.slice(1))
"""


def _key(c):
    return "c" + hashlib.md5(c["title"].encode("utf-8")).hexdigest()[:8]


def _rich(t):
    """转义 + 反引号本机路径变 chip 链接（KB\\ 前缀补全成 C:\\ADHD_agent\\KB\\）+ !MR 号变链接。"""
    e = html.escape
    out, pos = [], 0
    for m in re.finditer(r"`([^`]+)`|!(\d{3,5})", t):
        out.append(e(t[pos:m.start()]))
        if m.group(1):
            p = m.group(1)
            full = ("C:\\ADHD_agent\\" + p) if p.startswith("KB\\") else p
            if re.fullmatch(r"[A-Za-z]:\\[^ ]+", full):
                out.append(f'<a class="chip dir" href="file:///{e(full.replace(chr(92), "/"))}" target="_blank">{e(p)}</a>')
            else:
                out.append(f'<code>{e(p)}</code>')
        else:
            out.append(f'<a class="mr" href="{GITLAB_MR}{m.group(2)}" target="_blank" onclick="event.stopPropagation()">!{m.group(2)}</a>')
        pos = m.end()
    out.append(e(t[pos:]))
    return "".join(out)


def _prompt(c, st, who, d):
    f = c["fields"]
    mrs = mrs_of(c)
    L = [f"任务：推进在途案子「{c['title']}」（看板状态：{st}，卡在：{'/'.join(who)}）", "",
         "背景",
         f"- 真源：{BOARD} 里「### {c['title']}」整块，先读全块（比下面摘要全）；MEMORY.md 不写在途状态。",
         f"- 分组：{c['group']}；最近更新 {f.get('更新', '?')}" + (f"（{d} 天前）" if d is not None else "")]
    for k in ("卡在", "下一步", "入口", "备注"):
        if f.get(k):
            L.append(f"- {k}：{f[k]}")
    if mrs:
        L.append("- 涉及 MR：" + " ".join("!" + m for m in mrs) + "（x3-project，GitLab project 2859）")
    L += ["", "要做的事",
          "1. 先实查现状再动手：上面 MR 逐个查 state/target_branch/merged_at（单个返回 500 = 卡死 MR，走 x3-config-mr 重做）；涉及分支先 fetch 看 tip，结论带 commit 号。",
          "2. 按「下一步」推进；需要用户拍板的点列成选项问用户，不代答。",
          f"3. 收尾：只改该块的 状态/卡在/下一步/更新 日期；闭环改「✅待归档」；然后跑 python {TOOL} html。",
          "",
          "禁区：部署 / 热更 / 合 MR / 发邮件等生产操作先报再动；不改其他案子的块。",
          "停止：实查结果和看板记录对不上（已合当未合、单已撤回等）时，先报实查结果再继续。"]
    return "\n".join(L)


def _refresh_prompt(cases):
    open_cases = [c for c in cases if status_of(c) in ("⏳等人", "🔨在做")]
    mrs = sorted({m for c in open_cases for m in mrs_of(c)}, key=int)
    return "\n".join([
        f"任务：过一遍「在途案子状态板」（生成于 {datetime.datetime.now():%Y-%m-%d %H:%M}）", "",
        "背景",
        f"- 真源：{BOARD}；看板 HTML：{OUT}；脚本 {TOOL}。",
        f"- 在做/等人共 {len(open_cases)} 个案子，正文里提到的 MR {len(mrs)} 个：" + " ".join("!" + m for m in mrs),
        "", "要做的事",
        "1. 批量实查上面 MR：GitLab project 2859 /merge_requests/<iid> 取 state/target_branch/merged_at；",
        "2. 对照看板逐块改：已合当未合、已关当在等、单已撤回的，改 状态/卡在/下一步/更新；闭环的改「✅待归档」；",
        f"3. 超 {STALE_DAYS} 天没动的案子逐个判断：仍在做 / 改⏸暂停 / 已闭环；",
        "4. 跑 case_board.py html 重新生成；回复里列出：状态变化、新增需要用户拍板的事。",
        "", "禁区：只改看板真源；不合 MR、不部署、不发外部消息。"])


def mk_btns(k, st):
    """完成 / 放下 / 恢复：网页上勾选，右下角复制一条 case_board.py mark 命令回写看板。"""
    if st == "✅待归档":
        opts = [("doing", "↺恢复")]
    elif st == "⏸暂停":
        opts = [("done", "✓完成"), ("doing", "↺恢复")]
    else:
        opts = [("done", "✓完成"), ("drop", "⏸放下")]
    return "".join(f'<button class="mkb" data-a="{a}" onclick="mk(event,this,\'{k}\')">{t}</button>' for a, t in opts)


def cmd_html(cases, out):
    today = datetime.date.today()
    e = html.escape
    info = []  # (case, 状态, 卡在归类, 天数, 是否过期, key)
    for c in cases:
        st, d = status_of(c), days_old(c, today)
        stale = st in ("🔨在做", "⏳等人") and d is not None and d > STALE_DAYS
        info.append((c, st, who_of(c), d, stale, _key(c)))
    live = [x for x in info if x[1] != "✅待归档"]
    n_user = [x for x in live if "用户" in x[2]]
    n_wait = [x for x in live if x[1] == "⏳等人"]
    n_stale = sorted([x for x in live if x[4]], key=lambda x: -x[3])
    n_done = [x for x in info if x[1] == "✅待归档"]

    def li(x, note):
        short = note[:40] + ("…" if len(note) > 40 else "")
        return (f'<li><a href="#{x[5]}" onclick="go(\'{x[5]}\');return false">{e(x[0]["title"])}</a>'
                f'<span class="mut"> {e(short)}</span> '
                f'<button class="cpy" onclick="cp(event,\'{x[5]}\')" title="复制一套可直接开新任务的 prompt">复制任务</button></li>')

    def todo(title, desc, xs, note):
        if not xs:
            return ""
        return (f'<div class="todo"><h3>{title} <span class="mut">{len(xs)}</span></h3><p class="mut">{desc}</p><ul>'
                + "".join(li(x, note(x)) for x in xs) + '</ul></div>')

    todos = (todo("等你拍板", "「卡在」里有用户，后面是卡点原文", n_user, lambda x: x[0]["fields"].get("卡在", ""))
             + todo(f"超 {STALE_DAYS} 天没动", "在做 / 等人的案子，后面是天数和状态", n_stale, lambda x: f"{x[3]} 天 · {x[1]}")
             + todo("等别人", "等 Maintainer / 他人 / 美术 / 领导，后面是卡点", [x for x in n_wait if "用户" not in x[2]],
                    lambda x: x[0]["fields"].get("卡在", ""))
             + todo("✅ 待归档", "周五周报任务会自动 archive；也可手动跑 case_board.py archive", n_done,
                    lambda x: x[0]["fields"].get("更新", "")))

    tiles = (f'<div class="tile"><div class="num">{len(live)}</div><div class="lbl">个在途案子</div><div class="mut">另有待归档 {len(n_done)} 个</div></div>'
             f'<div class="tile click" onclick="quick(\'who:用户\')"><div class="num">{len(n_user)}</div><div class="lbl">个等你拍板</div><div class="mut">卡在里有「用户」</div></div>'
             f'<div class="tile click" onclick="quick(\'st:⏳等人\')"><div class="num">{len(n_wait)}</div><div class="lbl">个等人</div><div class="mut">Maintainer / 他人 / 美术</div></div>'
             f'<div class="tile click" onclick="quick(\'fresh:超{STALE_DAYS}天\')"><div class="num">{len(n_stale)}</div><div class="lbl">个超 {STALE_DAYS} 天没动</div><div class="mut">在做 / 等人</div></div>'
             f'<div class="tile click" onclick="quick(\'st:🔨在做\')"><div class="num">{sum(1 for x in live if x[1] == "🔨在做")}</div><div class="lbl">个在做</div><div class="mut">自己推进中</div></div>')

    def fg(label, g, vs):
        return (f'<div class="fg"><span class="fl">{label}</span>'
                + "".join(f'<button data-g="{g}" data-v="{e(v)}" onclick="pick(this)">{e(v)} <i></i></button>' for v in vs) + '</div>')
    groups = list(dict.fromkeys(x[0]["group"] for x in info))
    whos = [w for w in WHO_KEYS + ("其他", "无") if any(w in x[2] for x in info)]
    bar = ('<nav class="bar"><div class="top"><input id="q" placeholder="搜案子名、卡点、路径或 MR 号（如 4432）…" oninput="filt()">'
           '<span id="hit" class="mut"></span><button class="clr" onclick="clr()">清除筛选</button></div>'
           + fg("分组", "grp", groups) + fg("状态", "st", STATUS_ORDER) + fg("卡在", "who", whos)
           + fg("新鲜度", "fresh", [f"{STALE_DAYS}天内", f"超{STALE_DAYS}天"]) + '</nav>')

    trs = []
    for c, st, who, d, stale, k in sorted(info, key=lambda x: (STATUS_ORDER.index(x[1]), -(x[3] or 0))):
        f = c["fields"]
        si = STATUS_ORDER.index(st)
        mrs = mrs_of(c)
        text = " ".join([c["title"], c["group"], "".join(c["raw"])] + mrs).lower()
        whop = "".join(f'<span class="pill {"w-u" if w == "用户" else "w-o"}">{e(w)}</span>' for w in who if w != "无") or '<span class="mut">—</span>'
        nx = f.get("下一步", "")
        dcell = f'<span class="{"old" if stale else ""}">{d}</span>' if d is not None else "—"
        trs.append(
            f'<tr class="st" data-k="{k}" data-grp="{e(c["group"])}" data-st="{st}" data-who="{e("|".join(who))}" '
            f'data-fresh="{f"超{STALE_DAYS}天" if stale else f"{STALE_DAYS}天内"}" '
            f'data-upd="{(today - datetime.timedelta(days=d)).toordinal() if d is not None else 0}" '
            f'data-age="{d if d is not None else -1}" data-text="{e(text)}" onclick="tog(this)">'
            f'<td><div class="nm">{e(c["title"])}</div><div class="mut">{e(c["group"])}</div></td>'
            f'<td><span class="pill s-{si}">{st}</span></td><td>{whop}</td>'
            f'<td class="nx hide-s">{e(nx[:90])}{"…" if len(nx) > 90 else ""}</td>'
            f'<td class="num">{e(f.get("更新", "")[5:10]) or "—"}</td><td class="num">{dcell}</td>'
            f'<td class="mk">{mk_btns(k, st)}</td></tr>')
        det = [f'<div class="vbox s-{si}"><b>下一步</b>{_rich(nx) or "（未写）"}</div>',
               f'<details class="sub2 task"><summary>推进任务 prompt</summary><div class="pbar">'
               f'<button class="cpy" onclick="cp(event,\'{k}\')">复制这套 prompt</button>'
               f'<span class="mut">粘贴到新会话即可开工；收尾会回写看板</span></div>'
               f'<pre class="prompt" id="p-{k}">{e(_prompt(c, st, who, d))}</pre></details>']
        for fk in ("巡检", "卡在", "入口", "备注"):
            if f.get(fk):
                det.append(f'<div class="row"><b>{fk}</b><div>{_rich(f[fk])}</div></div>')
        if mrs:
            det.append('<div class="row"><b>MR</b><div>' + "".join(
                f'<a class="chip" href="{GITLAB_MR}{m}" target="_blank">!{m}</a>' for m in mrs) + '</div></div>')
        ex = extra_lines(c)
        if ex:
            det.append(f'<details class="sub2"><summary>追加记录 {len(ex)} 条</summary><ul class="dl">'
                       + "".join(f'<li>{_rich(x)}</li>' for x in ex) + '</ul></details>')
        if f.get("原文"):
            det.append(f'<details class="sub2"><summary>搬家时 MEMORY 原文</summary><div class="mut">{_rich(f["原文"])}</div></details>')
        trs.append(f'<tr class="dt" hidden><td colspan="7">{"".join(det)}</td></tr>')

    page = (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>案子状态板</title><style>{CSS}</style></head><body><main>'
        '<header><h1>在途案子状态板</h1><p class="sub">每个在途案子一行：状态、卡在谁、下一步、入口。点一行展开详情和推进 prompt；可按案子名、路径或 MR 号搜索。</p></header>'
        f'<div class="upd"><span class="mut">生成于 {datetime.datetime.now():%Y-%m-%d %H:%M} · 状态按看板原文判定，动手前仍需实查 MR / 分支</span>'
        '<button class="cpy big" onclick="cp(event,\'__refresh__\')" title="复制一套批量实查 MR 并刷新看板的 prompt">复制「过看板」prompt</button>'
        f'<pre class="prompt" id="p-__refresh__" hidden>{e(_refresh_prompt(cases))}</pre></div>'
        f'<section class="tiles">{tiles}</section><section class="todos">{todos}</section>{bar}'
        '<div class="tw"><table class="mx"><thead><tr><th>案子</th><th>状态</th><th>卡在</th><th class="hide-s">下一步</th>'
        '<th class="num sort" onclick="srt(\'upd\')">更新 ↕</th><th class="num sort" onclick="srt(\'age\')">天 ↕</th><th>标记</th></tr></thead>'
        f'<tbody id="tb">{"".join(trs)}</tbody></table></div>'
        f'<footer>真源 {e(BOARD)} · 生成脚本 {e(TOOL)} html · 闭环案子见 project_x3_closed_cases_index.md · MR 链接指向 x3-project</footer>'
        '</main><div id="mkbar" hidden><span id="mkn"></span><button class="cpy big" onclick="mkcopy()">复制标记命令</button>'
        '<button class="clr" onclick="mkclr()">清空</button></div><div id="toast"></div>'
        f'<script>{JS.replace("TOOLPATH", TOOL.replace(chr(92), "/"))}</script></body></html>')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, "w", encoding="utf-8") as fp:
        fp.write(page)
    print(out)


def main():
    ap = argparse.ArgumentParser(description="在途案子状态板")
    ap.add_argument("cmd", choices=["html", "archive", "stats", "mark"])
    ap.add_argument("-o", "--out", default=OUT, help="html 输出路径")
    for act in MARK:
        ap.add_argument(f"--{act}", default="", help=f"mark 用：逗号分隔的案子 key（看板行 data-k）或标题子串 → {MARK[act][0]}")
    a = ap.parse_args()
    text = io.open(BOARD, encoding="utf-8").read()
    head, cases = parse(text)
    if a.cmd == "mark":
        cmd_mark(cases, text, {act: [k.strip() for k in getattr(a, act).split(",") if k.strip()] for act in MARK})
    elif a.cmd == "html":
        cmd_html(cases, a.out)
    elif a.cmd == "stats":
        cmd_stats(cases)
    else:
        cmd_archive(head, cases, text)


if __name__ == "__main__":
    main()
