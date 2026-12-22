# -*- coding: utf-8 -*-
"""
X3 节日封包前机检（只读）
=========================
一条命令把「脚本判得了的」全部跑一遍，输出 markdown 报告（BLOCK / WARN / OK）。
判不了的（美术语义、数值合理性、真机表现）不在这里，见 references/checklist.md 的闸2/闸3。

用法：
    python precheck.py --repo C:\\x3-project\\gdconfig --group 147,148 \\
        --ref origin/dev_festival [--prev-kw 马戏,深海] \\
        [--client C:\\x3-project] [--out report.md]

☠ 只读：全程不写 repo，只往 --out 写报告。
☠ --ref 必填且固定为commit SHA；配置与Server代码只读该tip。iGame仅GET完整分页。
"""
import argparse, csv, io, os, re, subprocess, sys, collections, json
from payment_links import Audit, GitSource

csv.field_size_limit(10 ** 7)

# ---------- tsv 读取（csv-aware：表头块里有跨行 cell，裸 split('\t') 会散架） ----------

HEADER_ROWS = 6          # L0..L5 是表头块，L5=英文字段名，数据从 L6 起
TEXT_HEADER_ROWS = 4     # i18n/Text__Text.tsv 数据从 L4 起


class Table(object):
    def __init__(self, name, rows, header_rows):
        self.name = name
        self.head = rows[:header_rows]
        self.rows = rows[header_rows:]
        self.col = {}
        if len(self.head) >= header_rows:
            for i, c in enumerate(self.head[header_rows - 1]):
                c = c.strip()
                if c and c not in self.col:
                    self.col[c] = i

    def c(self, row, name, default=''):
        i = self.col.get(name)
        if i is None or i >= len(row):
            return default
        return row[i]


def _read_tsv_text(repo, rel, ref):
    path = os.path.join(repo, rel)
    if ref:
        # ☠☠ C:/x3-project/gdconfig 本身是**老仓的 nested checkout**：
        # `git -C 它 show origin/xxx:tsv/...` 读到的是老仓。真源只认「在仓根 git show + 路径带 gdconfig/ 前缀」。
        # 2026-09-22 实测：同名 ref 两边指向不同 commit，老仓 Text 表 43785 行 / 真源 46259 行，
        #          据此误报过「i18n 缺 key」（实际真源里都有）。
        repo_n = os.path.normpath(repo)
        parent, leaf = os.path.split(repo_n)
        rel_u = rel.replace(chr(92), '/')
        if leaf.lower() == 'gdconfig' and os.path.exists(os.path.join(parent, '.git')):
            cwd, spec = parent, 'gdconfig/' + rel_u
        else:
            cwd, spec = repo_n, rel_u
        out = subprocess.run(['git', '-C', cwd, 'show', '%s:%s' % (ref, spec)],
                             capture_output=True)
        if out.returncode != 0:
            raise IOError('git show 失败 %s:%s -> %s' % (ref, rel, out.stderr.decode('utf-8', 'ignore')[:200]))
        return out.stdout.decode('utf-8', 'ignore')
    with io.open(path, encoding='utf-8', newline='') as f:
        return f.read()


_CACHE = {}


def load(repo, rel, ref, header_rows=HEADER_ROWS):
    key = (os.path.abspath(repo), rel, ref)
    if key in _CACHE:
        return _CACHE[key]
    txt = _read_tsv_text(repo, rel, ref)
    rows = list(csv.reader(io.StringIO(txt, newline=''), delimiter='\t'))
    t = Table(rel, rows, header_rows)
    _CACHE[key] = t
    return t


# ---------- 结果收集 ----------

class Report(object):
    def __init__(self):
        self.items = []          # (level, check, msg)
        self.notes = []

    def block(self, chk, msg):
        self.items.append(('BLOCK', chk, msg))

    def warn(self, chk, msg):
        self.items.append(('WARN', chk, msg))

    def ok(self, chk, msg):
        self.items.append(('OK', chk, msg))

    def render(self, title):
        order = {'BLOCK': 0, 'WARN': 1, 'OK': 2}
        icon = {'BLOCK': '🔴', 'WARN': '🟡', 'OK': '✅'}
        n = collections.Counter(l for l, _, _ in self.items)
        out = [u'# %s' % title, u'',
               u'**BLOCK %d · WARN %d · OK %d**' % (n['BLOCK'], n['WARN'], n['OK']), u'']
        for line in self.notes:
            out.append(line)
        if self.notes:
            out.append(u'')
        out.append(u'| | 检查项 | 结论 |')
        out.append(u'|---|---|---|')
        for lvl, chk, msg in sorted(self.items, key=lambda x: (order[x[0]], x[1])):
            out.append(u'| %s | %s | %s |' % (icon[lvl], chk, msg.replace('|', '\\|').replace('\n', '<br>')))
        return u'\n'.join(out)


def _split_list(s):
    return [x for x in re.split(r'[,|;]', (s or '').strip()) if x]


def _recycle_pairs(s):
    """ItemRecycle = "源,目标|源,目标" """
    out = []
    for seg in (s or '').split('|'):
        parts = [x.strip() for x in seg.split(',') if x.strip()]
        if len(parts) >= 2:
            out.append((parts[0], parts[1]))
    return out


# ---------- 各项检查 ----------

def check_bug_coverage(rep, mine, ao):
    """历史 BUG → 有没有变成复查项/机检项（2026-10-26 加）。
    ☠ 周年 X3NEW-3673（勋章按钥匙价回收）10-03 就进了 _bug_index（机器自动刷），但从没写进
    bug_library_by_type.md / checklist.md / 本脚本 ⇒ 万圣 101352 照犯。索引自动长、复查项靠手工补，两边必漂。
    做法：本节日 ActvType 命中的玩法段 + 非 ActvType 维度段（邮件补发回收/排行榜/外显…全收），
    A/B 级单号若在三份「复查载体」里一次都没出现 ⇒ 没转成检查 ⇒ 报出来。"""
    refs = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references'))
    idx_p = os.path.join(refs, '_bug_index.md')
    if not os.path.exists(idx_p):
        rep.warn(u'BUG-00 历史单覆盖', u'没有 _bug_index.md，先跑 bug_library.py --refresh')
        return
    carriers = u''
    for p in (os.path.join(refs, 'bug_library_by_type.md'), os.path.join(refs, 'checklist.md'),
              os.path.abspath(__file__)):
        carriers += io.open(p, encoding='utf-8').read()
    types = set(ao.c(r, 'ActvType') for r in mine)
    miss, sec_hit = [], False
    for line in io.open(idx_p, encoding='utf-8'):
        m = re.match(u'## (.+?)（(.+?)）', line)
        if m:
            dim = m.group(2)
            sec_hit = u'非ActvType' in dim or bool(types & set(dim.split('/')))
            sec = m.group(1)
            continue
        m = re.match(r'- `X3NEW-(\d+)` (\S+) \[([AB])\] (.*)', line)
        if sec_hit and m and (u'X3NEW-' + m.group(1)) not in carriers and m.group(1) not in carriers:
            miss.append(u'%s X3NEW-%s [%s] %s' % (sec, m.group(1), m.group(3), m.group(4)[:40]))
    miss = sorted(set(miss))
    if miss:
        rep.block(u'BUG-01 历史单未转成检查',
                  u'%d 条 A/B 级历史单在复查项/清单/机检里都没有：逐条判「换个活动会不会再犯」，'
                  u'会就按 bug_library_by_type.md §3 写复查项或加机检，再重跑。%s' % (len(miss), u'；'.join(miss[:15])))
    else:
        rep.ok(u'BUG-01 历史单未转成检查', u'本节日涉及玩法的 A/B 级历史单都已有复查项或机检')


