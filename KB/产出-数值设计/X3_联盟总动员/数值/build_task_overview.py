# -*- coding: utf-8 -*-
"""公会远航赛 任务池总览 HTML（给用户过任务用）。
用法：python build_task_overview.py <输出html>   读 origin/dev_festival 的 ActvGuildRegattaTask / League / 主表。
同一任务（TaskType+参数）的普通/稀有/史诗三档并排；每池汇总品质抽中占比、内容类占比（按权重）、每抽期望积分。
"""
import csv
import html
import io
import os
import re
import subprocess
import sys
from collections import OrderedDict, defaultdict

REPO = r'C:\x3-project'
REF = os.environ.get('X3_TASK_REF', 'origin/dev_festival')  # 提 MR 前可指本地提交预览
BEFORE = os.environ.get('X3_TASK_BEFORE', 'd7a32c00a10^1')
DIFF_NOTE = os.environ.get('X3_TASK_DIFF_NOTE', '')
FINAL = bool(os.environ.get('X3_TASK_FINAL'))  # 确定版：只写现行数值，不出改动/对比/建议


def tsv(name):
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:gdconfig/tsv/{name}.tsv'], capture_output=True).stdout.decode('utf-8')
    rows = list(csv.reader(io.StringIO(raw), delimiter='\t'))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == 'ID')
    h = rows[hi]
    return [dict(zip(h, r)) for r in rows[hi + 1:] if r and r[0].isdigit()]


tasks = tsv('ActvGuildRegatta__ActvGuildRegattaTask')
import json as _json
import os as _os
_UV = {}
_uvp = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'task_unit_value_20261019.json')
if _os.path.exists(_uvp):
    for _it in _json.load(io.open(_uvp, encoding='utf-8'))['items']:
        _UV[(_it['TaskType'], _it.get('Parameter1') or '')] = _it


def unit_value(t):
    """每计数单位多少钻 + 方法；付费 901 = 档位美元×500（按 PackPrice 现查，Parameter1 是档 ID）。"""
    tt, p1 = t['TaskType'], t.get('Parameter1', '') or ''
    it = _UV.get((tt, p1)) or _UV.get((tt, '*')) or _UV.get((tt, ''))
    extra = {('444', '4'): (1000, 'M1-成交价（万能传奇信物 0.5 个/$；官方面值 5000）', '中'),
             ('440', '140033'): (500, 'M1-纯直购（同游票礼包 $1→1 张）', '中')}
    if (tt, p1) in extra:
        return extra[(tt, p1)]
    if tt == '901':
        return (PRICE.get(p1, 0) * 500, 'M4-付费', '高') if p1 in PRICE else (None, '', '')
    return (it['diamond_per_unit'], it['method'], it.get('confidence', '')) if it and it.get('diamond_per_unit') else (None, it['method'] if it else '', '')


_pp = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:gdconfig/tsv/Pack__PackPrice.tsv'], capture_output=True).stdout.decode('utf-8')
PRICE = {r[0]: int(r[1]) / 100 for r in csv.reader(io.StringIO(_pp), delimiter='	') if r and r[0].isdigit() and len(r) > 1 and r[1].isdigit()}  # 档 ID → 美元（表头是 Id 不是 ID）
leagues = tsv('ActvGuildRegatta__ActvGuildRegattaLeague')
main = tsv('ActvGuildRegatta__ActvGuildRegatta')[0]
sha = subprocess.run(['git', '-C', REPO, 'rev-parse', '--short', REF], capture_output=True, text=True).stdout.strip()

QN = {'1': '稀有', '2': '史诗', '3': '传说'}  # 用户口径：<150 稀有 / 150~249 史诗 / ≥250 传说
CN = {'1': 'A 活跃', '2': 'B 导流', '3': 'C 消费'}
FULL = {'0': '', '1': '建筑满级不能接', '2': '科研满级不能接'}

pools_use = defaultdict(list)
for lg in leagues:
    pools_use[lg['PersonalPool']].append(('个人', lg))
    pools_use[lg['UnionPool']].append(('联盟', lg))

POOL_ORDER = [
    ('9311', '个人任务池 · 青铜/白银/黄金'),
    ('9312', '联盟任务池 · 青铜/白银/黄金'),
    ('9313', '个人任务池 · 史诗/传说'),
    ('9314', '联盟任务池 · 史诗/传说'),
    (main['IceBreakPool'], f"破冰池（新参赛首 {main['IceBreakCount']} 个个人任务）"),
]


def fam_label(remark):
    return _fam_label(remark)


def _fam_label(remark):
    # 礼包价位已按池定死（$4.99 / $9.99），保留 $ 价，只把数量换成 N
    parts = re.split(r'(\$\d+(?:\.\d+)?)', remark or '')
    return ''.join(x if x.startswith('$') else re.sub(r'\d[\d,]*', 'N', x) for x in parts).strip()


def pool_section(pid, title):
    rows = [t for t in tasks if t['Pool'] == pid]
    if not rows:
        return ''
    wsum = sum(int(t['Weight'] or 0) for t in rows) or 1
    fams = OrderedDict()
    for t in rows:
        fams.setdefault((t['TaskType'], t['Parameter1'], t['Parameter2']), []).append(t)
    q_w, c_w = defaultdict(int), defaultdict(int)
    ev = 0.0
    for t in rows:
        w = int(t['Weight'] or 0)
        q_w[t['Quality']] += w
        c_w[t['ContentClass']] += w
        ev += w * int(t['Score'] or 0)
    ev /= wsum
    use = pools_use.get(pid, [])
    use_txt = '；'.join(f"{lg['Name']}{kind}：槽 {lg['PersonalSlots'] if kind == '个人' else lg['UnionSlots']}、"
                       f"每日刷新 {lg['PersonalRefreshLimit'] if kind == '个人' else lg['UnionRefreshLimit']} 次"
                       for kind, lg in use) or '破冰：前几个个人任务固定从这里抽'
    cards = [('任务种类', f'{len(fams)} 类 / {len(rows)} 条'), ('每抽期望积分', f'{ev:,.0f}')]
    cards += [(f'抽中{QN.get(q, q)}', f'{q_w[q] / wsum:.0%}') for q in sorted(q_w)]
    cards += [(CN.get(c, c), f'{c_w[c] / wsum:.0%}') for c in sorted(c_w)]
    card_html = ''.join(f'<div class="card"><div class="k">{html.escape(k)}</div><div class="v">{html.escape(v)}</div></div>' for k, v in cards)

    body = []
    for key, ts in sorted(fams.items(), key=lambda kv: -sum(int(t['Weight'] or 0) for t in kv[1])):
        by_q = {t['Quality']: t for t in ts}
        fw = sum(int(t['Weight'] or 0) for t in ts)
        first = ts[0]
        cells = []
        for q in ('1', '2', '3'):
            t = by_q.get(q)
            if not t:
                cells.append('<td class="na" colspan="1">—</td>')
                continue
            lim = int(t['LimitMinutes'] or 0)
            limt = f'{lim / 60:g}h' if lim else '不限'
            uv, meth, conf = unit_value(t)
            need = uv * int(t['Count']) if uv is not None else None
            roi = int(t['Score']) * 0.1 / (need / 500) if need else None
            vtxt = (f' · 要 ${need / 500:,.1f}（{need:,.0f} 钻）· ROI <b class="{"rb" if roi > 2 else ("rl" if roi < 0.5 else "")}">{roi:.0%}</b> · {meth}{"·" + conf if conf else ""}'
                    if need else ' · 价值无锚')
            cells.append(f'<td><b>{int(t["Count"]):,}</b><span class="sub">积分 {int(t["Score"]):,} · 限时 {limt} · 抽中 {int(t["Weight"]) / wsum:.1%}{vtxt}</span></td>')
        note = FULL.get(first.get('FullLvlIgnore', '0'), '')
        _it = _UV.get((first['TaskType'], first.get('Parameter1') or '')) or _UV.get((first['TaskType'], '*'))
        if _it:
            _alt = f'<br>备选口径：{_it["alt_diamond_per_unit"]:,} 钻/{html.escape(_it["unit"])}' if _it.get('alt_diamond_per_unit') is not None else ''
            basis = (f'<b>{_it["diamond_per_unit"]:,} 钻/{html.escape(_it["unit"])}</b>'
                     f'<span class="sub">{html.escape(_it["method"])} · 可信度 {html.escape(_it.get("confidence", ""))}<br>'
                     f'{html.escape(_it.get("basis", ""))}{_alt}</span>')
        else:
            basis = '<span class="sub">无锚</span>'
        cells.append(f'<td class="basis">{basis}</td>')
        body.append(
            f'<tr data-c="{first["ContentClass"]}"><td class="name">{html.escape(fam_label(first.get("备注")))}'
            f'<span class="sub">TaskType {first["TaskType"]}{" · " + html.escape(note) if note else ""}</span></td>'
            f'<td><span class="tag c{first["ContentClass"]}">{CN.get(first["ContentClass"], first["ContentClass"])}</span></td>'
            f'<td class="num">{fw / wsum:.1%}</td>{"".join(cells)}</tr>')
    return (f'<section id="p{pid}"><h2>{html.escape(title)} <small>池 {pid}</small></h2>'
            f'<p class="use">{html.escape(use_txt)}</p><div class="cards">{card_html}</div>'
            f'<div class="tw"><table><thead><tr><th>任务（N=数量）</th><th>内容类</th><th>本类抽中</th>'
            f'<th>普通</th><th>稀有</th><th>史诗</th><th>评估依据（每单位价值）</th></tr></thead><tbody>{"".join(body)}</tbody></table></div></section>')



