# -*- coding: utf-8 -*-
"""X3 配置审查 —— 从清单原文拼出逐条台账 + 子代理提示词（不经过主会话转述）。

用法：
  python build_review.py --group 149,172 [--ao 101352,109301] [--ref origin/dev_festival] [--out <目录>] [--parts 4]
产出（--out，默认 KB\\_自动流水\\配置审查\\<时间>\\）：
  ledger_partN.csv   逐条台账，列：条目ID,来源,条目原文,结论,证据   （子代理只填后两列）
  prompt_partN.md    派给第 N 个子代理的提示词（原样转发，禁止改写/删减）
  precheck.md        机检报告（precheck.py 原样输出，台账里 PC-* 行已预填）
  meta.json          范围/来源/条数，verify_ledger.py 用它核对没被删行
"""
import argparse, csv, datetime, io, json, os, re, subprocess, sys

csv.field_size_limit(10 ** 7)
HOME = os.path.expanduser('~')
PRECHECK = os.path.join(HOME, r'.claude\skills\x3-festival-precheck')
SOURCES = {   # 改清单位置只改这里；新增一份清单 = 加一项 + 写 extract
    'must-check': r'C:\ADHD_agent\.cursor\x3-config-library\must-check.md',
    'bug-lib': os.path.join(PRECHECK, r'references\bug_library_by_type.md'),
    'bug-index': os.path.join(PRECHECK, r'references\_bug_index.md'),
    'precheck-list': os.path.join(PRECHECK, r'references\checklist.md'),
    'gate-config': r'C:\ADHD_agent\.claude\quality-gate\config-checklist.md',
    'gate-festival': r'C:\ADHD_agent\.claude\quality-gate\festival-review-checklist.md',
}
REPO = r'C:\x3-project'


def rd(p):
    return io.open(p, encoding='utf-8').read()


def clean(s):
    return re.sub(r'\s+', ' ', s).strip()[:400]


# ---------- 各清单抽条目（每条 = 台账一行） ----------

def ex_must_check(txt):
    out, sec = [], ''
    for line in txt.splitlines():
        if line.startswith('## '):
            sec = clean(line[3:])[:30]
            continue
        if re.match(r'^- ', line) or re.match(r'^\|\s*\S', line) and not re.match(r'^\|\s*[-:]+\s*\|', line):
            t = clean(line.lstrip('-| '))
            if len(t) > 12 and not t.startswith('---'):
                out.append('[%s] %s' % (sec, t))
    return out


def ex_checkbox(txt):
    return [clean(l[6:]) for l in txt.splitlines() if l.startswith('- [ ]')]


def ex_bug_lib(txt, types):
    out, fam_on = [], False
    for line in txt.splitlines():
        m = re.match(r'^## (G-\d+ .*)', line)
        if m:
            out.append('通用 ' + clean(m.group(1)))
            continue
        m = re.match(r'^## (.+?)（ActvType ([\d/]+)）', line)
        if m:
            fam_on = bool(types & set(m.group(2).split('/')))
            fam = m.group(1)
            continue
        if line.startswith('## ') or line.startswith('# '):
            fam_on = line.startswith('## ') and '其余' in line
            continue
        if fam_on and '**复查项**' in line:
            for it in line.split('**复查项**')[1].strip(' ：:').split('·'):
                if clean(it):
                    out.append('%s 复查项：%s' % (fam, clean(it)))
    return out


def ex_bug_index(txt, types):
    out, on, sec = [], False, ''
    for line in txt.splitlines():
        m = re.match(r'## (.+?)（(.+?)）', line)
        if m:
            sec, dim = m.group(1), m.group(2)
            on = '非ActvType' in dim or bool(types & set(dim.split('/')))
            continue
        m = re.match(r'- `(X3NEW-\d+)` (\S+) \[([AB])\] (.*)', line)
        if on and m:
            out.append('%s %s [%s] %s —— 在本次范围对应活动上重验（G-01：配置型修复不继承）' % (sec, m.group(1), m.group(3), clean(m.group(4))[:120]))
    return sorted(set(out))