def check_ao(rep, repo, ref, groups, prev_kw, ao_ids=()):
    """ActvOnline 主表：本节日 hub 下全部活动的结构性红旗"""
    ao = load(repo, 'tsv/ActvOnline__ActvOnline.tsv', ref)
    mine = [r for r in ao.rows if ao.c(r, 'GroupId') in groups or ao.c(r, 'ID') in ao_ids]
    if not mine:
        rep.block(u'AO-00 活动清单', u'GroupId=%s 一行都没捞到——组号错了或读错分支/ref' % ','.join(groups))
        return [], ao
    rep.notes.append(u'本次范围：GroupId=%s，共 **%d** 个活动' % (','.join(groups), len(mine)))
    rep.notes.append(u'')
    rep.notes.append(u'| ID | 备注 | 活动名 | Type | IsOn | TC | Group |')
    rep.notes.append(u'|---|---|---|---|---|---|---|')
    for r in mine:
        rep.notes.append(u'| %s | %s | %s | %s | %s | %s | %s |' % (
            ao.c(r, 'ID'), ao.c(r, '列1')[:22], ao.c(r, 'ActvName')[:22], ao.c(r, 'ActvType'),
            ao.c(r, 'IsOn'), ao.c(r, 'TimeController'), ao.c(r, 'GroupId')))

    # IsOn
    off = [ao.c(r, 'ID') for r in mine if ao.c(r, 'IsOn') != '1']
    (rep.warn if off else rep.ok)(u'AO-01 IsOn=1',
                                  u'IsOn≠1 ⇒ 整行不导出。确认是有意下架；'
                                  u'☠ 63 类「配好暂不上架」靠删 PackTypeInfo 行，IsOn=0 拦不住商城入口：%s'
                                  % ','.join(off) if off
                                  else u'%d 个活动 IsOn 全为 1' % len(mine))

    # MailID：除 ActvType=8 外必填（历史上克隆源本身就是空的，不能"照抄就行"）
    bad = [ao.c(r, 'ID') for r in mine
           if ao.c(r, 'ActvType') != '8' and not ao.c(r, 'MailID').strip()]
    (rep.block if bad else rep.ok)(u'AO-02 MailID 兜底',
                                   u'MailID 为空（未领奖励会被服务端静默吞掉）：%s' % ','.join(bad) if bad
                                   else u'非 Type8 活动 MailID 全部已填')

    # ServerMergeShield：2026-08-18 政策定案 = 节日活动一律 shield=1（合服后各服独立玩）
    # ⚠️ 跨服部署的活动 shield 无效（IsCrossActivity 直接跳过判断），空着也不算错
    bad = [ao.c(r, 'ID') for r in mine
           if ao.c(r, 'ServerMergeShield').strip() in ('', '0')
           and ao.c(r, 'CrossServerRank').strip() != '1']
    (rep.warn if bad else rep.ok)(u'AO-03 合服屏蔽',
                                  u'shield 为空（现行政策=节日活动一律 1；历史上被错误改动冲空过三次）：%s'
                                  % ','.join(bad) if bad
                                  else u'非跨服活动 ServerMergeShield 全部为 1')

    # TopResource(c33) 展示道具：同节日应一致
    dist = collections.defaultdict(list)
    for r in mine:
        v = ao.c(r, 'TopResource').strip()
        if v:
            dist[v].append(ao.c(r, 'ID'))
    if len(dist) > 1:
        rep.warn(u'AO-04 顶部展示道具 c33',
                 u'组内出现 %d 种取值，逐个确认不是上期残留：%s' % (
                     len(dist), u'；'.join(u'%s→%s' % (k, ','.join(v)) for k, v in dist.items())))
    else:
        rep.ok(u'AO-04 顶部展示道具 c33', u'组内取值一致：%s' % (list(dist) or [u'（全空）'])[0])

    # ItemRecycle(c44)：格式 = "源道具,目标道具|源道具,目标道具"
    # 真冲突 = 同一个源道具被两个活动声明、且转换目标不同（同目标是全局惯例，不算）
    owner = collections.defaultdict(set)
    for r in ao.rows:
        for pair in _recycle_pairs(ao.c(r, 'ItemRecycle')):
            owner[pair[0]].add((pair[1], ao.c(r, 'ID')))
    conflict = []
    for r in mine:
        me = ao.c(r, 'ID')
        for src, dst in _recycle_pairs(ao.c(r, 'ItemRecycle')):
            others = sorted({(d, a) for d, a in owner[src] if a != me and d != dst})
            if others:
                conflict.append(u'%s 把 %s 转成 %s，但 %s 把它转成别的' % (
                    me, src, dst, ','.join(u'%s(→%s)' % (a, d) for d, a in others[:4])))
    (rep.block if conflict else rep.ok)(u'AO-05 道具回收 c44 冲突',
                                        u'；'.join(conflict) if conflict
                                        else u'无「同源道具、不同转换目标」的冲突')

    # AO-05b旧启发式已由PAY-D替代：兑换币=11001x1，抽奖道具=R2100x1钻。
    # 不再把100钻/钥匙写成正常，也不按名字猜回收类别。

    # ActvRule / RuleTips 共用（1017=全项目 BP 通用 / 15007=累充通用，属正常共用）
    generic = {'1017', '15007'}
    ext = []
    mine_ids = set(ao.c(m, 'ID') for m in mine)
    for r in mine:
        for rid in _split_list(ao.c(r, 'ActvRule')):
            if rid in generic:
                continue
            outside = [ao.c(x, 'ID') for x in ao.rows
                       if ao.c(x, 'ID') not in mine_ids and rid in _split_list(ao.c(x, 'ActvRule'))]
            if outside:
                ext.append(u'%s 的 RuleTips %s 与组外活动 %s 共用' % (ao.c(r, 'ID'), rid, ','.join(outside[:4])))
    (rep.warn if ext else rep.ok)(u'AO-06 规则文本独占',
                                  u'含玩法描述的规则禁共用（改内容会连源节日一起改），逐条判：<br>%s'
                                  % u'<br>'.join(sorted(set(ext))) if ext
                                  else u'RuleTips 未与组外活动共用（通用规则 1017/15007 已豁免）')

    # Priority 重复
    pr = collections.defaultdict(list)
    for r in mine:
        pr[ao.c(r, 'Priority').strip()].append(ao.c(r, 'ID'))
    dup = {k: v for k, v in pr.items() if k and len(v) > 1}
    (rep.warn if dup else rep.ok)(u'AO-07 入口排序',
                                  u'Priority 重复（同值时按 AO 号升序，新活动会掉到组末）：%s' %
                                  u'；'.join(u'%s→%s' % (k, ','.join(v)) for k, v in dup.items()) if dup
                                  else u'Priority 无重复')

    # Icon / Img 复用
    for field, label in (('ActvIcon', u'活动图标'), ('ActvImg', u'活动背景')):
        d = collections.defaultdict(list)
        for r in mine:
            v = ao.c(r, field).strip()
            if v:
                d[v].append(ao.c(r, 'ID'))
        dup = {k: v for k, v in d.items() if len(v) > 1}
        if dup:
            rep.warn(u'AO-08 %s 复用' % label,
                     u'多个活动共用同一张图，玩家分不清入口：%s' %
                     u'；'.join(u'%s→%s' % (k, ','.join(v)) for k, v in dup.items()))
        else:
            rep.ok(u'AO-08 %s 复用' % label, u'无复用')

    # TC=0 且不在调度表 → 既不会自己开、也没人带它开
    sched = load(repo, 'tsv/ActvOnline__ActvGroupSchedule.tsv', ref)
    # ☠ 2026-09-22 修：原来把 MainActvID 也塞进 bound，导致**宿主被报成「禁止单独提单」**——
    # 完全反了。宿主(MainActvID)是带着子活动开的那个，**它必须提单**；
    # 只有出现在 ActvID 列的子活动才不能单独提（提了双开）。
    # 实证：102805 周年航海之路是 MainActvID，带 103904/100621/101349/101835/106106 五个子活动。
    children, hosts = set(), set()
    for r in sched.rows:
        for a in _split_list(sched.c(r, 'ActvID')):
            children.add(a)
        h = sched.c(r, 'MainActvID').strip()
        if h:
            hosts.add(h)
    # TC 空 ≠ 永不开启：它靠 iGame 单独提单开，或靠 ActvGroupSchedule 被宿主带开。
    # 两条口径必须分清，否则要么漏提单（活动不出现）、要么重复提单（双开重复结算）。
    need_ticket = [ao.c(r, 'ID') for r in mine
                   if ao.c(r, 'TimeController').strip() in ('', '0')
                   and ao.c(r, 'ID') not in children]
    rep.warn(u'AO-09 需单独提 iGame 单',
             u'TC 空且无绑定行 ⇒ **必须逐个出现在提单清单里**，漏一个该活动就不开：%s' % ','.join(need_ticket)
             if need_ticket else u'（无）')
    child_mine = [ao.c(r, 'ID') for r in mine if ao.c(r, 'ID') in children]
    if child_mine:
        rep.warn(u'AO-10 禁止单独提单',
                 u'在 ActvGroupSchedule 的 **ActvID 列**里（＝子活动），由宿主带开，'
                 u'**单独提单会双开**：%s' % ','.join(child_mine))
    host_mine = [ao.c(r, 'ID') for r in mine if ao.c(r, 'ID') in hosts]
    if host_mine:
        rep.warn(u'AO-10b 宿主必须提单',
                 u'在 **MainActvID 列**里（＝宿主），它带着子活动一起开 —— '
                 u'**漏提单会连同它下面所有子活动一起不开**：%s' % ','.join(host_mine))
    self_tc = [ao.c(r, 'ID') for r in mine if ao.c(r, 'TimeController').strip() not in ('', '0')]
    if self_tc:
        rep.warn(u'AO-11 自带 TimeCycle',
                 u'这些活动靠 TC 自动开，**封包前必须核 TC 的起止时间是本期而不是上期残留**：%s' % ','.join(self_tc))

    # 上期节日残留词
    if prev_kw:
        hits = []
        for r in mine:
            for kw in prev_kw:
                for i, cell in enumerate(r):
                    if kw and kw in cell:
                        hits.append(u'%s col%d 含「%s」：%s' % (ao.c(r, 'ID'), i, kw, cell[:40]))
                        break
        (rep.warn if hits else rep.ok)(u'AO-12 上期残留词',
                                       u'；'.join(hits[:12]) if hits else u'未命中 %s' % ','.join(prev_kw))
    return mine, ao


def check_i18n(rep, repo, ref, mine, ao):
    """活动名/描述的自动 key 在不在 Text 表里（导表不校验 i18n，缺了能一路上线）"""
    txt = load(repo, 'tsv/i18n/Text__Text.tsv', ref, TEXT_HEADER_ROWS)
    keys = set()
    lang_empty = collections.defaultdict(list)
    langs = list(range(3, 19))
    for r in txt.rows:
        # ☠ key 只在 col0：gen_i18n.py:191 = col_values(rows, 0)。
        # col2 表头是「中文修改备份」，实际存的是**旧 key 串**（5086 行有值），
        # 按「col0 空则取 col2」读会把死 key 当成活 key。只活在 col2 的 key 永远不会被导出。
        raw = r[0] if r else ''
        ks = [k.strip() for k in raw.split('|') if k.strip()]
        for k in ks:
            keys.add(k)
            miss = [i for i in langs if i >= len(r) or not r[i].strip()]
            if miss:
                lang_empty[k] = miss
    missing, partial = [], []
    for r in mine:
        aid = ao.c(r, 'ID')
        for field in ('ActvName', 'ActvDesc'):
            if field == 'ActvDesc' and not ao.c(r, 'ActvDesc').strip():
                continue
            k = 'TXT_ActvOnline_%s_%s' % (field, aid)
            if k not in keys:
                missing.append(k)
            elif lang_empty.get(k):
                partial.append(u'%s 缺 %d 个语言列' % (k, len(lang_empty[k])))
    (rep.block if missing else rep.ok)(u'I18N-01 活动名/描述 key',
                                       u'Text 表里没有：%s' % ','.join(missing) if missing
                                       else u'%d 个活动的 ActvName/Desc key 齐全' % len(mine))
    (rep.warn if partial else rep.ok)(u'I18N-02 逐语言完整',
                                      u'；'.join(partial[:10]) if partial else u'命中的 key 16 语无空列')