def mult_section():
    """第六轮行为倍率：按倍率档列每类任务（青铜~黄金个人池 / 联盟池）三档的 数量 / 积分 / 品质。"""
    if not os.environ.get('X3_TASK_MULT'):
        return ''
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gen_task_round6_v08 as g
    fams = defaultdict(list)
    for t in tasks:
        if t['Pool'] in ('9311', '9312'):
            fams[(t['TaskType'], t['Parameter1'])].append(t)
    parts = []
    for m in sorted(g.TIERS, key=lambda x: -x):
        name, keys = g.TIERS[m]
        body = []
        for k in keys:
            tt, _, p1 = k.partition(':')
            for (ft, fp), ts in sorted(fams.items()):
                if ft != tt or (p1 and fp != p1) or (not p1 and k in ('440',)):
                    continue
                if not p1 and f'{ft}:{fp}' in g.MULT:
                    continue
                for pid, pname in (('9311', '个人'), ('9312', '联盟')):
                    row = sorted([t for t in ts if t['Pool'] == pid], key=lambda t: (int(t['LimitMinutes']), int(t['Count'])))
                    if not row:
                        continue
                    cells = ''.join(f'<td><b>{int(t["Count"]):,}</b> · {t["Score"]} 分 <span class="tag c{t["Quality"]}">{QN[t["Quality"]]}</span><span class="sub">{int(t["LimitMinutes"]) // 60}h</span></td>' for t in row)
                    cells += '<td></td>' * (3 - len(row))
                    body.append(f'<tr><td class="name">{html.escape(fam_label(row[0].get("备注")))}<span class="sub">{pname}池 · TaskType {k}</span></td>{cells}</tr>')
        parts.append(f'<h3>×{m:g} {html.escape(name)} <small>{len(body)} 行</small></h3><div class="tw"><table><thead><tr><th>任务</th><th>短档</th><th>中档</th><th>长档</th></tr></thead><tbody>{"".join(body)}</tbody></table></div>')
    return (f'<section id="mult"><h2>行为倍率（BUFF / DEBUFF）<small>每格 = 数量 · 积分 · 品质</small></h2>'
            f'<p class="use">积分 = 完成率曲线算出的基础分（没数据的按时限标准分 90 / 210 / 300，付费按价位 150 / 200 / 250）× 倍率，取整 10、上限 450；品质跟积分档（&lt;150 稀有 / 150~249 史诗 / ≥250 传说）。'
            f'史诗/传说池同倍率，数量 ×1.3（付费池 $9.99 起，基础分 200 / 250 / 300）。</p>{"".join(parts)}</section>')


def stage_section():
    """阶段奖：公会累计档（Node）门槛/个人下限/奖励/价值 + 宝箱期望 + 段位线 + 任务改动前后的积分节奏。"""
    import json as _j
    src = io.open(r'C:\ADHD_agent\KB\方法论\tools\x3_pack_rate_compare.py', encoding='utf-8').read()
    unit = {k: float(v) for k, v in re.findall(r'^\s*"(\d+)":\s*([\d.]+)', src[src.find('UNIT = {'):], re.M)}
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:gdconfig/tsv/Reward__Reward.tsv'], capture_output=True).stdout.decode('utf-8')
    rw = defaultdict(list)
    for r in csv.reader(io.StringIO(raw), delimiter='\t'):
        if len(r) > 8 and r[0].isdigit() and r[1].isdigit() and 937000 <= int(r[1]) <= 937299:
            rw[int(r[1])].append((r[3], r[4], int(r[5] or 0), r[7], int(r[8] or 0)))
    chest_item = {'1291': 937201, '1292': 937202, '1293': 937203, '1294': 937204, '1295': 937205}
    chest_cn = {'1291': '青铜', '1292': '白银', '1293': '黄金', '1294': '史诗', '1295': '传说'}

    def ev(item, cnt):  # 美元；无锚道具返回 None
        if item in chest_item:
            rows = rw[chest_item[item]]
            tw = sum(w for *_, w in rows)
            return sum((unit.get(i, 0) * c / 500) * w / tw for i, _, c, _, w in rows) * cnt
        u = unit.get(item)
        return u * cnt / 500 if u else None

    def fmt_items(g):
        out, tot, miss = [], 0.0, False
        for i, n, c, _, _ in rw[g]:
            v = ev(i, c)
            miss |= v is None
            tot += v or 0
            tail = f' ${v:,.1f}' if v is not None else ' 无锚'
            out.append(f'{html.escape(n)} ×{c:,}<span class="sub" style="display:inline">{tail}</span>')
        return '、'.join(out), tot, miss

    chest_rows = []
    for iid, g in chest_item.items():
        rows = rw[g]
        tw = sum(w for *_, w in rows)
        parts = []
        for i, n, c, _, w in rows:
            tag = '' if ev(i, c) is not None else ' 无锚'
            parts.append(f'{html.escape(n)} ×{c:,} <span class="sub" style="display:inline">{w / tw:.0%}{tag}</span>')
        chest_rows.append(f'<tr><td class="name">{chest_cn[iid]}远航宝箱<span class="sub">{iid} · 开 {g} 抽 1 样</span></td>'
                          f'<td>${ev(iid, 1):,.1f}</td><td>{"、".join(parts)}</td></tr>')

    nodes = tsv('ActvGuildRegatta__ActvGuildRegattaNode')
    by_g = defaultdict(list)
    for n in nodes:
        by_g[n['NodeGroup']].append(n)
    lg_of = {lg['NodeGroup']: lg['Name'] for lg in leagues}
    longest = max(by_g.values(), key=len)
    body, cum = [], 0.0
    for k, n in enumerate(sorted(longest, key=lambda n: int(n['Score'])), 1):
        items, v, miss = fmt_items(int(n['Reward']))
        cum += v
        who = [lg_of.get(g, g) for g, ns in sorted(by_g.items()) if any(x['Score'] == n['Score'] for x in ns)]
        who_s = '全段位' if len(who) == len(by_g) else '、'.join(who)
        body.append(f'<tr><td>{k}</td><td>{int(n["Score"]):,}</td><td>{int(n["PersonalMin"]):,}</td><td>{items}</td>'
                    f'<td>${v:,.1f}{"+" if miss else ""}</td><td>${cum:,.0f}</td><td><span class="sub" style="display:inline">{who_s}</span></td></tr>')

    lg_rows = []
    for lg in leagues:
        ns = by_g[lg['NodeGroup']]
        up = ('前 ' + lg['UpRank'] + ' 名且 ' if lg['UpRank'] not in ('999999', '0') else '') + ('≥ ' + format(int(lg['UpScore']), ',') if lg['UpScore'] != '0' else '—')
        down = ('倒数 ' + lg['DownRank'] + ' 名内且 ≤ ' + format(int(lg['DownScore']), ',')) if lg['DownRank'] != '0' else '不降'
        lg_rows.append(f'<tr><td class="name">{lg["Name"]}</td><td>{len(ns)} 档 · 满档 {max(int(x["Score"]) for x in ns):,}</td><td>{up}</td><td>{down}</td>'
                       f'<td>{lg["MeritTitleScores"].replace("|", " / ")}</td><td>{lg["UnionSlots"]} / {lg["UnionRefreshLimit"]}</td></tr>')

    def load(ref):
        rr = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv'], capture_output=True).stdout.decode('utf-8')
        rows = list(csv.reader(io.StringIO(rr), delimiter='\t'))
        hi = next(i for i, r in enumerate(rows) if r and r[0] == 'ID')
        return {r[0]: dict(zip(rows[hi], r)) for r in rows[hi + 1:] if r and r[0].isdigit()}
    B, A = load(BEFORE), load(REF)
    comp = {it['ID']: it for it in _j.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'task_completion_20261020.json'), encoding='utf-8'))['items']}
    pace = []
    for pid, pname in (('9311', '个人池'), ('9312', '联盟池')):
        def wavg(T):
            ts = [t for t in T.values() if t['Pool'] == pid]
            W = sum(int(t['Weight']) for t in ts)
            return sum(int(t['Weight']) * int(t['Score']) for t in ts) / W, W
        ab, wb_all = wavg(B)
        aa, _ = wavg(A)
        wb = eb = ea = 0.0
        for i, it in comp.items():
            if not i.startswith(pid) or i not in B:
                continue
            w = int(B[i]['Weight'])
            wb += w
            eb += w * it['cur_completion'] * int(B[i]['Score'])
            if i in A:
                ea += w * it['rec_completion'] * int(A[i]['Score'])
        share = wb / wb_all
        pace.append(f'<tr><td class="name">{pname}</td><td>{ab:.0f} → <b>{aa:.0f}</b></td><td>{share:.0%}</td>'
                    f'<td>{eb / wb:.0f} → <b>{ea / wb:.0f}</b>（{ea / eb - 1:+.0%}）</td><td><b>×{1 + share * (ea / eb - 1):.2f}</b></td></tr>')

    return (f'<section id="stage"><h2>阶段奖（公会累计档）<small>{REF} · 公会积分到门槛、且本人个人积分 ≥ 下限才能领</small></h2>'
            f'<p class="use">价值按单价表（x3_pack_rate_compare.py UNIT，1$ = 500 钻）折美元；宝箱按开出概率算期望；船只装备蓝图 / 英雄装备材料袋 / 渊海秘币没有直购锚，不计价（价值带「+」= 实际比显示的高）。</p>'
            f'<div class="tw"><table><thead><tr><th>档</th><th>公会积分门槛</th><th>个人积分下限</th><th>奖励</th><th>本档价值</th><th>累计价值</th><th>哪些段位有</th></tr></thead><tbody>{"".join(body)}</tbody></table></div>'
            f'<h3>远航宝箱开出内容</h3><div class="tw"><table><thead><tr><th>宝箱</th><th>期望价值</th><th>内容（概率）</th></tr></thead><tbody>{"".join(chest_rows)}</tbody></table></div>'
            f'<h3>段位线</h3><div class="tw"><table><thead><tr><th>段位</th><th>公会累计档</th><th>升段</th><th>降段</th><th>功勋军衔门槛（个人）</th><th>联盟槽 / 每日刷新</th></tr></thead><tbody>{"".join(lg_rows)}</tbody></table></div>'
            + ('' if FINAL else (f'<h3>任务改动后的积分节奏 <small>{BEFORE} → {REF}</small></h3>'
            f'<div class="tw"><table><thead><tr><th>池</th><th>每条任务平均分（按抽中权重）</th><th>有数仓数据的任务占比</th><th>有数据任务：每接一条的期望分（自然完成率 × 积分）</th><th>估全池节奏倍数</th></tr></thead><tbody>{"".join(pace)}</tbody></table></div>'
            f'<p class="use">每条任务的分数平均没怎么变（倍率有升有降），但数量按目标完成率拉高后，同样的自然玩法能完成的任务变少，「每接一条的期望分」大约砍半。'
            f'没数据的任务（加速、招募、美酒、情报等）按不变算，全池节奏 ≈ 原来 ×「估全池节奏倍数」。门槛、个人下限、升降段线、军衔门槛都是按旧节奏定的：'
            f'想让各档到达时间不变，就一起乘这个倍数；不乘 = 公会档变难。</p>')) + '</section>')