def ex_gate(txt):
    out = []
    for line in txt.splitlines():
        m = re.match(r'^\| `([^`]+)` \| (block|warn) \| (.*)', line)
        if m:
            out.append('%s(%s)：%s' % (m.group(1), m.group(2), clean(m.group(3))))
        elif re.match(r'^- `[^`]+`（block）', line):
            out.append(clean(line[2:]))
    return out


# ---------- 范围 ----------

def scope(groups, aos, ref):
    raw = subprocess.run(['git', '-C', REPO, 'show', '%s:gdconfig/tsv/ActvOnline__ActvOnline.tsv' % ref],
                         capture_output=True).stdout.decode('utf-8', 'ignore')
    rows = list(csv.reader(io.StringIO(raw), delimiter='\t'))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == 'ID' and 'ItemRecycle' in r)
    col = {n: j for j, n in enumerate(rows[hi]) if n}
    picked = {r[0] for r in rows[hi + 1:] if r and r[0].isdigit() and
              (r[col['GroupId']] in groups or r[0] in aos)}
    # 随宿主开的子活动（ActvGroupSchedule 绑定）没有 GroupId，按组圈会漏（10-26 漏了扭蛋庆功积分 101044）⇒ 按绑定闭包补进来
    gs = subprocess.run(['git', '-C', REPO, 'show', '%s:gdconfig/tsv/ActvOnline__ActvGroupSchedule.tsv' % ref],
                        capture_output=True).stdout.decode('utf-8', 'ignore')
    bind = [(r[2], r[4]) for r in csv.reader(io.StringIO(gs), delimiter='\t')
            if len(r) > 4 and r[0].isdigit() and r[2].isdigit() and r[4].isdigit()]
    while True:
        add = {c for h, c in bind if h in picked and c not in picked}
        if not add:
            break
        picked |= add
    mine = [r for r in rows[hi + 1:] if r and r[0] in picked]
    return mine, col


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--group', default='')
    ap.add_argument('--ao', default='')
    ap.add_argument('--ref', default='origin/dev_festival')
    ap.add_argument('--out', default='')
    ap.add_argument('--parts', type=int, default=4)
    a = ap.parse_args()
    groups = {x for x in a.group.split(',') if x}
    aos = {x for x in a.ao.split(',') if x}
    if not groups and not aos:
        sys.exit('给 --group 或 --ao')
    subprocess.run(['git', '-C', REPO, 'fetch', '-q', 'origin', a.ref.replace('origin/', '')], capture_output=True)
    mine, col = scope(groups, aos, a.ref)
    if not mine:
        sys.exit('范围内 0 个活动：组号/AO 号或 ref 错了')
    types = {r[col['ActvType']] for r in mine}
    out = a.out or os.path.join(r'C:\ADHD_agent\KB\_自动流水\配置审查', datetime.datetime.now().strftime('%Y%m%d_%H%M'))
    os.makedirs(out, exist_ok=True)

    # 历史单索引新鲜度闸门：12-14 发现索引停在 10-26（旧 49 天），黑五/圣诞新单全没进台账，脚本也不提示
    cache = os.path.join(PRECHECK, r'scripts\_bug_cache.json')
    age = (datetime.datetime.now().timestamp() - os.path.getmtime(cache)) / 86400 if os.path.exists(cache) else 999
    if age > 7:
        print('历史单索引已旧 %.0f 天，自动重拉 Jira …' % age)
        r = subprocess.run([sys.executable, os.path.join(PRECHECK, r'scripts\bug_library.py'), '--refresh'])
        if r.returncode != 0:
            sys.exit('历史单索引重拉失败：不许拿旧索引拼台账（手动跑 bug_library.py --refresh 查原因）')
    print('历史单索引：Jira 拉取于 %s' % datetime.datetime.fromtimestamp(os.path.getmtime(cache)).strftime('%Y-%m-%d'))

    items = []
    for src, fn in (('must-check', lambda t: ex_must_check(t)),
                    ('precheck-list', lambda t: ex_checkbox(t)),
                    ('bug-lib', lambda t: ex_bug_lib(t, types)),
                    ('gate-config', lambda t: ex_gate(t)),
                    ('gate-festival', lambda t: ex_gate(t)),
                    ('bug-index', lambda t: ex_bug_index(t, types))):
        for i, t in enumerate(fn(rd(SOURCES[src])), 1):
            items.append(['%s-%03d' % (src, i), src, t, '', ''])

    # 机检：precheck.py 原样跑，结果预填（BLOCK=不通过 / OK=通过 / WARN 留给子代理判）
    pc = os.path.join(out, 'precheck.md')
    grp_arg = ','.join(sorted(groups | {r[col['GroupId']] for r in mine if r[col['GroupId']]}))
    # 只给 --ao 且活动没 GroupId（12-14 打飞艇 10072513）时 --group 为空，precheck 直接退出、机检整段静默丢失 ⇒ 改传 --ao（两者互斥）
    scope_arg = ['--group', grp_arg] if grp_arg else ['--ao', ','.join(r[0] for r in mine)]
    pr = subprocess.run([sys.executable, os.path.join(PRECHECK, r'scripts\precheck.py'), '--repo', REPO + r'\gdconfig']
                        + scope_arg + ['--ref', a.ref, '--client', REPO, '--out', pc], capture_output=True)  # --client: BG-01/SKIN-01/TITLE-* 读 LFS 图要工作区
    if not os.path.exists(pc):
        print('⚠ precheck.py 没出报告（exit %d）：%s' % (pr.returncode, pr.stderr.decode('utf-8', 'ignore')[-600:]))
    pre = []
    if os.path.exists(pc):
        for line in rd(pc).splitlines():
            m = re.match(r'^\| (🔴|🟡|✅) \| (.+?) \| (.*) \|$', line)
            if m:
                v = {'🔴': '不通过', '✅': '通过', '🟡': ''}[m.group(1)]
                pre.append(['PC-%03d' % (len(pre) + 1), 'precheck机检', clean(m.group(2)), v,
                            ('机检：' + clean(m.group(3))) if v else ''])
    else:
        pre.append(['PC-000', 'precheck机检', 'precheck.py 没跑出报告', '', ''])

    # 分片：机检行 + 各来源轮流分配，保证每片都混有各类条目
    n = max(1, a.parts)
    parts = [[] for _ in range(n)]
    for i, it in enumerate(items):
        parts[i % n].append(it)
    parts[0] = pre + parts[0]
    ao_list = '、'.join('%s(%s,T%s)' % (r[0], r[1][:16], r[col['ActvType']]) for r in mine)
    guide = rd(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'subagent_prompt.md'))
    for k, part in enumerate(parts, 1):
        lp = os.path.join(out, 'ledger_part%d.csv' % k)
        with io.open(lp, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['条目ID', '来源', '条目原文', '结论', '证据'])
            w.writerows(part)
        io.open(os.path.join(out, 'prompt_part%d.md' % k), 'w', encoding='utf-8').write(guide.format(
            ref=a.ref, groups=','.join(sorted(groups)) or '-', aos=ao_list, ledger=lp, n=len(part),
            precheck=pc, k=k, total=n))
    json.dump({'ref': a.ref, 'groups': sorted(groups), 'aos': sorted(r[0] for r in mine), 'types': sorted(types),
               'parts': n, 'rows': {('ledger_part%d.csv' % (k + 1)): len(p) for k, p in enumerate(parts)},
               'sources': SOURCES, 'built': datetime.datetime.now().isoformat(timespec='minutes')},
              io.open(os.path.join(out, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    by = {}
    for it in items:
        by[it[1]] = by.get(it[1], 0) + 1
    print('范围 %d 个活动（ActvType %s）' % (len(mine), ','.join(sorted(types))))
    print('条目 %d（机检预填 %d）：%s' % (len(items) + len(pre), len(pre), '，'.join('%s %d' % kv for kv in by.items())))
    print('产出目录：' + out)


if __name__ == '__main__':
    main()