def check_chain63(rep, repo, ref, mine, ao):
    """ActvType=63 阶梯/链式礼包：唯一入口是商城 PackTypeInfo，活动表根本不引用它"""
    t63 = [r for r in mine if ao.c(r, 'ActvType') == '63' and ao.c(r, 'IsOn') == '1']
    if not t63:
        rep.ok(u'PACK-01 阶梯礼包商城入口', u'本节日无 ActvType=63 活动')
        return
    chain = load(repo, 'tsv/Pack__ChainPack.tsv', ref)
    pti = load(repo, 'tsv/Pack__PackTypeInfo.tsv', ref)
    pti_ids = set(pti.c(r, 'ID') for r in pti.rows)
    chain_by_id = {chain.c(r, 'ID'): r for r in chain.rows}
    bad = []
    for r in t63:
        cid = ao.c(r, 'ChainPackID').strip()
        row = chain_by_id.get(cid)
        if not row:
            bad.append(u'%s 的 ChainPackID=%s 在 ChainPack 表里不存在' % (ao.c(r, 'ID'), cid))
            continue
        first = (_split_list(chain.c(row, 'PackList')) or [''])[0]
        if first not in pti_ids:
            bad.append(u'%s：首档 Pack %s 没有 PackTypeInfo 行 ⇒ 商城里不出现（配置链全绿也点不到）'
                       % (ao.c(r, 'ID'), first))
    (rep.block if bad else rep.ok)(u'PACK-01 阶梯礼包商城入口',
                                   u'；'.join(bad) if bad else u'%d 个 63 类活动的首档均已建 PackTypeInfo 行' % len(t63))


def _festival_packs(repo, ref, mine, ao):
    """本节日付费包全集：累充白名单 ∪ 各活动 ChainPack.PackList"""
    chain = load(repo, 'tsv/Pack__ChainPack.tsv', ref)
    chain_by_id = {chain.c(r, 'ID'): r for r in chain.rows}
    ids = set()
    for r in mine:
        for p in _split_list(ao.c(r, 'RechargePointPackWhitelist')):
            ids.add(p)
        cid = ao.c(r, 'ChainPackID').strip()
        if cid in chain_by_id:
            for p in _split_list(chain.c(chain_by_id[cid], 'PackList')):
                ids.add(p)
        # 2026-11-12：团购(ActvType505)/省省卡/黑金特惠的礼包挂在 ActivityBoundPacks，不走 ChainPack；
        # 之前只圈 ChainPack 导致 RC-02 把团购 5050101~06 漏掉还报「全部在白名单内」(黑五 !5442 审查 PC-037)
        try:
            for p in _split_list(ao.c(r, 'ActivityBoundPacks')):
                ids.add(p)
        except Exception:
            pass
    return ids


def check_packs(rep, repo, ref, mine, ao, prev_kw):
    pack = load(repo, 'tsv/Pack__Pack.tsv', ref)
    ids = _festival_packs(repo, ref, mine, ao)
    if not ids:
        rep.warn(u'PACK-02 付费包全集', u'没圈到任何包（白名单和 ChainPack 都空？）')
        return
    by_id = {pack.c(r, 'ID'): r for r in pack.rows}
    rep.notes.append(u'')
    rep.notes.append(u'圈到本节日付费/链式包 **%d** 个。' % len(ids))

    miss = sorted(i for i in ids if i not in by_id)
    (rep.block if miss else rep.ok)(u'PACK-02 包存在性',
                                    u'白名单/PackList 引用了不存在的 Pack：%s' % ','.join(miss[:15]) if miss
                                    else u'%d 个包全部在 Pack 表里' % len(ids))

    trail, resid, perm, noname = [], [], [], []
    for i in sorted(ids):
        r = by_id.get(i)
        if not r:
            continue
        name = pack.c(r, 'Name')
        if name != name.strip():
            trail.append(i)
        for kw in prev_kw:
            if kw and kw in name:
                resid.append(u'%s→%s' % (i, name.strip()))
                break
        if pack.c(r, 'TimeCycleID').strip() == '6001':
            perm.append(i)
        if not name.strip():
            noname.append(i)
    (rep.warn if trail else rep.ok)(u'PACK-03 主数据名尾空格',
                                    u'Name 带首尾空格（dim.iap 会串桶）：%s' % ','.join(trail[:15]) if trail
                                    else u'无尾空格')
    # ☠ 2026-09-22 纠正：Pack.Name(col35) **不是 dim.iap 的主数据名**，它是 i18n 源文。
    # TableDefLoader.py:97 取 tsv 第5行中文名当 comment，FieldDef.py:58 判 comment 含 "TXT_" ⇒
    # RowObjTransform.py:73-76 导表时整格换成 TXT_Pack_Name_<id>，中文原文不进产物。
    # 真正生效的名字在 Text 表 cn 列；dim.iap 也是拿 key 回查 Text。
    # ⇒ 这里报的是「源文陈旧」：当前零运行时/零 BI 效果，但**下次谁跑 i18n 扫描回写 cn 列就会被刷成上期名**。
    (rep.warn if resid else rep.ok)(u'PACK-04 名字源文残留',
                                    u'Pack.Name(i18n 源文)含上期节日词——当前不生效，'
                                    u'但下次 i18n 扫描回写 cn 会把线上名一起刷掉，先跟 Text 表 cn 对齐：%s'
                                    % u'；'.join(resid[:12]) if resid
                                    else u'Name 源文无上期节日词')
    (rep.warn if noname else rep.ok)(u'PACK-05 主数据名为空',
                                     u'Name 空（dim.iap 归不了桶）：%s' % ','.join(noname[:15]) if noname
                                     else u'Name 全部已填')
    (rep.warn if perm else rep.ok)(u'PACK-06 永久售卖窗',
                                   u'TimeCycleID=6001（活动窗外仍可买）——常驻复用包属正常，节日专属包挂了就是错，逐个判：%s'
                                   % ','.join(perm) if perm else u'无 6001 永久窗')

    # i18n：礼包名
    txt = load(repo, 'tsv/i18n/Text__Text.tsv', ref, TEXT_HEADER_ROWS)
    keys = set()
    for r in txt.rows:
        # ☠ key 只在 col0：gen_i18n.py:191 = col_values(rows, 0)。
        # col2 表头是「中文修改备份」，实际存的是**旧 key 串**（5086 行有值），
        # 按「col0 空则取 col2」读会把死 key 当成活 key。只活在 col2 的 key 永远不会被导出。
        raw = r[0] if r else ''
        for k in raw.split('|'):
            if k.strip():
                keys.add(k.strip())
    nokey = [i for i in sorted(ids) if i in by_id and 'TXT_Pack_Name_%s' % i not in keys]
    (rep.block if nokey else rep.ok)(u'PACK-07 礼包名 i18n',
                                     u'缺 TXT_Pack_Name_*（客户端渲染不出礼包名）：%s' % ','.join(nokey[:15]) if nokey
                                     else u'礼包名 key 齐全')


def check_whitelist(rep, repo, ref, mine, ao):
    """Compatibility entry: RC-01/02 now delegate to exact per-AO PAY-A."""
    from types import SimpleNamespace
    args = SimpleNamespace(group='', ao=','.join(ao.c(r, 'ID') for r in mine),
        as_of='', exemptions='', schedule_json='',
        prev_group='', balances_json='', igame_snapshot='', igame_env='prod', repo=repo)
    Audit(GitSource(repo, ref), args, rep).check_a()


def check_exchange_sort(rep, repo, ref, mine, ao):
    """兑换/集市：Sort 漏填默认 0 → 最贵的 SKU 排到列表最末"""
    ex = load(repo, 'tsv/ActvExchange__ActvExchange.tsv', ref)
    have = set(ex.c(r, 'ContentID') for r in ex.rows)
    cids = set()
    for r in mine:
        for v in (ao.c(r, 'ContentID'), ao.c(r, 'ExchangeActvID')):
            if v.strip() and v.strip() in have:
                cids.add(v.strip())
    rows = [r for r in ex.rows if ex.c(r, 'ContentID') in cids]
    if not rows:
        rep.ok(u'EX-01 兑换 SKU 排序', u'本节日无 ActvExchange 行（或 ContentID 未识别）')
        return
    zero = [ex.c(r, 'ID') for r in rows if ex.c(r, 'Sort').strip() in ('', '0')]
    (rep.block if zero else rep.ok)(u'EX-01 兑换 SKU 排序',
                                    u'Sort 为空/0 会排到列表最末：%s' % ','.join(zero[:15]) if zero
                                    else u'%d 行 Sort 均已显式填写' % len(rows))
    # 价格与位次同向
    bad = []
    for cid in sorted(cids):
        g = [r for r in rows if ex.c(r, 'ContentID') == cid]
        pr = [(ex.c(r, 'Sort'), ex.c(r, 'NeedItemNum'), ex.c(r, 'ID')) for r in g]
        try:
            pr = [(int(a or 0), int(b or 0), c) for a, b, c in pr]
        except ValueError:
            continue
        top = sorted(pr, key=lambda x: -x[1])[:1]
        if top and pr and top[0][0] < max(x[0] for x in pr):
            bad.append(u'%s：最贵的 %s 不在最前' % (cid, top[0][2]))
    if bad:
        rep.warn(u'EX-02 贵的排前面', u'；'.join(bad[:10]))