def _face_unit():
    """官方面值：道具表「钻石价格」列；保护液这格为空，按审查给的官方价值表 15000。"""
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:gdconfig/tsv/Item__Item.tsv'], capture_output=True).stdout.decode('utf-8')
    rows = list(csv.reader(io.StringIO(raw), delimiter='\t'))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == 'ID')
    col = next(i for i, c in enumerate(rows[hi - 1]) if '钻石价格' in c)
    face = {r[0]: float(r[col]) for r in rows[hi + 1:] if r and r[0].isdigit() and len(r) > col and re.fullmatch(r'[\d.]+', r[col] or '')}
    face.setdefault('55102', 15000.0)
    return face


def _unit_and_rewards(lo, hi, face=False):
    src = io.open(r'C:\ADHD_agent\KB\方法论\tools\x3_pack_rate_compare.py', encoding='utf-8').read()
    unit = {k: float(v) for k, v in re.findall(r'^\s*"(\d+)":\s*([\d.]+)', src[src.find('UNIT = {'):], re.M)}
    if face:
        unit.update(_face_unit())
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:gdconfig/tsv/Reward__Reward.tsv'], capture_output=True).stdout.decode('utf-8')
    rw = defaultdict(list)
    for r in csv.reader(io.StringIO(raw), delimiter='\t'):
        if len(r) > 8 and r[0].isdigit() and r[1].isdigit() and (lo <= int(r[1]) <= hi or 937201 <= int(r[1]) <= 937205):
            rw[int(r[1])].append((r[3], r[4], int(r[5] or 0), int(r[8] or 0)))
    chest = {'1291': 937201, '1292': 937202, '1293': 937203, '1294': 937204, '1295': 937205}

    def val(g):
        tot, miss, names = 0.0, False, []
        for i, n, c, _ in rw[g]:
            if i in chest:
                rows = rw[chest[i]]
                tw = sum(w for *_, w in rows)
                v = sum(unit.get(j, 0) * cc / 500 * w / tw for j, _, cc, w in rows) * c
            else:
                u = unit.get(i)
                v = u * c / 500 if u else 0
                miss |= not u
            tot += v
            names.append(f'{html.escape(n)} ×{c:,}')
        return '、'.join(names), tot, miss
    return val


def pass_section():
    """个人阶段奖 = 远航通行证：按段位 5 组（9351 青铜 … 9355 传说，代码 GetPassGroup = 主表 PassGroup + 段位-1），前 20 级共用、高段位加档。"""
    val = _unit_and_rewards(938000, 938999)
    val_face = _unit_and_rewards(938000, 938999, face=True)
    rows = tsv('ActvGuildRegatta__ActvGuildRegattaPass')
    groups = defaultdict(list)
    for r in rows:
        groups[int(r['PassGroup'])].append(r)
    base = int(main['PassGroup'])
    lg_by_group = {base + int(lg['Level']) - 1: lg['Name'] for lg in leagues}
    pk = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:gdconfig/tsv/Pack__Pack.tsv'], capture_output=True).stdout.decode('utf-8')
    prow = list(csv.reader(io.StringIO(pk), delimiter='\t'))
    ph = prow[next(i for i, r in enumerate(prow) if r and r[0] == 'ID')]
    packs = {r[0]: dict(zip(ph, r)) for r in prow if r and r[0] in (main['VoyagePackID'], main['CaptainPackID'], main['UpgradePackID'])}
    usd = {k: PRICE.get(v['Price'], 0) for k, v in packs.items()}
    vp, cp, up = usd.get(main['VoyagePackID'], 0), usd.get(main['CaptainPackID'], 0), usd.get(main['UpgradePackID'], 0)
    summ = []
    for g in sorted(groups):
        ls = sorted(groups[g], key=lambda r: int(r['Level']))
        tot, ftot = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
        for lv in ls:
            for j, col in enumerate(('FreeReward', 'VoyageReward', 'CaptainReward')):
                tot[j] += val(int(lv[col]))[1]
                ftot[j] += val_face(int(lv[col]))[1]
        summ.append(f'<tr><td class="name">{lg_by_group.get(g, g)}<span class="sub">组 {g}</span></td><td>{len(ls)} 级</td><td>{int(ls[-1]["Score"]):,}</td>'
                    f'<td>${tot[0]:,.0f}</td><td>${tot[1]:,.0f}<span class="sub">ROI {tot[1] / vp:.0%}</span></td><td>${tot[2]:,.0f}<span class="sub">两轨 ROI {(tot[1] + tot[2]) / cp:.0%}</span></td>'
                    f'<td>{ftot[1] / vp:.1f} 倍 / {(ftot[1] + ftot[2]) / cp:.1f} 倍</td></tr>')
    longest = sorted(max(groups.values(), key=len), key=lambda r: int(r['Level']))
    body = []
    for lv in longest:
        tds = []
        for col in ('FreeReward', 'VoyageReward', 'CaptainReward'):
            txt, v, miss = val(int(lv[col]))
            tds.append(f'<td>{txt}<span class="sub">${v:,.1f}{"+" if miss else ""}</span></td>')
        who = [lg_by_group.get(g, g) for g in sorted(groups) if any(x['Level'] == lv['Level'] for x in groups[g])]
        body.append(f'<tr><td>{lv["Level"]}</td><td>{int(lv["Score"]):,}</td>{"".join(tds)}<td><span class="sub" style="display:inline">{"全段位" if len(who) == len(groups) else "、".join(who)}</span></td></tr>')
    return (f'<section id="pass"><h2>个人阶段奖（远航通行证）<small>{REF} · 看本人个人积分 · 按联盟当期段位取组，照公会累计档高段位加档</small></h2>'
            f'<p class="use">礼包：远航 ${vp:g}（另加参赛次数 +{main["VoyageExtraChance"]}、个人刷新 +{main["VoyageRefreshBonus"]}）· 船长 ${cp:g} · 远航升船长 ${up:g}。'
            f'前 20 级五个段位同门槛同奖励，白银起每段多 1 级、传说多 5 级，每级 +300 分。价值不含蓝图 / 头像框 / 铭牌（无直购价）。'
            f'两种估价口径：主列 = 直购成交价（万能传奇信物、保护液都按 1000 钻）；末列 = 道具表官方面值（信物 5000、美酒 3000、玫瑰 1500；保护液道具表为空，按官方价值表 15000）。'
            f'同口径对比现役战令：成交价下两档合买 1.8~8.6 倍（马戏 8.6 / 周年巡游 7.2 / 尼罗 6.3）；官方面值下 6~23 倍。</p>'
            f'<div class="tw"><table><thead><tr><th>段位</th><th>级数</th><th>满级个人积分</th><th>免费轨累计</th><th>远航轨累计</th><th>船长轨累计</th><th>官方面值口径<span class="sub">远航 / 船长两轨</span></th></tr></thead><tbody>{"".join(summ)}</tbody></table></div>'
            f'<div class="tw"><table><thead><tr><th>级</th><th>个人积分门槛</th><th>免费奖励</th><th>远航奖励（${vp:g}）</th><th>船长奖励（${cp:g}）</th><th>哪些段位有</th></tr></thead><tbody>{"".join(body)}</tbody></table></div></section>')