def check_bp_rowid(rep, repo, ref):
    """BP 档位行 id 硬契约：id 必须 == Group*100+Level（引擎按 id%100 反解等级，不看 Level 列）

    违反的后果不是导表报错，而是运行时静默错位：头部等级显示成 id%100（如 39 级）、
    进度条分母查 Group*100+错等级 查不到 → 显示 "27165 / 0"、满级判定失效、
    钻石买等级取 null.UpgradeTotalPrice 直接 NRE。
    （2026-09-22 挖孔海底探秘通行证实证：组 9203 的 20 行被克隆成 9202 号段 920221-920240）

    组没有任何 BattlePassScore/ActvBpFund 行引用 = 死组，降级为 WARN（如组 200）。
    """
    specs = [
        (u'BP-01 BP 档位行 id=组×100+等级',
         'tsv/ActvBattlePassScore__BattlePassScoreReward.tsv',
         'tsv/ActvBattlePassScore__BattlePassScore.tsv'),
        (u'BP-02 BpFund 档位行 id=组×100+等级',
         'tsv/ActvBpFundReward__ActvBpFundReward.tsv',
         'tsv/ActvBpFund__ActvBpFund.tsv'),
    ]
    for title, rel, owner_rel in specs:
        try:
            t = load(repo, rel, ref)
        except Exception as e:                     # noqa
            rep.warn(title, u'读表失败，跳过：%s' % e)
            continue
        if not all(k in t.col for k in ('ID', 'Group', 'Level')):
            rep.warn(title, u'%s 表头无 ID/Group/Level 字段，跳过' % rel)
            continue
        live = set()
        try:
            ot = load(repo, owner_rel, ref)
            gcol = 'RewardGroup' if 'RewardGroup' in ot.col else 'Group'
            live = set(ot.c(r, gcol).strip() for r in ot.rows if ot.c(r, gcol).strip())
        except Exception:                          # noqa
            pass
        bad_live, bad_dead = [], []
        for r in t.rows:
            i, g, lv = t.c(r, 'ID').strip(), t.c(r, 'Group').strip(), t.c(r, 'Level').strip()
            if not (i and g and lv):
                continue
            try:
                want = int(g) * 100 + int(lv)
            except ValueError:
                continue
            if int(i) != want:
                item = u'%s(组%s 等级%s → 应为 %d)' % (i, g, lv, want)
                (bad_live if g in live else bad_dead).append(item)
        if bad_live:
            rep.block(title, u'行 id 违反 组×100+等级，等级/进度会静默错位：<br>%s'
                             % u'<br>'.join(bad_live[:20]))
        elif bad_dead:
            rep.warn(title, u'仅死组（无活动引用）违反公式，可忽略：%s' % u'，'.join(bad_dead[:5]))
        else:
            rep.ok(title, u'%d 行全部满足 id==组×100+等级' % len(t.rows))


# ---------- 2026-11-16 黑五实证三项：背景尺寸 / 皮肤展示 SBS / 铭牌四件套 ----------

def _dk_map(client):
    """DK -> objPath（读 client 工作区 Path_*.asset；图是 LFS，尺寸也只能读工作区）"""
    import glob
    dk = {}
    for f in glob.glob(os.path.join(client, 'client', 'Assets', 'Res', 'Config', 'DisplayKey', 'Path_*.asset')):
        k = None
        for line in io.open(f, encoding='utf-8', errors='ignore'):
            m = re.match(r'\s*- key: (\S+)', line)
            if m:
                k = m.group(1)
                continue
            m = re.match(r'\s*objPath: (.+)', line)
            if m and k:
                dk[k] = m.group(1).strip()
                k = None
    return dk


def _img_size(client, obj):
    try:
        from PIL import Image
        return Image.open(os.path.join(client, 'client', obj.replace('/', os.sep))).size
    except Exception:
        return None


def check_actv_bg_size(rep, repo, ref, client, mine, ao):
    """BG-01：本期活动 ActvImg 与「同 ActvType+UIOverride+FullBg」往期用图的尺寸/比例是否一致。
    黑五 100657 挚礼(540x500 被拉满全屏)、101049/101051 限时抢购 漏网。"""
    chk = u'BG-01 活动背景尺寸同类一致'
    if not client:
        rep.warn(chk, u'未传 --client，跳过（图是 LFS，只能读工作区）')
        return
    dk = _dk_map(client)

    def shape(sz):
        r = sz[1] / float(sz[0])
        return 'tall' if r > 1.5 else ('wide' if r < 0.75 else 'box')

    groups = collections.defaultdict(list)
    for r in ao.rows:
        img = ao.c(r, 'ActvImg').strip()
        if not ao.c(r, 'ID').isdigit() or not img or img not in dk:
            continue
        key = (ao.c(r, 'ActvType'), ao.c(r, 'UIOverride').strip(), ao.c(r, 'FullBg').strip())
        groups[key].append((ao.c(r, 'ID'), img))
    mine_ids = set(ao.c(r, 'ID') for r in mine)
    sz_cache, bad = {}, []
    for key, lst in groups.items():
        sizes = []
        for aid, img in lst:
            if img not in sz_cache:
                sz_cache[img] = _img_size(client, dk[img])
            if sz_cache[img] and aid not in mine_ids:
                sizes.append(sz_cache[img])
        if len(sizes) < 2:
            continue
        cnt = collections.Counter(sizes)
        mode = cnt.most_common(1)[0][0]
        common = [z for z, n in cnt.items() if n >= 2]   # 同类往期至少 2 行在用的尺寸都算正常
        def normal(sz):
            return any(shape(sz) == shape(z) and sz[0] * sz[1] >= z[0] * z[1] * 0.5 for z in common)
        for aid, img in lst:
            sz = sz_cache.get(img)
            if aid in mine_ids and sz and not normal(sz):
                bad.append(u'%s %s %dx%d（同类多数 %dx%d，type%s UI%s）'
                           % (aid, img, sz[0], sz[1], mode[0], mode[1], key[0], key[1] or '-'))
    (rep.block if bad else rep.ok)(
        chk, (u'本期背景与同类界面现役用图尺寸/比例不一致（整屏拉伸会糊/被裁）：\n' + '\n'.join(bad))
        if bad else u'本期背景与同类往期一致')


def check_skin_video(rep, repo, ref, client, mine, ao):
    """SKIN-01：可获得的皮肤 HeroSkin.DK_Video 不能空（预览界面只剩静态立绘=像卡住）。
    黑五 103603 哈妮黑金、104004 秋林宁芙 漏网。"""
    chk = u'SKIN-01 皮肤展示 SBS 非空'
    hs = load(repo, 'tsv/Hero__HeroSkin.tsv', ref)
    rw_txt = _read_tsv_text(repo, 'tsv/Reward__Reward.tsv', ref)
    dk = _dk_map(client) if client else {}
    bad, miss = [], []
    for r in hs.rows:
        sid = hs.c(r, 'ID')
        if not sid.isdigit() or len(sid) < 6:
            continue
        item = hs.c(r, 'ObtainItemID').strip()
        if not item or ('\t' + item + '\t') not in rw_txt:
            continue  # 没有任何奖励发它 = 拿不到，跳过
        v = hs.c(r, 'DK_Video').strip()
        if not v and not hs.c(r, 'DK_Spine').strip():
            bad.append(u'%s %s（道具 %s）' % (sid, hs.c(r, 'Name'), item))
        elif v and dk and (v not in dk or not os.path.exists(
                os.path.join(client, 'client', dk[v].replace('/', os.sep)))):
            miss.append(u'%s %s → %s' % (sid, hs.c(r, 'Name'), v))
    msg = []
    if bad:
        msg.append(u'可获得但 DK_Video 与 DK_Spine 都空（预览只有静态图）：\n' + '\n'.join(bad))
    if miss:
        msg.append(u'DK_Video 未注册或文件缺：\n' + '\n'.join(miss))
    (rep.block if msg else rep.ok)(chk, '\n'.join(msg) if msg else u'可获得皮肤都有展示视频或 Spine')


def check_player_title(rep, repo, ref, client):
    """TITLE-01~04：PlayerTitle 铭牌四件套。Category 只许 1/2（0=临时屏蔽=拿得到用不了）；
    铭牌要 DK_np_<ID> + self/other/map 三图 + NameplateDeco 登记；道具名不许写「头衔」。
    黑五 330 黑金鉴藏家、133~135 深渊冠 漏网（!5131 屏蔽后无人恢复）。"""
    pt = load(repo, 'tsv/PlayerTitle__PlayerTitle.tsv', ref)
    it = load(repo, 'tsv/Item__Item.tsv', ref)
    dk = _dk_map(client) if client else {}
    deco = ''
    if client:
        p = os.path.join(client, 'client', 'Assets', 'Scripts', 'UI', 'Player', 'NameplateDeco.cs')
        if os.path.exists(p):
            deco = io.open(p, encoding='utf-8', errors='ignore').read()
    items = collections.defaultdict(list)
    for r in it.rows:
        if it.c(r, 'UseEffect') == '18':
            items[it.c(r, 'UseParameter').split('|')[0]].append((it.c(r, 'ID'), it.c(r, 'Name'), it.c(r, 'Desc')))
    cat_bad, np_bad, deco_bad, name_bad = [], [], [], []
    for r in pt.rows:
        tid = pt.c(r, 'ID')
        if not tid.isdigit():
            continue
        cat = pt.c(r, 'Category').strip()
        if cat not in ('1', '2'):
            cat_bad.append(u'%s %s Category=%s' % (tid, pt.c(r, 'Name'), cat or u'空'))
        if cat == '1':
            continue
        if dk:
            lack = [s for s in ('', '_other', '_map') if ('DK_np_%s%s' % (tid, s)) not in dk]
            if lack:
                np_bad.append(u'%s %s 缺 %s' % (tid, pt.c(r, 'Name'), ','.join('DK_np_%s%s' % (tid, s) for s in lack)))
        if deco and not re.search(r'\{\s*%s\s*,' % tid, deco):
            deco_bad.append(tid)
        for iid, nm, ds in items.get(tid, []):
            if u'头衔' in nm or u'头衔' in ds:
                name_bad.append(u'%s %s' % (iid, nm))
    (rep.block if cat_bad else rep.ok)(
        u'TITLE-01 Category 只许 1/2',
        (u'填了非法分类（玩家拿到穿不上；若是临时屏蔽，上线前必须恢复）：\n' + '\n'.join(cat_bad))
        if cat_bad else u'全部为 1/2')
    if client:
        (rep.block if np_bad else rep.ok)(u'TITLE-02 铭牌三图 DK_np_*', '\n'.join(np_bad) if np_bad else u'铭牌三图齐')
        (rep.warn if deco_bad else rep.ok)(
            u'TITLE-03 NameplateDeco 登记',
            (u'sMapBorder/sNodeExpand 未登记（走默认外扩，装饰可能被压/裁）：' + ','.join(deco_bad))
            if deco_bad else u'都已登记')
    else:
        rep.warn(u'TITLE-02 铭牌三图 DK_np_*', u'未传 --client，跳过')
    (rep.block if name_bad else rep.ok)(
        u'TITLE-04 铭牌道具文案',
        (u'铭牌道具名/描述写成「头衔」：\n' + '\n'.join(name_bad)) if name_bad else u'无')


def check_atlas_paging(rep, client):
    """ATLAS-01：AtlasPagingConfig 里每个分页族，「源图集+各页 packables 并集」必须等于 scope 文件夹里的全部 Sprite，且不重复。
    新图只加进主图集/漏进分页 ⇒ 出包 AtlasAutoSplit.ValidateOwnership 抛「分页族与原收录范围不一致」。
    黑五 48e5d012359（NP_133~135/330 进主图集未进 P2）、11-10 NP_322 漏网。只读工作区（与 Unity FamilyLayoutError 同判据，scope 只支持文件夹）。"""
    chk = u'ATLAS-01 图集分页族一致'
    if not client:
        rep.warn(chk, u'未传 --client，跳过')
        return
    import glob
    assets = os.path.join(client, 'client', 'Assets')
    cfg_p = os.path.join(assets, 'TFWConfig', 'BuildConfig', 'AtlasPagingConfig.asset')
    if not os.path.exists(cfg_p):
        rep.warn(chk, u'找不到 AtlasPagingConfig.asset')
        return
    guid2path = {}
    for meta in glob.glob(os.path.join(assets, '**', '*.meta'), recursive=True):
        if not (meta.endswith('.spriteatlas.meta') or os.path.isdir(meta[:-5])):
            continue
        try:
            g = re.search(r'^guid: (\w+)', io.open(meta, encoding='utf-8', errors='ignore').read(), re.M)
        except Exception:
            continue
        if g:
            guid2path[g.group(1)] = meta[:-5]

    def packables(path):
        t = io.open(path, encoding='utf-8', errors='ignore').read()
        m = re.search(r'\n    packables:\r?\n((?:    - \{[^\n]*\n)+)', t)
        return re.findall(r'guid: ([0-9a-f]{32})', m.group(1)) if m else []

    cfg = io.open(cfg_p, encoding='utf-8', errors='ignore').read()
    fams = re.split(r'\n  - source: ', cfg.split('\n  families:', 1)[-1])[1:]
    bad = []
    for fam in fams:
        src = re.search(r'guid: (\w+)', fam).group(1)
        scope = re.findall(r'guid: (\w+)', fam.split('scope:', 1)[1].split('scopeExclude:', 1)[0])
        pages = re.findall(r'guid: (\w+)', fam.split('pages:', 1)[1]) if 'pages:' in fam else []
        sp = guid2path.get(src)
        if not sp:
            continue
        folders = [guid2path[g] for g in scope if g in guid2path and os.path.isdir(guid2path[g])]
        if len(folders) != len(scope):
            continue  # scope 含非文件夹项（单图/子 sheet），静态判不了，交 Unity
        exp = set()
        for d in folders:
            for meta in glob.glob(os.path.join(d, '**', '*.png.meta'), recursive=True):
                g = re.search(r'^guid: (\w+)', io.open(meta, encoding='utf-8', errors='ignore').read(), re.M)
                if g:
                    exp.add(g.group(1))
        act, dup = [], set()
        for a in [sp] + [guid2path.get(g, '') for g in pages]:
            if a and os.path.exists(a):
                for g in packables(a):
                    (dup.add(g) if g in act else act.append(g))
        name = os.path.basename(sp)
        miss, extra = exp - set(act), set(act) - exp
        if miss or extra or dup:
            bad.append(u'%s：缺 %d 张、多 %d 张、重复 %d 张（新图要进分页页，不能只加主图集；Unity 跑「检查并修正受管图集」或照 cae27424aa9 手工补进 _P 页）'
                       % (name, len(miss), len(extra), len(dup)))
    (rep.block if bad else rep.ok)(chk, '\n'.join(bad) if bad else u'各分页族收录与文件夹一致')


def check_entry(rep, repo, ref, mine, ao):
    """入口三处的「配置层能判的那半」——从真机走查挪过来的静态项。
    真机只需再验「点了有没有反应」，「配没配」这里就能定死。"""
    no_icon, cal_no_bg, no_entry = [], [], []
    for r in mine:
        aid = ao.c(r, 'ID')
        icon = ao.c(r, 'ActvIcon').strip()
        if ao.c(r, 'MainEntrance').strip() not in ('', '0') and not icon:
            no_icon.append(aid)                       # 配了 HUD 入口却没图标
        if ao.c(r, 'Calendar').strip() == '1' and not ao.c(r, 'CalendarBg').strip():
            cal_no_bg.append(aid)                     # 上日历却没日历背景
        if (ao.c(r, 'MainEntrance').strip() in ('', '0')
                and ao.c(r, 'Calendar').strip() != '1'
                and ao.c(r, 'ActvType') != '63'):     # 63 类入口在商城，另有 PACK-01 管
            no_entry.append(aid)                      # AO 的两个入口字段都没配
    # ⚠️ 别把这条判成缺陷：全表有 120 行是同样形态（周卡走商城 PackType=4、
    # BpFund 挂宿主界面、主活动有自己的面板），周卡/星光集结上期下期都是空 —— 这是惯例不是漏配。
    # 2026-09-22 横比全表后从 BLOCK 降级：新增静态判据前必须先横比惯例。
    (rep.warn if no_entry else rep.ok)(
        u'ENTRY-01 入口链路',
        u'MainEntrance 与 Calendar 都空 ⇒ 入口不走 AO 这两个字段，确认它走哪条链路'
        u'（商城 PackType / 宿主界面 / 自有面板），真机点一次：%s' % ','.join(no_entry)
        if no_entry else u'每个活动都配了 AO 层入口字段')
    (rep.block if no_icon else rep.ok)(
        u'ENTRY-02 HUD 入口有图标',
        u'配了 MainEntrance 却没 ActvIcon ⇒ HUD 上是个空位：%s' % ','.join(no_icon)
        if no_icon else u'有 HUD 入口的都配了图标')
    (rep.warn if cal_no_bg else rep.ok)(
        u'ENTRY-03 日历背景',
        u'Calendar=1 但 CalendarBg 空：%s' % ','.join(cal_no_bg)
        if cal_no_bg else u'上日历的都配了背景')


def check_price(rep, repo, ref, mine, ao):
    """价格层的静态项——真机只验「实扣 = 显示」，「档位指向对不对」这里判死。"""
    pack = load(repo, 'tsv/Pack__Pack.tsv', ref)
    pp = load(repo, 'tsv/Pack__PackPrice.tsv', ref)
    dollar = {}
    for r in pp.rows:
        pid = pp.c(r, 'Id').strip()
        if pid:
            dollar[pid] = pp.c(r, 'Dollar').strip()
    ids = _festival_packs(repo, ref, mine, ao)
    by_id = {pack.c(r, 'ID'): r for r in pack.rows}
    dangling, both_empty = [], []
    tiers = collections.Counter()
    for i in sorted(ids):
        r = by_id.get(i)
        if r is None:
            continue
        price, gem = pack.c(r, 'Price').strip(), pack.c(r, 'GemPrice').strip()
        if price:
            if price not in dollar:
                dangling.append(u'%s→档位%s' % (i, price))
            else:
                # PackPrice.Dollar 存的是**美分**（105→499 即 $4.99），显示时换算回来
                d = dollar[price]
                tiers['$%.2f' % (int(d) / 100.0) if d.isdigit() else '$?'] += 1
        elif not gem:
            both_empty.append(i)
    (rep.block if dangling else rep.ok)(
        u'PRICE-01 价格档位存在',
        u'Pack.Price 指向的 PackPrice 行不存在：%s' % u'；'.join(dangling[:12])
        if dangling else u'%d 个包的价格档位全部有效' % len(ids))
    (rep.warn if both_empty else rep.ok)(
        u'PRICE-02 既不卖钱也不卖钻',
        u'Price 和 GemPrice 都空（确认是免费档）：%s' % ','.join(both_empty[:15])
        if both_empty else u'付费包都有价')
    if tiers:
        rep.warn(u'PRICE-03 档位分布',
                 u'逐档核「显示价 = 真实 IAP 价」（id↔金额非顺序，克隆最容易继承错档）：%s'
                 % u'　'.join(u'%s×%d' % (k, v) for k, v in sorted(tiers.items())))


def check_hardcode(rep, client_root, prev_ids):
    """客户端/服务端按 cfgID 写死的登记名单 / 常量——配置全齐也会漏，只有实机暴露"""
    if not client_root or not prev_ids:
        rep.warn(u'CODE-01 上期活动ID硬编码', u'未提供 --client 或 --prev-id，跳过（换皮必查）')
        return
    hits = []
    for pid in prev_ids:
        try:
            # ☠ 必须加数字边界：裸 grep '100600' 会命中错误码 1006001 这类，全是噪音
            out = subprocess.run(
                ['git', '-C', client_root, 'grep', '-nE', r'(^|[^0-9])%s([^0-9]|$)' % pid, '--',
                 'client/Assets/Scripts', 'server/GameServer.Hotfix'],
                capture_output=True)
            for line in out.stdout.decode('utf-8', 'ignore').splitlines():
                if 'CfgProtos' in line:
                    continue
                hits.append(line[:160])
        except Exception as e:                     # noqa
            rep.warn(u'CODE-01 上期活动ID硬编码', u'grep 失败：%s' % e)
            return
    (rep.block if hits else rep.ok)(u'CODE-01 上期活动ID硬编码',
                                    u'代码里按上期 cfgID 写死，逐个判该不该换成本期：<br>%s'
                                    % u'<br>'.join(hits[:15]) if hits
                                    else u'上期活动 ID 未出现在 .cs 里')