def basic_section():
    """基础数值文档：一页说清这个活动的全部数值骨架（规则 + 公式 + 各表一览），细节往下各节。"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gen_task_round6_v08 as g6
    val = _unit_and_rewards(936101, 936140)
    lg_rows = ''.join(
        f'<tr><td class="name">{lg["Name"]}</td><td>{lg["PersonalPool"]} / {lg["UnionPool"]}</td><td>{lg["UseTimes"]}</td><td>{lg["PersonalSlots"]} / {lg["UnionSlots"]}</td>'
        f'<td>{lg["PersonalRefreshLimit"]} / {lg["UnionRefreshLimit"]}</td><td>{lg["GroupMax"]}</td></tr>' for lg in leagues)
    mult_rows = ''.join(f'<tr><td>×{m:g}</td><td>{html.escape(n)}</td></tr>' for m, (n, _) in sorted(g6.TIERS.items(), key=lambda x: -x[0]))
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:gdconfig/tsv/Rank__SpecialRewardSettlement.tsv'], capture_output=True).stdout.decode('utf-8')
    settle = defaultdict(list)
    for r in csv.reader(io.StringIO(raw), delimiter='\t'):
        if len(r) > 4 and r[0].isdigit() and r[1].isdigit() and 9361 <= int(r[1]) <= 9370:
            settle[int(r[1])].append((int(r[2]), int(r[3]), int(r[4])))
    rank_rows = []
    for lg in leagues:
        for kind, key in (('个人榜', 'PersonalRankReward'), ('公会榜', 'UnionRankReward')):
            cells = []
            for b, e, rid in sorted(settle.get(int(lg[key]), [])):
                txt, v, miss = val(rid)
                cells.append(f'<b>{"第 " + str(b) if b == e else f"{b}~{e}"} 名</b> ${v:,.1f}<span class="sub">{txt}</span>')
            rank_rows.append(f'<tr><td class="name">{lg["Name"]} · {kind}</td><td>{"</td><td>".join(cells)}</td></tr>')
    anchors = '、'.join(f'{n} {u:g} 钻' for n, u in (('1h 加速', 800), ('高级木板', 50), ('神秘金属', 125), ('英雄美酒', 1000), ('万能传奇信物', 1000),
                                                    ('传奇技能书', 500), ('冒险阅历', 0.01), ('驯养经验', 0.03), ('永生玫瑰', 472)))
    return (f'<section id="basic"><h2>基础数值文档 <small>{REF} · 骨架一页看完，细节见下面各节</small></h2>'
            f'<h3>1. 结构</h3><p class="use">联盟撕票参赛 → 每天领个人 / 联盟任务（限时 8h / 24h / 48h 三档）→ 完成得积分：个人积分进个人榜和通行证，联盟积分进公会累计档、联盟榜和升降段。'
            f'五个段位共用规则，高段位用 史诗/传说 任务池（数量 ×1.3）、公会档和通行证多几档、名次奖更高。估值口径 1$ = 500 钻：{anchors}（x3_pack_rate_compare.py UNIT）。</p>'
            f'<div class="tw"><table><thead><tr><th>段位</th><th>个人池 / 联盟池</th><th>参赛次数</th><th>个人槽 / 联盟槽</th><th>每日刷新 个人 / 联盟</th><th>组人数上限</th></tr></thead><tbody>{lg_rows}</tbody></table></div>'
            f'<h3>2. 任务积分</h3><p class="use">数量：按数仓自然完成率定，目标 8h ≈ 25~30% / 24h ≈ 15% / 48h ≈ 10%（10-06~10-18 Lv15+ 活跃）。'
            f'基础分 = 90 + 207 × (ln0.275 − ln 完成率)，取整 10、夹 [40, 450]；参与率本身到不了目标的（海妖集结、船装等）按时限标准分 90 / 210 / 300；可直购囤货的养成道具（高级木板 / 神秘金属 / 低温蜡烛 / 驯养经验）积分 = 标准分 × 倍率，数量按直购价反推到同品质目标 ROI（稀有 90% / 史诗 68% / 传说 60%）；竞技场类受每日次数上限、KVK 赛季才开的珍宝舰队、爬塔的开拓航道不出任务；付费按价位 150 / 200 / 250（$9.99 池 200 / 250 / 300）。'
            f'积分 = 基础分 × 行为倍率；品质跟积分：&lt;150 稀有 / 150~249 史诗 / ≥250 传说。8h 档完成率 &lt;10% 的任务删掉；同任务三档数量、积分都递增。</p>'
            f'<div class="tw"><table><thead><tr><th>倍率</th><th>行为档（每档有哪些任务见「行为倍率」节）</th></tr></thead><tbody>{mult_rows}</tbody></table></div>'
            f'<h3>3. 阶段奖</h3><p class="use">公会累计档：门槛 2,500 ~ 150,000，各段位门槛 / 奖励相同，青铜 12 档 → 传说 17 档；领奖还要本人个人积分 ≥ 下限 140 ~ 1,200（防搭便车）。'
            f'个人通行证：青铜 20 级 / 白银 21 / 黄金 22 / 史诗 23 / 传说 25，满级 3,520 ~ 5,020。明细见「阶段奖」「个人阶段奖」两节。</p>'
            f'<h3>4. 名次奖（按段位区分）</h3><div class="tw"><table><thead><tr><th>段位 · 榜</th><th colspan="5">各名次段（价值 = 期望）</th></tr></thead><tbody>{"".join(rank_rows)}</tbody></table></div>'
            + ('' if FINAL else (f'<h3>5. 变更记录</h3><p class="use">10-19 !3951 奖励 v03（宝箱×5、名次奖换信物+宝箱、远航之星铭牌、去个人功勋节点）· !3965/!4010 任务第一轮曲线 · !4014/!4016 集结固定等级、礼包定价位 · !4023 删竞技场/宝山龟、护送劫掠封顶 4、731→730 · '
            f'10-20 第五/六轮：完成率定数量 + 积分曲线 + 行为倍率（本页）· 10-20 个人侧 ×0.8 + 通行证按段位加档（本页，需客户端+服务端 GetPassGroup）。</p>')) + '</section>')





ICON_DESC = {  # 任务描述（候选表的 key）→ (TaskType, 道具参数)
    '采集 N 分钟': (143, ''), '升级建筑 N 次': (262, ''), '升级英雄 N 次': (270, ''), '招募英雄 N 次': (271, ''),
    '向英雄赠送礼物 N 次': (275, ''), '升级好感度 N 次': (292, ''), '通过售卖赚取 N 金币': (311, ''), '拜访 N 位玩家并点赞': (331, ''),
    '声望累计增长 N': (332, ''), '完成情报 N 次': (410, ''), '招募水手 N 名': (420, ''), '治疗水手 N 名': (432, ''),
    '升级建筑时使用加速': (441, ''), '研究科技时使用加速': (442, ''), '招募水手时使用加速': (443, ''), '治疗水手时使用加速': (445, ''),
    '消耗史诗英雄信物': (444, ''), '击败海兽': (451, ''), '捐献公会银币': (466, ''), '帮助公会成员': (469, ''),
    '黑市售卖': (620, ''), '黑市鉴定': (621, ''), '所有船只装备升级': (646, ''), '升级英雄装备': (670, ''), '约会抽卡': (800, ''),
    '购买 $4.99/$9.99 以上礼包（付费）': (901, ''), '使用海妖集结': (4003, ''),
    '使用钻石': (440, '1002'), '使用冒险阅历': (440, '1008'), '使用永生玫瑰': (440, '1022'), '使用驯养经验': (440, '1142'),
    '使用传奇技能书': (440, '19003'), '使用低温蜡烛': (440, '4800001'), '使用高级木板': (440, '55100'), '使用神秘金属': (440, '55101'),
    '使用英雄美酒': (440, '7001'), '使用异国美酒': (440, '7002'),
}
ICON_NEW_ART = {}  # 10-20 原 6 类美需已全部用 GRFal 2D 重绘落地（海兽 / 海妖集结 / 售卖 / 招募水手 / 声望；黑市售卖任务已删）


def icon_section():
    """任务图标（已落地 dev_festival）：每类任务一张专属图，任务板隐藏图标库 IconLib 节点 tt<类型>/it<道具>。"""
    import json as _j
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import gen_task_icon_lib as g
    imgs = _j.load(io.open(os.path.join(here, 'task_icon_cand_imgs.json'), encoding='utf-8'))
    cand = _j.load(io.open(os.path.join(here, 'task_icon_candidates.json'), encoding='utf-8'))
    want = g.chosen()
    desc_of = {k: d for d, k in g.DESC_KEY.items()}
    desc_of['it140033'] = '使用同游票'
    desc_of['tt444q4'] = '消耗传奇英雄信物'
    live = {}
    for t in tasks:
        if t['Pool'] in ('9311', '9312', '9313', '9314', '9315'):
            k = ('it' + t['Parameter1']) if t['TaskType'] == '440' else ('tt444q' + t['Parameter1']) if t['TaskType'] == '444' else 'tt' + t['TaskType']
            live.setdefault(k, t)
    body = []
    for k in sorted(live, key=lambda k: (k[:2], int(re.sub(r'\D', '', k[2:]) or 0))):
        png = want.get(k)
        d = desc_of.get(k, fam_label(live[k].get('备注')))
        im = imgs.get(png) if png else None
        why = next((c.get('why', '') for c in cand.get(d, []) if c['png'] == png), '')
        size = im['src_size'] if im else ''
        blur = im and int(size.split('×')[0]) < 100
        art = ICON_NEW_ART.get(d)
        cell = f'<img src="data:image/png;base64,{im["b64"]}" width="64" height="64" style="object-fit:contain;vertical-align:middle">' if im else '缺图'
        body.append(f'<tr{" style=\"background:var(--warn,#fff4d6)\"" if art else ""}><td class="name">{html.escape(d)}</td><td>{cell}</td>'
                    f'<td><span class="sub" style="display:inline">{html.escape(os.path.basename(png or ""))} · 原图 {size}{" ⚠小图" if blur else ""}</span></td>'
                    f'<td>{html.escape(why)}</td><td>{("<b>美需</b>：" + html.escape(art)) if art else ""}</td></tr>')
    n_art = sum(1 for r in body if '<b>美需</b>' in r)
    return (f'<section id="icon"><h2>任务图标 <small>{len(body)} 类任务各一张专属图 · 黄底 {n_art} 类先用现成图顶上、已列美需</small></h2>'
            f'<p class="use">买礼包用礼盒、使用钻石用钻石；使用道具类直接用道具本图；四种加速用各自的加速道具图。</p>'
            f'<div class="tw"><table><thead><tr><th>任务</th><th>图标</th><th>来源</th><th>为什么用它</th><th>美需</th></tr></thead><tbody>{"".join(body)}</tbody></table></div></section>')


def p2_section():
    """P2 帮派运动会定价（GSheet「奖励数值设计42调整」row261+ 快照）vs 远航赛现行锚点：三档分数比例和要求价值的差距。"""
    import json
    import os
    import statistics as st
    snap = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2_gangsport_task_pricing_r42_snapshot_20261019.json')
    vals = json.load(io.open(snap, encoding='utf-8')).get('values', [])
    cd = 0.004  # P2 1CD = $0.004；1 积分 = 25CD = $0.10（X3 1 积分 = 50 钻 = $0.10，同口径）
    rows = []
    for r in vals[12:]:
        if len(r) > 7 and r[2] in ('1', '2', '3'):
            try:
                rows.append({'cat': r[0], 'desc': r[1], 'q': r[2], 'hrs': float(r[3] or 0), 'val': float(r[4]) * cd,
                             'pts': float(r[5]), 'roi': float(r[7].rstrip('%')) / 100})
            except ValueError:
                pass
    x3 = {'1': (60, 3300 / 500, 0.90, 8), '2': (200, 15400 / 500, 0.65, 24), '3': (450, 41000 / 500, 0.55, 48)}  # 13_ 定价锚点
    prop = {'1': (90, 10.0), '2': (210, 31.0), '3': (300, 50.0)}  # 建议：向 P2 中位靠
    qw = {'1': 0.63, '2': 0.22, '3': 0.15}  # 个人池现行品质抽中占比
    tr = []
    for q in '123':
        L = [r for r in rows if r['q'] == q]
        pts, val, roi = [r['pts'] for r in L], [r['val'] for r in L], [r['roi'] for r in L]
        xp, xv, xr, xh = x3[q]
        pp, pv = prop[q]
        tr.append(f'<tr><td><b>{QN[q]}</b></td><td>{len(L)} 条</td><td>{st.median(pts):.0f}<span class="sub">{min(pts):.0f}~{max(pts):.0f}</span></td>'
                  f'<td>${st.median(val):.1f}<span class="sub">${min(val):.1f}~${max(val):.1f}</span></td><td>{st.median(roi):.0%}</td>'
                  f'<td>{xp}</td><td>${xv:.1f}<span class="sub">{xv * 500:,.0f} 钻</span></td><td>{xr:.0%}</td>'
                  f'<td class="hl">{pp} 分 / ${pv:.0f}<span class="sub">{pv * 500:,.0f} 钻 · ROI {pp * 0.1 / pv:.0%}</span></td></tr>')
    med = {q: (st.median([r['pts'] for r in rows if r['q'] == q]), st.median([r['val'] for r in rows if r['q'] == q])) for q in '123'}
    ratio = lambda d, i: ' : '.join(f'{d[q][i] / d["1"][i]:.1f}' for q in '123')  # noqa: E731
    xd = {q: (x3[q][0], x3[q][1]) for q in '123'}
    pd = {q: prop[q] for q in '123'}
    ev = lambda d: sum(qw[q] * d[q][0] for q in '123')  # noqa: E731
    items = [r for r in rows if r['cat'].startswith('道具消耗')]
    it = ''.join(f'<tr><td>{html.escape(r["desc"])}</td><td>{QN[r["q"]]}</td><td>{r["pts"]:.0f}</td><td>${r["val"]:.1f}</td><td>{r["roi"]:.0%}</td></tr>'
                 for r in sorted(items, key=lambda r: (r['q'], r['pts'])))
    return (f'<section id="p2"><h2>P2 帮派运动会对照 <small>GSheet「奖励数值设计42调整」任务定价表 · {len(rows)} 条</small></h2>'
            f'<p class="use">同口径：P2 1 积分 = 25CD = $0.10，远航赛 1 积分 = 50 钻 = $0.10。「要求价值」= 做完任务要花掉的东西值多少钱；ROI = 积分价值 ÷ 要求价值。</p>'
            f'<div class="tw"><table><thead><tr><th>品质</th><th>P2 条数</th><th>P2 积分</th><th>P2 要求价值</th><th>P2 ROI</th>'
            f'<th>远航赛调整前积分</th><th>调整前要求价值</th><th>调整前 ROI</th><th>调整后（!3965 已合）</th></tr></thead><tbody>{"".join(tr)}</tbody></table></div>'
            f'<div class="cards" style="margin-top:10px">'
            f'<div class="card"><div class="k">分数比例 普通:稀有:史诗</div><div class="v">P2 {ratio(med, 0)} · 调整前 {ratio(xd, 0)} · 调整后 {ratio(pd, 0)}</div></div>'
            f'<div class="card"><div class="k">要求比例 普通:稀有:史诗</div><div class="v">P2 {ratio(med, 1)} · 调整前 {ratio(xd, 1)} · 调整后 {ratio(pd, 1)}</div></div>'
            f'<div class="card"><div class="k">个人池每抽期望积分（品质占比 63/22/15）</div><div class="v">调整前 {ev(xd):.0f} → 调整后 {ev(pd):.0f}</div></div></div>'
            f'<p class="use">调整前差距：史诗档又重又贵（$82、450 分；P2 $50、300 分），三档拉得比 P2 开很多；普通档比 P2 轻（$6.6 vs $10）。'
            f'10-19 已按普通 ×1.5、稀有不动、史诗 ×0.6 调整（!3965）；每抽期望积分几乎不变，升段线/通行证/公会档门槛不用跟着改。</p>'
            f'<details><summary>P2 道具消耗类任务（{len(items)} 条，供定新消耗任务参考）</summary><div class="tw"><table><thead><tr><th>任务</th><th>品质</th><th>积分</th><th>要求价值</th><th>ROI</th></tr></thead>'
            f'<tbody>{it}</tbody></table></div></details></section>')


nav = ''.join(f'<a href="#p{pid}">{html.escape(t.split(" · ")[0] + (" · " + t.split(" · ")[1] if " · " in t else ""))}</a>' for pid, t in POOL_ORDER)
def bounty_section():
    """X3 现役同类：赛季悬赏令（ActvBountyTask，限时抽任务、按星级给分），用能算价值的「消耗钻石」「加速分钟」任务看每分要花多少钻。"""
    import statistics as st
    src = io.open(r'C:\ADHD_agent\KB\方法论\tools\x3_pack_rate_compare.py', encoding='utf-8').read()
    unit = {k: float(v) for k, v in re.findall(r'"(\d+)":\s*([\d.]+)', re.search(r'UNIT\s*=\s*\{(.*?)\n\}', src, re.S).group(1))}
    unit['1002'] = 1.0
    rows = [t for t in tsv('ActvKVKBounty__ActvBountyTask') if t.get('Group') == '100']
    by = defaultdict(list)
    for t in rows:
        tt, c, p1, pts = t['TaskType'], int(t['Count'] or 0), t.get('Parameter1', ''), int(t['Integral'] or 0)
        val = c * 800 / 60 if tt in ('441', '442', '443', '445') else (c * unit[p1] if tt == '440' and p1 in unit else None)
        kind = '加速' if tt in ('441', '442', '443', '445') else ('钻石' if tt == '440' and p1 == '1002' else ('道具' if val else '其他'))
        by[t['Star']].append((kind, c, pts, val))
    tr = []
    for s in sorted(by):
        L = by[s]
        pts = [x[2] for x in L]
        dia = [f'{x[1]:,} 钻 → {x[2]} 分（{x[3] / x[2]:.0f} 钻/分）' for x in L if x[0] == '钻石']
        spd = [f'{x[1]:,} 分钟 → {x[2]} 分（{x[3] / x[2]:.0f} 钻/分）' for x in L if x[0] == '加速']
        tr.append(f'<tr><td><b>{s} 星</b></td><td>{len(L)} 条</td><td>{st.median(pts):.0f}<span class="sub">{min(pts)}~{max(pts)}</span></td>'
                  f'<td>{"<br>".join(dia) or "—"}</td><td>{"<br>".join(sorted(set(spd))) or "—"}</td></tr>')
    cur = [('普通', 90, 5000), ('稀有', 210, 15400), ('史诗', 300, 25000)]
    cards = ''.join(f'<div class="card"><div class="k">远航赛{n}（调整后）</div><div class="v">{p} 分 / {v:,} 钻 · {v / p:.0f} 钻/分</div></div>' for n, p, v in cur)
    return (f'<section id="bounty"><h2>X3 对照：赛季悬赏令 <small>ActvBountyTask 个人组 · {len(rows)} 条 · 同样是限时抽任务按档给分</small></h2>'
            f'<p class="use">只有「消耗钻石」「使用加速」两类能直接算价值（1 小时加速 = 800 钻）。「钻/分」= 完成要花的钻 ÷ 给的分，越大越难拿分。</p>'
            f'<div class="tw"><table><thead><tr><th>星级</th><th>条数</th><th>积分</th><th>消耗钻石任务</th><th>加速任务</th></tr></thead>'
            f'<tbody>{"".join(tr)}</tbody></table></div><div class="cards" style="margin-top:10px">{cards}</div>'
            f'<p class="use">悬赏令钻石任务 1→5 星：50 → 56 → 75 → 75 钻/分，档位越高每分越贵（和 P2 同规律）；加速任务每分要 109~213 钻，比钻石任务重 2~3 倍。'
            f'远航赛调整后 56 / 73 / 83 钻/分，落在悬赏令钻石任务那条线上。</p></section>')


def diff_section(before_ref=None, after_ref=None):
    before_ref, after_ref = before_ref or BEFORE, after_ref or REF
    """调整前后对比（!3965）：按池 × 任务（TaskType+参数）把三档的 数量·积分 前后并排。"""
    def load(ref):
        raw = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv'], capture_output=True).stdout.decode('utf-8')
        rows = list(csv.reader(io.StringIO(raw), delimiter='\t'))
        hi = next(i for i, r in enumerate(rows) if r and r[0] == 'ID')
        h = rows[hi]
        out = defaultdict(dict)
        for r in rows[hi + 1:]:
            if r and r[0].isdigit():
                t = dict(zip(h, r))
                out[(t['Pool'], t['TaskType'], t['Parameter1'], t['Parameter2'])][t['Quality']] = t
        return out
    b, a = load(before_ref), load(after_ref)
    parts = []
    for pid, title in POOL_ORDER[:4]:
        keys = sorted({k for k in list(b) + list(a) if k[0] == pid}, key=lambda k: (k in b and k in a, int(k[1]), k[2]))  # 新增/删除排最前
        body = []
        for k in keys:
            bb, aa = b.get(k, {}), a.get(k, {})
            any_t = next(iter((aa or bb).values()))
            state = '新增' if not bb else ('删除' if not aa else '')
            cells = []
            for q in ('1', '2', '3'):
                x, y = bb.get(q), aa.get(q)
                if DIFF_NOTE:  # 积分逐条变：两边都写积分，品质变了标出来
                    QS = {'1': '稀有', '2': '史诗', '3': '传说'}
                    fx = f'{int(x["Count"]):,}（{x["Score"]}分）' if x else '—'
                    fy = (f'{int(y["Count"]):,}（{y["Score"]}分' + ('' if not x or y['Quality'] == x['Quality'] else f'·{QS.get(y["Quality"], y["Quality"])}') + '）') if y else '—'
                else:
                    std = {'1': ('60', '90'), '2': ('200', '210'), '3': ('450', '300')}[q]
                    fx = (f'{int(x["Count"]):,}' + ('' if x['Score'] in std else f'（{x["Score"]}分）')) if x else '—'
                    fy = (f'{int(y["Count"]):,}' + ('' if y['Score'] in std else f'（{y["Score"]}分）')) if y else '—'
                same = fx == fy
                cells.append(f'<td class="{"" if same else "chg"}">{fx if same else fx + " → <b>" + fy + "</b>"}</td>')
            tag = f' <span class="tag {"c1" if state == "新增" else "c3"}">{state}</span>' if state else ''
            body.append(f'<tr class="{"add" if state == "新增" else ("del" if state == "删除" else "")}"><td class="name">'
                        f'{html.escape(fam_label(any_t.get("备注")))}{tag}<span class="sub">TaskType {k[1]}</span></td>{"".join(cells)}</tr>')
        parts.append(f'<h3>{html.escape(title)} <small>池 {pid}</small></h3><div class="tw"><table><thead><tr><th>任务</th><th>普通 数量<span class="sub">积分 60 → 90</span></th>'
                     f'<th>稀有 数量<span class="sub">积分 200 → 210</span></th><th>史诗 数量<span class="sub">积分 450 → 300</span></th></tr></thead><tbody>{"".join(body)}</tbody></table></div>')
    if DIFF_NOTE:
        return (f'<section id="diff"><h2>调整前后对比 <small>{html.escape(before_ref)} → {html.escape(after_ref)} · 灰底=有变化 · 格式「数量（积分）」</small></h2>'
                f'<p class="use">{DIFF_NOTE}</p>{"".join(parts)}</section>')
    return (f'<section id="diff"><h2>调整前后对比 <small>!3965（10-19）· 调整前 = 合并前 dev_festival · 灰底=数量有变化 · 积分按档统一变（见表头），付费任务按价位给分不变</small></h2>'
            f'<p class="use">规则：普通 60→90 分、数量 ×1.5；稀有 200→210 分、数量不动；史诗 450→300 分、数量 ×0.6；付费任务、破冰池不动。'
            f'另删地牢抚慰/赠礼/探索热区（服务端不计数）和海鳐碎片，驯养经验降量，新增木板/阅历史诗档、神秘金属、低温蜡烛。</p>{"".join(parts)}</section>')


BUCKETS = [  # (分组, P2 类别前缀/全名, X3 TaskType 或 440:道具)
    ('加速消耗', ['SLG消耗-通用加速', 'SLG消耗-训练加速', 'SLG消耗-科研加速', 'SLG消耗-建造加速'], {'441', '442', '443', '445'}),
    ('训练 / 招兵 / 治疗', ['SLG消耗-训练远程', 'SLG消耗-训练骑兵', 'SLG消耗-训练车兵', 'SLG消耗-训练步兵'], {'420', '432'}),
    ('建造 / 科研', ['SLG消耗-科研次数', 'SLG消耗-建造次数'], {'262'}),
    ('战力 / 养成提升', ['战力成长-'], {'332', '646', '270', '670', '292', '297'}),
    ('英雄道具与经验', ['道具消耗-英雄经验获取', '道具消耗-高级招募消耗', '道具消耗-普通招募消耗'], {'271', '275', '444', '440:1008', '440:7001', '440:7002', '440:19003'}),
    ('货币消耗', ['道具消耗-CD消耗', '道具消耗-消耗荣誉币', '道具消耗-高级探测消耗'], {'440:1002', '440:1022'}),
    ('养成材料消耗（X3 新增）', [], {'440:55100', '440:55101', '440:1142', '440:4800001'}),
    ('采集', ['活跃行为-采集食物', '活跃行为-采集钢铁'], {'143'}),
    ('打怪 / 集结 / 情报', ['活跃行为-PVE次数', '活跃行为-GVE次数'], {'451', '450', '4003', '410', '731'}),
    ('护卫 / 押镖 / 运输', ['活跃行为-护卫', '活跃行为-押镖'], {'1100', '1102'}),
    ('公会社交', ['活跃行为-帮助盟友次数'], {'469', '466', '960'}),
    ('日常 / 活跃度 / 军功', ['日常任务-', '活跃行为-军功获取'], set()),
    ('付费', ['付费-'], {'901'}),
    ('X3 独有：酒馆经营 / 社交玩法', [], {'290', '210', '220', '230', '311', '620', '621', '331', '700', '710', '800', '1401'}),
]


def compare_section():
    """P2（GSheet 42 版任务定价表，任务名就是表里的描述）与远航赛现行（df 9311 个人 + 9312 联盟）按玩法同组并排；
    能算价值的标 ROI，偏离 P2 同组中位太多标黄/红。"""
    import json
    import os
    import statistics as st
    snap = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2_gangsport_task_pricing_r42_snapshot_20261019.json')
    p2 = []
    for r in json.load(io.open(snap, encoding='utf-8')).get('values', [])[12:]:
        if len(r) > 7 and r[2] in ('1', '2', '3'):
            try:
                p2.append({'cat': r[0], 'desc': r[1], 'q': r[2], 'h': float(r[3] or 0), 'val': float(r[4]) * 0.004, 'pts': float(r[5]),
                           'roi': float(r[7].rstrip('%')) / 100})
            except ValueError:
                pass
    src = io.open(r'C:\ADHD_agent\KB\方法论\tools\x3_pack_rate_compare.py', encoding='utf-8').read()
    unit = {k: float(v) for k, v in re.findall(r'"(\d+)":\s*([\d.]+)', re.search(r'UNIT\s*=\s*\{(.*?)\n\}', src, re.S).group(1))}
    unit['1002'] = 1.0
    x3 = []
    for t in tasks:
        if t['Pool'] not in ('9311', '9312'):
            continue
        tt, p1, c = t['TaskType'], t.get('Parameter1', ''), int(t['Count'] or 0)
        v = c * 800 / 60 / 500 if tt in ('441', '442', '443', '445') else (c * unit[p1] / 500 if tt == '440' and p1 in unit else None)
        x3.append({'key': f'{tt}:{p1}' if tt == '440' else tt, 'desc': t.get('备注', ''), 'q': t['Quality'], 'h': int(t['LimitMinutes'] or 0) / 60,
                   'pts': int(t['Score'] or 0), 'val': v, 'roi': (int(t['Score'] or 0) * 0.1 / v) if v else None,
                   'pool': '个人' if t['Pool'] == '9311' else '联盟'})
    blocks = []
    for name, p2cats, x3keys in BUCKETS:
        L = sorted([r for r in p2 if any(r['cat'].startswith(c) for c in p2cats)], key=lambda r: (r['q'], r['pts']))
        R = sorted([r for r in x3 if r['key'] in x3keys or (':' not in r['key'] and r['key'] in x3keys)],
                   key=lambda r: (r['pool'], r['q'], r['pts']))
        med = st.median([r['roi'] for r in L]) if L else None

        def p2row(r):
            return (f'<tr><td>{html.escape(r["desc"])}</td><td>{QN[r["q"]]}</td><td>{r["h"]:g}h</td><td>{r["pts"]:.0f}</td>'
                    f'<td>${r["val"]:.2f}</td><td>{"&gt;500%" if r["roi"] > 5 else format(r["roi"], ".0%")}</td></tr>')

        def x3row(r, med=med):
            flag = ''
            if r['roi'] is not None and med:
                ratio = r['roi'] / med
                flag = 'bad' if ratio > 2 or ratio < 0.5 else ('warn' if ratio > 1.5 or ratio < 0.67 else '')
            val = f'${r["val"]:.1f}' if r['val'] else '—'
            roi = f'{r["roi"]:.0%}' if r['roi'] else '—'
            return (f'<tr class="{flag}"><td>{html.escape(r["desc"])}<span class="sub">{r["pool"]}池</span></td><td>{QN.get(r["q"], r["q"])}</td>'
                    f'<td>{r["h"]:g}h</td><td>{r["pts"]}</td><td>{val}</td><td>{roi}</td></tr>')
        th = '<tr><th>任务</th><th>品质</th><th>限时</th><th>积分</th><th>要求价值</th><th>ROI</th></tr>'
        lt = f'<table><thead>{th}</thead><tbody>{"".join(map(p2row, L)) or "<tr><td colspan=6 class=na>P2 无同类</td></tr>"}</tbody></table>'
        rt = f'<table><thead>{th}</thead><tbody>{"".join(map(x3row, R)) or "<tr><td colspan=6 class=na>远航赛无同类</td></tr>"}</tbody></table>'
        meds = (f' · P2 同组中位 ROI {"&gt;500%（P2 活跃类按行为价值定价，分给得很松，不和远航赛比 ROI）" if med > 5 else format(med, ".0%")}' if med else '')
        if med and med > 5:
            med = None  # 不拿它标黄红
        blocks.append(f'<h3>{html.escape(name)} <small>P2 {len(L)} 条 · 远航赛 {len(R)} 条{meds}</small></h3>'
                      f'<div class="cmp"><div class="tw"><div class="cap">P2 帮派运动会</div>{lt}</div><div class="tw"><div class="cap">远航赛（现行）</div>{rt}</div></div>')
    return (f'<section id="cmp"><h2>同类任务对比：P2 vs 远航赛 <small>P2 = GSheet「奖励数值设计42调整」{len(p2)} 条 · 远航赛 = df 青铜~黄金个人池 + 联盟池</small></h2>'
            f'<p class="use">两边都是 1 积分 = $0.10；ROI = 积分价值 ÷ 要求价值（远航赛只有加速、钻石、带单价道具能算）。远航赛 ROI 偏离 P2 同组中位：'
            f'<span class="pill warn">1.5 倍以上</span><span class="pill bad">2 倍以上</span>。价值换算：P2 1CD = $0.004，远航赛 1 钻 = $0.002。</p>{"".join(blocks)}</section>')


TARGET_ROI = {'1': 0.90, '2': 0.68, '3': 0.60}  # 三档锚点（!3965 后加速/钻石/美酒等 M1 任务的 ROI）
STD_PTS = {'1': 90, '2': 210, '3': 300}


def _nice10(x):
    return max(10, int(round(x / 10.0)) * 10)


def _nice_cnt(x):
    if x < 10:
        return max(1, int(round(x)))
    import math
    p = 10 ** (int(math.floor(math.log10(x))) - 1)
    return int(round(x / p) * p)


def adjust_section():
    """积分/数量调整建议：ROI 偏离本档目标 1.5 倍以上的任务，各给「改积分」「改数量」两种算法，并推荐一种。付费不动。"""
    rows = []
    for t in tasks:
        if t['Pool'] not in ('9311', '9312') or t['TaskType'] == '901':  # 史诗/传说池同规则 ×1.3，不重复列
            continue
        q = t['Quality']
        if q not in TARGET_ROI:
            continue
        uv, meth, conf = unit_value(t)
        if not uv:
            continue
        cnt, pts = int(t['Count']), int(t['Score'])
        need_usd = uv * cnt / 500
        roi = pts * 0.1 / need_usd
        ratio = roi / TARGET_ROI[q]
        if 1 / 1.5 <= ratio <= 1.5:
            continue
        new_pts = _nice10(need_usd * 10 * TARGET_ROI[q])           # 数量不动
        new_cnt = _nice_cnt(pts * 0.1 / TARGET_ROI[q] * 500 / uv)    # 积分不动
        pick = 'pts' if 0.5 * STD_PTS[q] <= new_pts <= 2 * STD_PTS[q] else 'cnt'
        rows.append((t, q, cnt, pts, need_usd, roi, ratio, new_pts, new_cnt, pick, meth, conf))
    rows.sort(key=lambda r: (r[0]['Pool'], -abs(__import__('math').log(r[6]))))
    weak = [r for r in rows if r[11] in ('低', '无锚') or r[10].startswith(('M2-日常', 'M3'))]
    rows = [r for r in rows if r not in weak]
    weak_txt = '；'.join(f'{html.escape(r[0].get("备注", ""))}（{QN[r[1]]}，{"太便宜" if r[6] > 1 else "太贵"} ×{r[6] if r[6] > 1 else 1 / r[6]:.0f}）' for r in weak)
    body = []
    for t, q, cnt, pts, need, roi, ratio, np_, nc, pick, meth, conf in rows:
        kind = '太便宜' if ratio > 1 else '太贵'
        low = conf in ('低', '无锚') or meth.startswith(('M2-日常', 'M3'))
        body.append(
            f'<tr class="{"bad" if ratio > 2 or ratio < 0.5 else "warn"}"><td>{html.escape(t.get("备注", ""))}<span class="sub">{t["ID"]} · 池 {t["Pool"]} · {meth}·{conf}{" · 价值依据弱，仅参考" if low else ""}</span></td>'
            f'<td>{QN[q]}</td><td>{cnt:,} / {pts} 分</td><td>${need:,.1f}</td><td>{roi:.0%}<span class="sub">{kind} ×{ratio if ratio > 1 else 1 / ratio:.1f}</span></td>'
            f'<td class="{"hl" if pick == "pts" else ""}">{cnt:,} / <b>{np_} 分</b></td><td class="{"hl" if pick == "cnt" else ""}"><b>{nc:,}</b> / {pts} 分</td>'
            f'<td>{"改积分" if pick == "pts" else "改数量"}</td></tr>')
    th = ('<tr><th>任务</th><th>品质</th><th>现行 数量/积分</th><th>要求价值</th><th>现行 ROI</th>'
          '<th>方案一：数量不动，积分改为</th><th>方案二：积分不动，数量改为</th><th>推荐</th></tr>')
    return (f'<section id="adj"><h2>积分 / 数量调整建议 <small>价值可靠的 {len(rows)} 条 · 青铜~黄金池（史诗/传说池同规则 ×1.3）· ROI 偏离本档目标 1.5 倍以上 · 付费任务不动</small></h2>'
            f'<p class="use">本档目标 ROI：稀有 90% / 史诗 68% / 传说 60%（= 加速、钻石、美酒等有直接单价的任务现在的水平）。'
            f'调完积分若仍在标准分 90/210/300 的 0.5~2 倍内就推荐改积分，否则推荐改数量（偏太多，光改积分会让一条任务的分过高或过低）。'
            f'红底 = 偏 2 倍以上，黄底 = 偏 1.5~2 倍。单价见各池大表「评估依据」列，木板按 json 里的 50 钻算（单价表 UNIT 写 300，待定）。</p>'
            f'<div class="tw"><table><thead>{th}</thead><tbody>{"".join(body)}</tbody></table></div>'
            f'<h3>价值依据弱、不给数值的 {len(weak)} 条 <small>（日常倍数 / P2 类比 / 策划参考价 / 可信度低）</small></h3>'
            f'<p class="use">这些任务的「要求价值」是估的，按它倒推的积分或数量会失真（例如竞技场胜利会算出 120 次，超过每日 15 次上限）。建议改按自然完成率定数量（同集结做法），积分保持本档标准分。</p>'
            f'<p class="use">{weak_txt}</p></section>')


def pricing_section():
    """定价总表（同 P2「奖励数值设计」任务表格式）：任务行为 | 品质 | 行为成本价值 | 积分 | 积分价值 | ROI | 依据 | 建议。青铜~黄金个人池 + 联盟池。"""
    import math
    body = []
    n_adj = n_weak = 0
    for pid, pname in (('9311', '个人'), ('9312', '联盟')):
        ts = [t for t in tasks if t['Pool'] == pid]
        ts.sort(key=lambda t: (int(t['TaskType']), t.get('Parameter1', ''), t['Quality']))
        for t in ts:
            q = t['Quality']
            cnt, pts = int(t['Count'] or 0), int(t['Score'] or 0)
            uv, meth, conf = unit_value(t)
            cost = uv * cnt / 500 if uv else None
            pv = pts * 0.1
            roi = pv / cost if cost else None
            weak = (not uv) or conf in ('低', '无锚') or meth.startswith(('M2-日常', 'M3'))
            adv, cls = '', ''
            if roi is not None and q in TARGET_ROI and t['TaskType'] != '901':
                ratio = roi / TARGET_ROI[q]
                if not (1 / 1.5 <= ratio <= 1.5):
                    cls = 'bad' if (ratio > 2 or ratio < 0.5) else 'warn'
                    if weak:
                        adv = f'{"偏便宜" if ratio > 1 else "偏贵"} ×{ratio if ratio > 1 else 1 / ratio:.1f}（价值是估的，按完成率定）'
                        n_weak += 1
                    else:
                        np_ = _nice10(cost * 10 * TARGET_ROI[q])
                        nc = _nice_cnt(pts * 0.1 / TARGET_ROI[q] * 500 / uv)
                        adv = (f'积分改 <b>{np_}</b>' if 0.5 * STD_PTS[q] <= np_ <= 2 * STD_PTS[q] else f'数量改 <b>{nc:,}</b>')
                        n_adj += 1
            basis = f'{meth}·{conf}' if uv else '无锚'
            if FINAL:
                cls = ''
            body.append(
                f'<tr class="{cls}{" weak" if weak else ""}"><td>{html.escape(t.get("备注", ""))}<span class="sub">{pname}池 · {t["ID"]}</span></td>'
                f'<td>{QN.get(q, q)}</td><td>{f"${cost:,.1f}" if cost else "—"}<span class="sub">{f"{cost * 500:,.0f} 钻" if cost else ""}</span></td>'
                f'<td>{pts}</td><td>${pv:,.0f}</td><td>{f"{roi:.0%}" if roi else "—"}</td>'
                f'<td><span class="sub" style="display:inline">{html.escape(basis)}</span></td>' + ('' if FINAL else f'<td>{adv}</td>') + '</tr>')
    th = ('<tr><th>任务行为</th><th>品质</th><th>行为成本价值</th><th>积分</th><th>积分价值</th><th>ROI</th><th>价值依据</th>'
          + ('' if FINAL else '<th>建议（目标 ROI 稀有 90% / 史诗 68% / 传说 60%）</th>') + '</tr>')
    return (f'<section id="price"><h2>定价总表 <small>青铜~黄金 个人池 + 联盟池（史诗/传说池同规则，数量 ×1.3）· 格式同 P2「奖励数值设计」任务表</small></h2>' + ("<p class='use'>行为成本价值 = 做完这条任务要花掉的东西值多少钱（单价表 UNIT，1$ = 500 钻）；积分价值 = 积分 × $0.10；ROI = 积分价值 ÷ 行为成本价值。付费任务按价位天然高 ROI；灰字 = 价值是估的。</p>" if FINAL else (f'<p class="use">行为成本价值 = 做完这条任务要花掉的东西值多少钱；积分价值 = 积分 × $0.10；ROI = 积分价值 ÷ 行为成本价值。'
            f'偏离本档目标 1.5 倍以上标黄、2 倍以上标红；可靠的 {n_adj} 条直接给出改积分或改数量的建议，价值是估出来的 {n_weak} 条（灰字）只给方向。'
            f'付费任务按价位天然高 ROI，不参与。木板按 50 钻（纯直购包；单价表 UNIT 写 300，待定），加速按 800 钻/小时（用户定暂不改）。</p>'))
            + f'<div class="tw"><table><thead>{th}</thead><tbody>{"".join(body)}</tbody></table></div></section>')


nav_final = '<a href="#basic">基础数值</a><a href="#mult">行为倍率</a><a href="#icon">任务图标</a><a href="#stage">公会累计档</a><a href="#pass">个人通行证</a><a href="#price">任务 ROI</a>' + nav
nav = '<a href="#price">定价总表</a><a href="#adj">调整建议</a><a href="#cmp">P2 同类对比</a><a href="#diff">调整前后</a><a href="#p2">P2 对照</a><a href="#bounty">X3 悬赏令对照</a>' + nav
if FINAL:
    os.environ['X3_TASK_MULT'] = '1'
    nav = nav_final
    sections = basic_section() + mult_section() + icon_section() + stage_section() + pass_section() + pricing_section() + ''.join(pool_section(pid, t) for pid, t in POOL_ORDER)
else:
    sections = (basic_section() if os.environ.get("X3_TASK_MULT") else "") + mult_section() + (stage_section() + pass_section() if os.environ.get("X3_TASK_MULT") else "") + (diff_section() if DIFF_NOTE else "") + pricing_section() + adjust_section() + compare_section() + ("" if DIFF_NOTE else diff_section()) + p2_section() + bounty_section() + ''.join(pool_section(pid, t) for pid, t in POOL_ORDER)
page = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{'远航赛数值确定版' if FINAL else '远航赛任务池'}</title><style>
:root{{--bg:#f6f4ef;--fg:#1f2328;--mut:#6b7280;--card:#fff;--line:#e5e1d8;--a:#1f6feb;--ca:#2e7d32;--cb:#1565c0;--cc:#b45309}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#14171c;--fg:#e6e6e6;--mut:#9aa3ad;--card:#1d2128;--line:#2c323b;--a:#58a6ff;--ca:#66bb6a;--cb:#64b5f6;--cc:#f0a54a}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}}
header{{padding:20px 16px 8px;max-width:1200px;margin:auto}} h1{{margin:0 0 4px;font-size:22px}} .meta{{color:var(--mut);font-size:12px}}
nav{{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 16px;display:flex;gap:8px;flex-wrap:wrap;z-index:2}}
nav a{{color:var(--a);text-decoration:none;font-size:13px;padding:2px 8px;border:1px solid var(--line);border-radius:12px}}
main{{max-width:1200px;margin:auto;padding:0 16px 40px}} section{{margin-top:28px}} h2{{font-size:18px;margin:0}} h2 small{{color:var(--mut);font-weight:400;font-size:12px}}
.use{{color:var(--mut);margin:4px 0 10px;font-size:13px}} .cards{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 12px}} .card .k{{font-size:12px;color:var(--mut)}} .card .v{{font-size:16px;font-weight:600}}
.tw{{overflow-x:auto;border:1px solid var(--line);border-radius:8px;background:var(--card)}} table{{border-collapse:collapse;width:100%;min-width:760px}}
th,td{{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}} th{{font-size:12px;color:var(--mut);font-weight:600;position:sticky;top:0;background:var(--card)}}
td.name{{min-width:220px}} .sub{{display:block;font-size:11px;color:var(--mut)}} td.num{{white-space:nowrap}} td.na{{color:var(--mut)}}
.tag{{font-size:12px;padding:1px 6px;border-radius:4px;border:1px solid currentColor;white-space:nowrap}} .c1{{color:var(--ca)}} .c2{{color:var(--cb)}} .c3{{color:var(--cc)}}
.legend{{color:var(--mut);font-size:12px;margin-top:6px}} td.hl{{background:rgba(31,111,235,.08)}} td.basis{{min-width:260px;max-width:380px;background:rgba(127,127,127,.06)}} details{{margin-top:10px}} b.rb{{color:#c0392b}} b.rl{{color:#b45309}} td.chg{{background:rgba(127,127,127,.12)}} tr.add td.name{{border-left:3px solid var(--ca)}} tr.del td{{opacity:.55;text-decoration:line-through}} h3{{font-size:15px;margin:16px 0 6px}} .cmp{{display:grid;grid-template-columns:1fr 1fr;gap:10px}} @media (max-width:900px){{.cmp{{grid-template-columns:1fr}}}} .cmp table{{min-width:0}} .cap{{font-size:12px;font-weight:600;padding:6px 10px;color:var(--mut);border-bottom:1px solid var(--line)}} tr.warn td{{background:rgba(240,165,74,.18)}} tr.bad td{{background:rgba(220,60,60,.18)}} tr.weak td:first-child{{color:var(--mut)}} .pill{{display:inline-block;padding:0 6px;margin:0 4px;border-radius:4px;font-size:12px}} .pill.warn{{background:rgba(240,165,74,.25)}} .pill.bad{{background:rgba(220,60,60,.25)}} h3 small{{color:var(--mut);font-weight:400}} summary{{cursor:pointer;color:var(--a)}}
</style></head><body><header><h1>{'公会远航赛 · 数值（确定版）' if FINAL else '公会远航赛 · 任务池总览'}</h1>
<div class="meta">配置版本 {sha} · 每行=同一任务的三档；「抽中」=该条在本池按权重被抽到的概率 · 内容类 A 活跃（吃活跃度加成）/ B 导流 / C 消费</div></header>
<nav>{nav}</nav><main>{sections}<p class="legend">按「本类抽中」从高到低排序。满级忽略：建筑/科研满级的玩家抽不到对应任务。</p></main></body></html>'''
if FINAL:
    page = re.sub(r'\(用户\d+-\d+定[^)]*\)', '', page)  # 确定版不留决策过程备注
io.open(sys.argv[1], 'w', encoding='utf-8').write(page)
print('ok', sys.argv[1], len(tasks))