# ---------- 走查清单生成（第 ③ 步的半成品产物） ----------

def _load_playbook():
    """解析 bug_library_by_type.md 的玩法段 → ActvType -> 玩法名 / 玩法名 -> 条目列表。
    ☠ 不用正则：这文件是被 heredoc 生成过的，反斜杠在工具链里会被吃掉，纯字符串操作最稳。"""
    here = os.path.dirname(os.path.abspath(__file__))
    lib = os.path.normpath(os.path.join(here, '..', 'references', 'bug_library_by_type.md'))
    if not os.path.exists(lib):
        return {}, {}
    by_type, by_name = {}, {}
    cur, items = None, []
    with io.open(lib, encoding='utf-8') as f:
        for line in f:
            if line.startswith('## '):
                if cur:
                    by_name[cur] = items
                cur, items = None, []
                if u'（ActvType' in line:                      # 玩法段才收
                    cur = line[3:].split(u'（ActvType')[0].strip()
                    seg = line.split(u'（ActvType')[1].split(u'）')[0]
                    for t in seg.replace(' ', '').split('/'):
                        if t.isdigit():
                            by_type[t] = cur
                continue
            if cur and line.startswith('- '):
                items.append(line.rstrip())
    if cur:
        by_name[cur] = items
    return by_type, by_name


def gen_walkthrough(repo, ref, groups, mine, ao, out_path, new_ids, skip_ids):
    """照 bug-fix skill 阶段 7 的范式出**半成品**走查清单。

    脚本能填的先填好（活动/玩法/该玩法历史坑/数据准备命令）；
    「前置 / 步骤 / 预期」故意留 <待填> —— 那三样必须人写，
    写不出说明这条没想清楚（判据＝拿到的人不读代码、不问人就能做完）。
    """
    by_type, by_name = _load_playbook()
    sched = load(repo, 'tsv/ActvOnline__ActvGroupSchedule.tsv', ref)
    bound = set()
    for r in sched.rows:
        for a in _split_list(sched.c(r, 'ActvID')):
            bound.add(a)

    L = [u'# 节日走查清单（半成品 —— 前置/步骤/预期待人补）', u'']
    L.append(u'> 生成自 `precheck.py --walkthrough`，范式照 `bug-fix` skill 阶段 7。')
    L.append(u'> **判据：拿到的人不读代码、不问人就能做完。** 留着 `<待填>` 的不算完成。')
    L.append(u'> 静态就能判的（入口字段/价格档位/图标注册/文案 key/MailID）**不在这里**，看机检报告。')
    L.append(u'')

    # 同玩法多期合并成一块 —— 周年大富翁四期/集市六期内容完全一样，
    # 各出一块 = 49 块没人看。合并后抽一期实测、其余只验差异。
    buckets = []
    seen = {}
    for r in mine:
        aid = ao.c(r, 'ID')
        if aid in skip_ids:
            continue
        atype = ao.c(r, 'ActvType')
        if atype in seen:
            buckets[seen[atype]][2].append(r)
        else:
            seen[atype] = len(buckets)
            buckets.append((atype, by_type.get(atype, u'（BUG 库暂无此玩法段）'), [r]))

    emitted = 0
    for atype, play, rs in buckets:
        ids = [ao.c(x, 'ID') for x in rs]
        full = any(i in new_ids for i in ids)
        emitted += 1
        L.append(u'---')
        L.append(u'')
        L.append(u'### %s（ActvType %s）%s' % (play, atype,
                 u'　**新玩法 · P0+P1 全量**' if full else u'　换皮 · 只出 P0'))
        L.append(u'')
        if len(rs) == 1:
            L.append(u'活动：`%s` %s' % (ids[0], ao.c(rs[0], 'ActvName') or ao.c(rs[0], u'列1')))
        else:
            L.append(u'**本节日 %d 期共用此块**：%s' % (len(rs), u' · '.join(
                u'`%s`%s' % (ao.c(x, 'ID'), (ao.c(x, u'列1') or '')[:16]) for x in rs)))
            L.append(u'⇒ **抽一期做完整 P0，其余期只验差异**（奖池 / 文案 / 图 / 时间窗），'
                     u'差异项来自机检报告的 AO-04 / PACK-04 / I18N-02。')
        L.append(u'')
        L.append(u'**P0 — 必测**')
        L.append(u'1. 前置：`<待填：服号 / 账号等级 / 活动已开 / 已有多少进度>`')
        L.append(u'2. 步骤：`<待填：点哪里 → 做什么>`')
        L.append(u'3. 预期：`<待填：看到什么 / 到账什么 / 状态变成什么>`')
        L.append(u'- [ ] 买完 / 领完后入口按设计消失或置灰')
        L.append(u'- [ ] 领取链路：点领取 → 到账 → 界面刷新 → 变已领；**中途退出不扣次数**')
        L.append(u'- [ ] 红点三层：HUD → 页签 → 条目，可领时都亮、领完都灭')
        L.append(u'')
        if full:
            L.append(u'**P1 — 建议测**')
            L.append(u'- [ ] 跨天：每日次数 / 限购 / 免费次数重置，且不重复发')
            L.append(u'- [ ] 重复点击 / 重复购买：连点不重复扣不重复发')
            L.append(u'- [ ] 跳转落点：每个「前往」真的跳得过去')
            L.append(u'- [ ] 边界：活动刚开 / 即将结束 / 次数用尽 / 未解锁')
            L.append(u'')
            L.append(u'**P2 — 有时间再测**')
            L.append(u'- [ ] Editor / Android 各一次')
            L.append(u'- [ ] 老包新服：新道具显不显问号 + 误不误报「版本过时」')
            L.append(u'')
        items = by_name.get(play, [])
        if items:
            L.append(u'**该玩法历史坑（BUG 库「%s」段，逐条判要不要进本次走查）**' % play)
            for it in items:
                L.append(u'  ' + it)
            L.append(u'')
        L.append(u'**数据准备**')
        kids = [i for i in ids if i in bound]          # bound = ActvGroupSchedule 的 ActvID 列（＝子活动）
        selfs = [i for i in ids if i not in bound]
        if kids:
            L.append(u'- ⚠️ 这几个是**子活动**，由宿主带开，**别单独提单 / 单独 GM 开**（会双开）：%s'
                     % u','.join(kids))
        if selfs:
            L.append(u'- 开活动（这几个要自己开）：`x3_actv_deploy_plan.py --keyword <节日> '
                     u'--groups %s --server <服> --uid <玩家> --deploy` ⇒ %s'
                     % (u','.join(groups), u','.join(selfs)))
        L.append(u'- 造进度 / 加道具：`KB/方法论/tools/x3_gm.py`，或本地 telnet `!gm <CmdName> <args>`')
        L.append(u'- 跨天 / 改时间：走 `test-env-prepare-x3`；'
                 u'☠ 跨服活动是绝对时间，改单服时间对它无效')
        L.append(u'')
        L.append(u'**验收标准**')
        L.append(u'- [ ] 无报错、无崩溃')
        L.append(u'- [ ] UI 与预期一致')
        L.append(u'- [ ] 日志无 Error（关键字：`<待填：活动英文名 / ErrCode 前缀>`）')
        L.append(u'')

    L.insert(4, u'> 本次出 **%d** 个活动的走查块（跳过 %d 个只调数值的）。' % (emitted, len(skip_ids)))
    with io.open(out_path, 'w', encoding='utf-8') as f:
        f.write(chr(10).join(L))
    return emitted


# ---------- 数值比对：本期 vs 上期同位活动 ----------

def _reward_sig(repo, ref, gid):
    """Reward 组的内容签名：[(ItemID, MinNum, MaxNum), ...]，按表内顺序。
    列位（已核）：col1=RewardID col3=ItemID col5=MinNum col6=MaxNum；col0 只是行号。"""
    rw = load(repo, 'tsv/Reward__Reward.tsv', ref)
    out = []
    for r in rw.rows:
        if rw.c(r, 'RewardID') == str(gid):
            out.append((rw.c(r, 'ItemID'), rw.c(r, 'MinNum'), rw.c(r, 'MaxNum')))
    return out


def _pack_sig(repo, ref, pid):
    pk = load(repo, 'tsv/Pack__Pack.tsv', ref)
    for r in pk.rows:
        if pk.c(r, 'ID') == str(pid):
            return {
                'Price': pk.c(r, 'Price'), 'GemPrice': pk.c(r, 'GemPrice'),
                'BuyCount': pk.c(r, 'BuyCount'), 'Content': pk.c(r, 'Content'),
                'TimeCycleID': pk.c(r, 'TimeCycleID'),
            }
    return None


def _exchange_sig(repo, ref, cid):
    """兑换表三元组 —— 换皮时**数量列最容易漏抄**（周年集市 x1000 抄成 x1，导表全绿）。"""
    ex = load(repo, 'tsv/ActvExchange__ActvExchange.tsv', ref)
    out = []
    for r in ex.rows:
        if ex.c(r, 'ContentID') == str(cid):
            out.append((ex.c(r, 'ChangeItem'), ex.c(r, 'ChangeItemNum'),
                        ex.c(r, 'NeedItem'), ex.c(r, 'NeedItemNum'), ex.c(r, 'Limit')))
    return out


def check_numeric_diff(rep, repo, ref, ao, pairs):
    """逐对比「本期活动 vs 上期同位活动」的数值，把差异列出来让人确认。

    为什么这么做而不是去解析设计文档：节日 99% 是换皮，设计文档的实质内容
    往往就是「跟上期一样，只改这几处」。所以**差异清单本身就是最有效的核对面**——
    全同=换皮没动数值（可能对、也可能该改没改）；有差异=逐条确认是不是设计要改的。
    历史上那几个数值 BUG（兑换数量 x1000->x1、BP 至尊轨整段漏搬）全是这一类。
    """
    by_id = {ao.c(r, 'ID'): r for r in ao.rows}
    ch = load(repo, 'tsv/Pack__ChainPack.tsv', ref)
    chain = {ch.c(r, 'ID'): ch for r in ch.rows}      # 占位，下面用 ch 直接查
    ch_by = {ch.c(r, 'ID'): r for r in ch.rows}

    for new_id, old_id in pairs:
        rn, ro = by_id.get(new_id), by_id.get(old_id)
        if not rn or not ro:
            rep.warn(u'NUM-00 数值比对',
                     u'活动 %s 或 %s 在 ActvOnline 里找不到，跳过' % (new_id, old_id))
            continue
        tag = u'NUM %s↔%s' % (new_id, old_id)
        same, diff = [], []

        # ① 链式礼包：逐档比价格 / 限购 / 奖励内容
        cn, co = ao.c(rn, 'ChainPackID').strip(), ao.c(ro, 'ChainPackID').strip()
        if cn and co and cn in ch_by and co in ch_by:
            pn = _split_list(ch.c(ch_by[cn], 'PackList'))
            po = _split_list(ch.c(ch_by[co], 'PackList'))
            if len(pn) != len(po):
                diff.append(u'**链档位数不同**：本期 %d 档 / 上期 %d 档' % (len(pn), len(po)))
            for i in range(min(len(pn), len(po))):
                a, b = _pack_sig(repo, ref, pn[i]), _pack_sig(repo, ref, po[i])
                if a is None or b is None:
                    diff.append(u'第%d档 Pack 缺失（本期 %s / 上期 %s）' % (i + 1, pn[i], po[i]))
                    continue
                for k in ('Price', 'GemPrice', 'BuyCount'):
                    if a[k].strip() != b[k].strip():
                        diff.append(u'第%d档 `%s`：本期 %s / 上期 %s（包 %s vs %s）'
                                    % (i + 1, k, a[k] or u'空', b[k] or u'空', pn[i], po[i]))
                    else:
                        same.append(u'第%d档 %s' % (i + 1, k))
                sa = _reward_sig(repo, ref, a['Content']) if a['Content'].strip() else []
                sb = _reward_sig(repo, ref, b['Content']) if b['Content'].strip() else []
                if len(sa) != len(sb):
                    diff.append(u'第%d档 **奖励行数不同**：本期 %d 行 / 上期 %d 行（组 %s vs %s）'
                                % (i + 1, len(sa), len(sb), a['Content'], b['Content']))
                else:
                    for j, (x, y) in enumerate(zip(sa, sb)):
                        if x[1] != y[1] or x[2] != y[2]:
                            diff.append(u'第%d档 第%d行**数量**：本期 %s~%s / 上期 %s~%s（道具 %s vs %s）'
                                        % (i + 1, j + 1, x[1], x[2], y[1], y[2], x[0], y[0]))
                        else:
                            same.append(u'第%d档第%d行数量' % (i + 1, j + 1))

        # ② 兑换表三元组
        en, eo = _exchange_sig(repo, ref, ao.c(rn, 'ContentID')), \
                 _exchange_sig(repo, ref, ao.c(ro, 'ContentID'))
        if en or eo:
            # ☠ 按行号对位会整体错位：两期 SKU 数不同（本期少了纪念卡、多了互动信物）时，
            # 第 N 行根本不是同一个商品，比出来的"币价差 66 倍"是假的。
            # ⇒ **按商品 ID(ChangeItem) 对位**，对不上的单列成「本期独有 / 上期独有」让人判。
            mo = {}
            for y in eo:
                mo.setdefault(y[0], []).append(y)
            only_new, matched = [], 0
            for x in en:
                cand = mo.get(x[0])
                if not cand:
                    only_new.append(x[0])
                    continue
                y = cand.pop(0)
                matched += 1
                if x[1] != y[1]:
                    diff.append(u'兑换 道具%s **给的数量**：本期 %s / 上期 %s' % (x[0], x[1], y[1]))
                if x[3] != y[3]:
                    diff.append(u'兑换 道具%s **币价**：本期 %s / 上期 %s' % (x[0], x[3], y[3]))
                if x[4] != y[4]:
                    diff.append(u'兑换 道具%s **限购**：本期 %s / 上期 %s' % (x[0], x[4], y[4]))
                if x[1] == y[1] and x[3] == y[3] and x[4] == y[4]:
                    same.append(u'兑换 道具%s' % x[0])
            only_old = [v[0] for vs in mo.values() for v in vs]
            if only_new or only_old:
                diff.append(u'兑换 SKU 构成变化（**不一定是错，换皮换奖品属正常**）：'
                            u'本期独有 %s / 上期独有 %s'
                            % (','.join(only_new) or u'无', ','.join(only_old) or u'无'))

        if not same and not diff:
            rep.warn(tag, u'两边都没有可比的链式礼包 / 兑换行 —— 这类活动的数值在别的表，本项不适用')
        elif diff:
            rep.warn(tag, u'**%d 处数值与上期不同，逐条确认是不是设计要改的**（相同 %d 处）：<br>%s'
                     % (len(diff), len(same), u'<br>'.join(diff[:25])))
        else:
            rep.ok(tag, u'%d 项数值与上期**完全一致**（换皮未动数值 —— '
                        u'反过来确认一次：设计上本期该不该改？）' % len(same))


# ---------- 范围界定：review 只看「这次任务的内容」 ----------

def derive_scope_from_diff(repo, base_ref, ref):
    """从 git diff 推出本次任务碰过哪些活动 —— review 的范围应该来自「这次改了什么」，
    而不是「这个节日有什么」。后者会把几周前配好、早就上线的东西一起报出来，全是噪音。

    做法：diff 出 tsv 的变更行，取每行 col0（多数表 col0 就是主键 ID），
    再回 ActvOnline 反查这些 ID 直接是活动、还是被某个活动的内容表引用。
    """
    repo_n = os.path.normpath(repo)
    parent, leaf = os.path.split(repo_n)
    if leaf.lower() == 'gdconfig' and os.path.isdir(os.path.join(parent, '.git')):
        cwd, pathspec = parent, 'gdconfig/tsv'
    else:
        cwd, pathspec = repo_n, 'tsv'
    out = subprocess.run(['git', '-C', cwd, 'diff', '--unified=0',
                          '%s...%s' % (base_ref, ref), '--', pathspec], capture_output=True)
    if out.returncode != 0:
        return set(), set(), u'git diff 失败：%s' % out.stderr.decode('utf-8', 'ignore')[:160]
    ids, files = set(), set()
    cur = ''
    for line in out.stdout.decode('utf-8', 'ignore').split(chr(10)):
        if line.startswith('+++ b/'):
            cur = line[6:].split('/')[-1]
            continue
        if line.startswith('+') and not line.startswith('+++'):
            files.add(cur)
            first = line[1:].split(chr(9))[0].strip()
            if first.isdigit() and len(first) >= 4:
                ids.add(first)
    return ids, files, ''


def apply_scope(rep, ao, mine, scope_ids, changed_files, base_ref):
    """把 scope 标进报告：范围内的活动逐个列，范围外的只给计数。
    ⚠️ 跨活动冲突类检查（c33 一致性 / RuleTips 共用 / ItemRecycle 撞车 / Priority 重复）
    仍必须在**全组**上算 —— 冲突的另一半可能在范围外。所以这里只改「报什么」，不改「算什么」。"""
    in_scope = [r for r in mine if ao.c(r, 'ID') in scope_ids]
    rep.notes.append(u'')
    if base_ref:
        rep.notes.append(u'### 本次任务范围（diff `%s...` 推出）' % base_ref)
        rep.notes.append(u'')
        rep.notes.append(u'改动落在 **%d 张表**：%s' % (len(changed_files),
                         u' · '.join(sorted(changed_files)[:12]) or u'（无）'))
    else:
        rep.notes.append(u'### 本次任务范围（手工指定）')
    rep.notes.append(u'')
    if in_scope:
        rep.notes.append(u'| ID | 备注 | 活动名 | Type |')
        rep.notes.append(u'|---|---|---|---|')
        for r in in_scope:
            rep.notes.append(u'| %s | %s | %s | %s |' % (
                ao.c(r, 'ID'), ao.c(r, u'列1')[:26], ao.c(r, 'ActvName')[:16], ao.c(r, 'ActvType')))
    rep.notes.append(u'')
    rep.notes.append(u'**范围内 %d 个活动；同组另有 %d 个不在本次范围**（几周前配好的，'
                     u'它们身上的历史问题不是本次任务的责任，但**跨活动冲突仍会算上它们**）。'
                     % (len(in_scope), len(mine) - len(in_scope)))
    return set(ao.c(r, 'ID') for r in in_scope)


def mark_out_of_scope(rep, scope_ids):
    """给每条结论标「是否命中本次范围」—— 命中的排前面，没命中的折叠成一句。
    判据＝结论正文里出现的活动 ID 与 scope 有没有交集。"""
    if not scope_ids:
        return
    hit, miss = [], []
    for lvl, chk, msg in rep.items:
        ids = set(re.findall(r'(?<![0-9])([0-9]{5,8})(?![0-9])', msg))
        (hit if (ids & scope_ids) or not ids else miss).append((lvl, chk, msg))
    for i, (lvl, chk, msg) in enumerate(miss):
        miss[i] = (lvl, chk, u'〔本次范围外〕' + msg)
    rep.items = hit + miss
    rep.notes.append(u'')
    rep.notes.append(u'> 结论里标〔本次范围外〕的 %d 条＝只命中了非本次改动的活动，'
                     u'**是既有状态不是本次引入**，优先看没标的那些。' % len(miss))


# ---------- 绑定意图 vs 实际绑定表 ----------

def check_binding_intent(rep, repo, ref, mine, ao):
    """备注里写了「绑定<活动ID>」，但 ActvGroupSchedule 的 ActvID 列里没有它的行。

    备注是配的人写的**设计意图**，绑定表是**实际生效的** —— 两者不一致就是漏配。
    后果：该活动既不随宿主开、又容易被当成"已绑定"而漏提 iGame 单 ⇒ 彻底开不出来。
    ☠ 尤其当活动的 TimeController 也是 0 时（节日活动几乎全是），它就只剩单独提单一条路。

    2026-09-22 挖孔线实证：`101040` 海底探秘累充 / `102270` 通行证 备注都写着「(绑定108501)」，
    绑定表里却没有行；而同构的周年罗盘累充 `100604/100621/100622/100623` 四条**全都有绑定行**。
    ⇒ 横比坐实是漏配，不是"设计上就该单独提"。
    """
    sched = load(repo, 'tsv/ActvOnline__ActvGroupSchedule.tsv', ref)
    children = set()
    for r in sched.rows:
        for a in _split_list(sched.c(r, 'ActvID')):
            children.add(a)
    bad = []
    for r in mine:
        note = ao.c(r, u'列1') or ''
        m = re.search(u'绑定\\s*([0-9]{5,8})', note)     # 「绑定12345」
        if not m:
            continue
        aid = ao.c(r, 'ID')
        if aid in children:
            continue
        tc = ao.c(r, 'TimeController').strip()
        bad.append(u'%s %s 备注称绑定 %s，但 ActvGroupSchedule 无此子活动行%s'
                   % (aid, ao.c(r, 'ActvName')[:12], m.group(1),
                      u'（且 TC=0 ⇒ **只剩单独提单一条路，漏提就彻底开不出来**）'
                      if tc in ('', '0') else u''))
    (rep.block if bad else rep.ok)(
        u'BIND-01 绑定意图 vs 实际',
        u'备注声明了绑定但绑定表里没有 ⇒ **漏配绑定行**（不是"设计上该单独提"）：<br>%s'
        % u'<br>'.join(bad) if bad
        else u'无「备注称绑定但实际没绑」的活动')


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description='X3 节日封包前机检（只读）')
    ap.add_argument('--repo', required=True, help='gdconfig 根目录，如 C:\\x3-project\\gdconfig')
    scope = ap.add_mutually_exclusive_group(required=True)
    scope.add_argument('--group', default='', help='ActvGroup 号，逗号分隔，如 168,178')
    scope.add_argument('--ao', default='', help='明确要求存在/检查的AO号，逗号分隔；缺tip行仍会BLOCK')
    ap.add_argument('--ref', required=True, help='必须显式传入的git ref，推荐 origin/dev_festival；固定解析为tip SHA')
    ap.add_argument('--prev-group', default='', help='上个节日GroupId，做同玩法累充/每日/BP配套差异')
    ap.add_argument('--payment-links-only', action='store_true', help='仅跑新增A--F，不跑旧语义/美术/全局检查；仍含E/F')
    ap.add_argument('--exemptions', default='', help='A/B显式豁免JSON：精确AO/kind（A还须Pack）+ reason/evidence，禁止通配')
    ap.add_argument('--schedule-json', default='', help='本期绝对排期及目标服JSON，供售卖窗/提单时间逐项核对')
    ap.add_argument('--igame-snapshot', default='', help='只读iGame完整分页快照；不传则GET全部分页（默认prod）')
    ap.add_argument('--igame-env', choices=['prod', 'dev'], default='prod')
    ap.add_argument('--as-of', default='', help='历史回归截止时刻，ISO8601带时区；只接受当时已创建的单')
    ap.add_argument('--balances-json', default='', help='可选回收道具余额：as_of/source/balances，缺省总敞口标未核')
    ap.add_argument('--json-out', default='', help='结构化结果/真实引用链/全部iGame分页证据输出路径')
    ap.add_argument('--prev-kw', default='', help='上期节日关键词，逗号分隔，如 马戏,深海')
    ap.add_argument('--prev-id', default='', help='上期同位活动 cfgID，逗号分隔（查代码硬编码）')
    ap.add_argument('--client', default='', help='x3-project 根目录（查 .cs 硬编码）')
    ap.add_argument('--out', default='', help='报告写到哪，留空=打到 stdout')
    ap.add_argument('--scope', default='',
                    help='本次任务范围：活动ID列表，逗号分隔。只报命中这些活动的结论')
    ap.add_argument('--scope-from-diff', default='',
                    help='从 git diff 自动推范围：传 base ref（如 origin/dev），与 --ref 做 A...B diff')
    ap.add_argument('--numeric-diff', default='',
                    help='数值比对：本期:上期 活动ID对，逗号分隔，如 103103:103101,101031:101026')
    ap.add_argument('--walkthrough', default='',
                    help='额外生成第3步的走查清单（半成品，前置/步骤/预期留空待人补）')
    ap.add_argument('--tier-new', default='',
                    help='这些活动算「新玩法」⇒ 走查出 P0+P1 全量，逗号分隔')
    ap.add_argument('--tier-skip', default='',
                    help='这些活动只调了数值 ⇒ 不出走查块，逗号分隔')
    a = ap.parse_args()
    if not a.ref.strip():
        ap.error('--ref 不允许空值；推荐 --ref origin/dev_festival')
    if not re.fullmatch(r'\d+(?:,\d+)*', a.group or a.ao):
        ap.error('--group/--ao 必须是逗号分隔的数字清单')
    try:
        source = GitSource(a.repo, a.ref)
        requested_ref = a.ref
        a.ref = source.commit
    except (ValueError, OSError) as e:
        ap.error(str(e))

    groups = [g.strip() for g in a.group.split(',') if g.strip()]
    prev_kw = [k.strip() for k in a.prev_kw.split(',') if k.strip()]
    prev_ids = [i.strip() for i in a.prev_id.split(',') if i.strip()]

    rep = Report()
    rep.notes.append('读取基准：%s -> %s；配置及Server代码均来自该tip，iGame仅GET。' % (requested_ref, a.ref))
    details = {}
    try:
        audit = Audit(source, a, rep)
        details = audit.run()
    except (ValueError, OSError, KeyError, TypeError) as e:
        rep.block('PAY-000 数据未核', str(e))
    if a.payment_links_only:
        mine, ao = [], None
    else:
        mine, ao = check_ao(rep, a.repo, a.ref, groups, prev_kw, set(a.ao.split(',')))
    scope_ids = set()
    if mine and (a.scope or a.scope_from_diff):
        raw, files, err = set(), set(), ''
        if a.scope_from_diff:
            raw, files, err = derive_scope_from_diff(a.repo, a.scope_from_diff, a.ref or 'HEAD')
            if err:
                rep.warn(u'SCOPE-00 范围推导', err)
        raw |= set(x.strip() for x in a.scope.split(',') if x.strip())
        scope_ids = apply_scope(rep, ao, mine, raw, files, a.scope_from_diff)
    if mine:
        check_i18n(rep, a.repo, a.ref, mine, ao)
        check_chain63(rep, a.repo, a.ref, mine, ao)
        check_packs(rep, a.repo, a.ref, mine, ao, prev_kw)
        # RC-01/02's union-only scan is superseded by ref-pinned PAY-A.
        check_exchange_sort(rep, a.repo, a.ref, mine, ao)
        check_entry(rep, a.repo, a.ref, mine, ao)
        check_binding_intent(rep, a.repo, a.ref, mine, ao)
        check_price(rep, a.repo, a.ref, mine, ao)
        check_actv_bg_size(rep, a.repo, a.ref, a.client, mine, ao)
        check_skin_video(rep, a.repo, a.ref, a.client, mine, ao)
        check_player_title(rep, a.repo, a.ref, a.client)
        check_atlas_paging(rep, a.client)
        if a.numeric_diff:
            pairs = []
            for seg in a.numeric_diff.split(','):
                if ':' in seg:
                    n, o = seg.split(':', 1)
                    pairs.append((n.strip(), o.strip()))
            check_numeric_diff(rep, a.repo, a.ref, ao, pairs)
    if mine:
        check_bug_coverage(rep, mine, ao)
    if not a.payment_links_only:
        check_bp_rowid(rep, a.repo, a.ref)
        check_hardcode(rep, a.client, prev_ids)

    if a.walkthrough and mine:
        n = gen_walkthrough(a.repo, a.ref, groups, mine, ao, a.walkthrough,
                            set(x.strip() for x in a.tier_new.split(',') if x.strip()),
                            set(x.strip() for x in a.tier_skip.split(',') if x.strip()))
        sys.stderr.write('walkthrough -> %s (%d activity blocks)' % (a.walkthrough, n) + chr(10))

    mark_out_of_scope(rep, scope_ids)

    title = u'X3 节日封包前机检 — %s %s @ %s' % ('Group' if a.group else 'AO', a.group or a.ao, a.ref)
    text = rep.render(title)
    if a.out:
        with io.open(a.out, 'w', encoding='utf-8') as f:
            f.write(text)
        sys.stderr.write('report -> %s\n' % a.out)
    else:
        sys.stdout.buffer.write(text.encode('utf-8'))
    n = collections.Counter(l for l, _, _ in rep.items)
    if a.json_out:
        payload = {'requested_ref': requested_ref, 'commit': a.ref, 'counts': dict(n),
                   'checks': [{'level': l, 'check': c, 'message': m} for l, c, m in rep.items], 'details': details}
        with io.open(a.json_out, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    return 1 if n['BLOCK'] else 0


if __name__ == '__main__':
    sys.exit(main())
