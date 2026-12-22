# -*- coding: utf-8 -*-
"""X3 gdconfig 活动/礼包配置审查 —— 横切与预检工具（可复用，勿写成一次性脚本）

设计动机：兄弟行纵向对照法（见 memory x3-config-sibling-row-review）在两种情况下失效：
  A. 新 ActvType 全表只有 1-2 个实例 → 没有兄弟行可比；
  B. 改动改的是"活动怎么被开启"（挂 hub 调度 / 改 TimeCycle）而不是内容。
这时要换成【横切统计】：把同一角色位（如"所有被 ActvGroupSchedule 调度的子活动"）拉齐，
看自己是不是那唯一的异类；异类 = 高概率漏配或需要客户端确认渲染路径。
外加一个【跨分支同格双改预检】，在合并前就把 tsv3way 会判真冲突的格子列出来。

用法（在 gdconfig 仓库根执行）：
  python x3_actv_crosscut.py transpose ActvOnline__ActvOnline 106106,106107,101349
  python x3_actv_crosscut.py sched-crosscut                  # 调度子活动 GroupId/ActvIcon 等空值横切
  python x3_actv_crosscut.py type-census 87                  # 某 ActvType 普查 + 关联 Pack.TimeCycleID
  python x3_actv_crosscut.py cellconflict tsv/ConstConfig__ConstCfg.tsv MainPackSpecial origin/qa origin/dev_festival <base-sha>
  python x3_actv_crosscut.py embedded-audit                  # ActvEmbeddedTask 旁挂/宿主四查（见下）
  python x3_actv_crosscut.py revert-audit <revert-sha> origin/master,origin/qa,origin/dev,origin/dev_festival
  python x3_actv_crosscut.py tier-insert-audit tsv/ActvMarble__ActvMarble.tsv 8501 TaskTargets origin/dev_festival HEAD \
                             tsv/ActvMarble__ActvMarbleReward.tsv 85014      # 档位阈值表改动 = 追加还是中插？下标漂移表
  python x3_actv_crosscut.py export-fresh temp_review_gate HEAD              # 导表产物是不是在这个 commit 之后跑的
  python x3_actv_crosscut.py mirror-audit tsv/Reward__Reward.tsv rid:1028045-1028062 qa_x,origin/qa_x,feature/x,origin/feature/x,origin/dev_festival
                             # 双镜像分支改动：各本地分支未推 commit 数 + 这批行在各 ref 的行数/md5 + 两两逐格差异
                             # pk_spec: '41001500-41001544'(ID 区间) / 'rid:lo-hi'(按 RewardID 列) / 'a,b,c'(逐个 ID)

【档位阈值列表（int[]）改动的下标漂移审查】—— tier-insert-audit（2026-09-07 立，审弹弹乐 TaskTargets 插 80000）
  这类改动看着是"加一档数值"，实际改的是**下标语义**：服务端多半用下标指针存进度
  （如 ActivityMeta.Marble.cs SettleMarbleTask 的 `taskRewardIdx++`），已开活动实例上中插一档 →
  已越过插入位的玩家**永远拿不到新档奖励**，且**按新表重领旧档**。本命令把 base/head 两版列表对齐，
  判"末尾追加(安全) / 中插 / 删档 / 换值"，打印 旧idx→新idx 漂移表；给了奖励表+组号还会把每档奖励
  两版并排，直接看出谁被重领、谁被跳过。判级口诀：活动未部署=无风险；已开=不能热更，改成末尾追加或换奖不动阈值。

【导表证据新鲜度】—— export-fresh
  temp_review_gate/ temp_dev/ 里现成的 Data.py 可能跑在 commit 之前（本次导表 14:31、commit 14:56，产物仍是旧 11 档）。
  本命令比较 产物 mtime vs commit 时间，并把该 commit 改过的每张表对应 Data.py 的 mtime 单列出来；STALE 就重跑
  `cd Tools/table_exporter && python ExportTable.py`。

【旁挂/宿主类改动（ActvEmbeddedTask）的四查】—— embedded-audit 一条命令跑完
  这类改动动的是"子活动挂进谁的页签"，纵向兄弟行对照看不出问题，要查的是四件事：
  ①配对存在性：HostActvID / ChildActvID 都在 ActvOnline，宿主是累充型(ActvType=5)、旁挂是任务型(=39)；
  ②同 hub：宿主与旁挂的 GroupId 必须一致，否则旁挂进不去那个 hub；
  ③窗口对齐：两侧都有 ActvGroupSchedule 行才**可证**（比 MainActvID/StartTime/DurationType/DurationTime 四元组）；
    两侧都没有 = 窗口挂在 iGame 提单上，配置层查不到 → 必须回头核对提单。
    ⚠️ HideChildEntry=1 会把旁挂的独立入口隐藏掉，此后**宿主页签是旁挂的唯一入口**：
    旁挂窗口比宿主长 = 宿主关了任务再也领不到；比宿主短 = 宿主开着却看不到任务。
  ④批次完整性（最容易漏的一条）：同名/同类型的兄弟旁挂只挂了 N-1 条时，缺的那条通常**不是忘了写**，
    而是**它的宿主还只存在于节日分支**（dev_festival），master 上根本没有可挂的对象。
    判据：拿缺失旁挂的 ActvGroupSchedule.MainActvID 去各分支找"本分支没有、同 MainActvID"的活动，
    找到 = 宿主待同步，本次只能挂 N-1 条，且必须留下"宿主同步时同步补第 N 行"的交接项。
    2026-09-04 实测（周年庆 4 条「每日豪礼」只挂 3 条）：缺的 103905 的宿主 101039 弹弹乐累充只在 dev_festival。

【撤配/revert 类改动的五步审查法】（补 sibling-row-review 的空白：它覆盖"补配/换皮"，不覆盖"撤配"）
  revert-audit 一条命令跑完，且**全程只读 git 对象库**（`X3_GITDIR` 环境变量或自动探测主库），
  因此 worktree 被清空 / detached / 目录不在也照样能审 —— 见 memory x3-config-static-check-gotchas。
  ①残留：被撤的 ActvType / 机制在目标分支还有没有活行；
  ②悬空：被删 ID 的外部引用。**必须按列语义判真假命中**：命中列 idx==0 = 那张表自己的主键（假命中，
    如 Reward 主键 19242 撞 Pack 主键 19242）；命中列的表头第 3 行（跨表引用）为空 = 无跨表声明（多半假命中）；
    row3 写着来源表名才是真引用（本次实例：Hero__Hero col9 的 101703 声明是 HeroTalent 不是 HeroSkin → 不悬空）。
  ③i18n：被删行 col3（中文修改备份）里列出的**存量** key 是否另有归属行，防连坐删掉存量文案；
  ④吞改：被删行在"被撤 commit 版"与"目标分支版"是否逐字节一致，不一致 = revert 顺手吞了后续修改；
  ⑤分支矩阵：谁还带着被撤 feature、谁在 feature 之后改过被删行 → 那就是**必出 modify/delete 真冲突**的分支
    （tsv3way 是 cell 级 driver，解不了行级"一边删一边改"）。

⚠️ 写本文件时勿用 bash heredoc 打补丁：反斜杠转义会被提前解义，\\n / \\t 变成真换行/真制表符，
   直接把源码写坏（2026-09-03 踩过）。改这个文件请用编辑器/Write 落整文件。
"""
import csv, hashlib, io, os, re, subprocess, sys
import sys as _sys
try: _sys.stdout.reconfigure(encoding='utf-8'); _sys.stderr.reconfigure(encoding='utf-8')
except Exception: pass


TAB = chr(9)
NL = chr(10)


def load(path, key_hint=None):
    rows = list(csv.reader(io.open(path, encoding='utf-8'), delimiter=TAB))
    hdr = rows[5]
    if key_hint and key_hint not in hdr:          # Pack/Item 等表字段名行不在第 6 行（中文描述含换行引号）
        for r in rows[:200]:
            if r and r[0] == 'ID' and key_hint in r:
                hdr = r; break
    return rows, hdr


def transpose(table, ids):
    rows, hdr = load('tsv/%s.tsv' % table, 'GemPrice')
    d = {r[0]: r for r in rows if r and r[0] in ids}
    miss = [i for i in ids if i not in d]
    if miss: print('!! 未找到:', miss)
    for j, n in enumerate(hdr):
        v = [(d[k][j] if k in d and j < len(d[k]) else '') for k in ids]
        if any(v): print('%-24s' % n, v)          # 只打印非全空列；再手动扫不一致处


def sched_crosscut(fields=('GroupId', 'ActvIcon', 'ActvImg', 'Calendar')):
    """把 ActvGroupSchedule 的所有子活动拉齐，按字段列出"值为空"的少数派。
    判据：某字段只有 1 条为空 = 那条是异类，要么漏配，要么该 ActvType 走不同渲染路径（须问客户端）。"""
    ao, h = load('tsv/ActvOnline__ActvOnline.tsv')
    d = {r[0]: r for r in ao[6:] if r}
    sc, _ = load('tsv/ActvOnline__ActvGroupSchedule.tsv')
    kids = [(r[0], r[4]) for r in sc[6:] if len(r) > 4 and r[4] in d]
    print('调度子活动总数', len(kids))
    for f in fields:
        if f not in h: continue
        j = h.index(f)
        empty = [(s, a, d[a][h.index('ActvType')]) for s, a in kids
                 if not (d[a][j] if len(d[a]) > j else '')]
        flag = '  <<< 唯一异类，重点查' if len(empty) == 1 else ''
        print('%-12s 空值 %2d 条 %s%s' % (f, len(empty), empty, flag))


def type_census(actv_type):
    """某 ActvType 全表普查 + 拉出绑定礼包的 TimeCycleID。
    改动把活动从"独立 iGame 提单"改成"挂 hub 调度"时必查：
    Pack.TimeCycleID 的相对时长（TriggerType=5 触发后计时）要和 hub 窗口对齐，
    hub 窗口 > 礼包周期 → 礼包先过期而活动位还在。"""
    ao, h = load('tsv/ActvOnline__ActvOnline.tsv')
    ti, bp, gi, tc = h.index('ActvType'), h.index('ActivityBoundPacks'), h.index('GroupId'), h.index('TimeController')
    sc, _ = load('tsv/ActvOnline__ActvGroupSchedule.tsv')
    sched = {r[4]: (r[2], r[6], r[7]) for r in sc[6:] if len(r) > 7}
    pk, ph = load('tsv/Pack__Pack.tsv', 'GemPrice')
    pcy = ph.index('TimeCycleID')
    pmap = {r[0]: (r[pcy] if len(r) > pcy else '') for r in pk if r and r[0].isdigit()}
    cy, ch = load('tsv/TimeCycle__TimeCycle.tsv')
    cmap = {r[0]: (r[ch.index('TriggerType')], r[ch.index('Duration')]) for r in cy[6:] if r}
    print('%-8s%-6s%-4s%-12s%-10s%-22s %s' % ('AO', 'Group', 'TC', 'Packs', 'PackCycle', 'Cycle(trig,dur)',
                                              'sched(main,start,durType)'))
    for r in ao[6:]:
        if len(r) > ti and r[ti] == str(actv_type):
            packs = r[bp] if len(r) > bp else ''
            cyc = '|'.join(pmap.get(p, '?') for p in packs.split('|') if p)
            info = str([cmap.get(c, '?') for c in cyc.split('|') if c])
            print('%-8s%-6s%-4s%-12s%-10s%-22s' % (r[0], (r[gi] if len(r) > gi else ''), r[tc], packs, cyc, info),
                  sched.get(r[0], '-'))


def cellconflict(path, field, br_a, br_b, base):
    """跨分支同格双改预检：base 与两侧都不同 = tsv3way 会判真冲突，合并前就能列出来。
    典型命中：ConstCfg 的 int[] 管道分隔列表（各分支各追加一个 ID）、
    Text__Text.tsv 的合并键列（键集合相同但顺序不同，功能等价却仍算冲突）。"""
    def cell(ref):
        out = subprocess.run(['git', 'show', '%s:%s' % (ref, path)], capture_output=True).stdout.decode('utf-8', 'replace')
        rows = list(csv.reader(io.StringIO(out), delimiter=TAB))
        hdr = rows[5]
        j = hdr.index(field) if field in hdr else 0
        return {r[0]: (r[j] if len(r) > j else '') for r in rows[6:] if r}
    A, B, O = cell(br_a), cell(br_b), cell(base)
    for k in sorted(set(A) & set(B) & set(O)):
        if A[k] != O[k] and B[k] != O[k] and A[k] != B[k]:
            print('!! 真冲突 key=%s%s   base=%s%s   %s=%s%s   %s=%s' % (k, NL, O[k], NL, br_a, A[k], NL, br_b, B[k]))


# ---------------- revert 类改动审查（五步法，见模块文档串） ----------------
def _gitdir():
    """只读定位对象库：优先 X3_GITDIR；否则问 git 自己要 --git-common-dir（worktree 会指回主库）。
    动机：worktree 被外部清空后，worktree 内所有 git 命令 exit 128，但对象库和 ref 都在主库完好，
    用 --git-dir=<主库>/.git + `git show <rev>:<path>` 就能把整套审查跑完，不用重建 worktree。"""
    d = os.environ.get('X3_GITDIR')
    if d:
        return ['--git-dir=' + d]
    # 先要 worktree 自己的 --git-dir：refs/对象库共享，但 HEAD 是本 worktree 的。
    # 2026-09-07 踩坑：直接用 --git-common-dir 时 `HEAD` 解析成主 worktree 的 HEAD（差了 4 天、不同分支），
    # tier-insert-audit 把 base/head 显示反了。只有 worktree 已坏（rev-parse 失败）才退回主库。
    for flag in ('--git-dir', '--git-common-dir'):
        r = subprocess.run(['git', 'rev-parse', flag], capture_output=True)
        if r.returncode == 0 and r.stdout.strip():
            return ['--git-dir=' + r.stdout.decode().strip()]
    return []


def _git(*a):
    return subprocess.run(['git'] + _gitdir() + list(a), capture_output=True).stdout.decode('utf-8', 'replace')


def _tsv(ref, path):
    return list(csv.reader(io.StringIO(_git('show', '%s:%s' % (ref, path))), delimiter=TAB))


def _deleted_rows(rev):
    """从 revert commit 的 diff 里收集被删的 tsv 行：{file: {pk: 整行文本}}"""
    cur, dele = None, {}
    for ln in _git('show', '--unified=0', '--format=', rev).splitlines():
        if ln.startswith('--- a/'):
            cur = ln[6:]
        elif ln.startswith('-') and not ln.startswith('---') and cur and cur.endswith('.tsv'):
            row = ln[1:].split(TAB)
            if row and row[0]:
                dele.setdefault(cur, {})[row[0]] = ln[1:]
    return dele


def _row_md5(ref, path, pk):
    for r in _tsv(ref, path):
        if r and r[0] == pk:
            return hashlib.md5(TAB.join(r).encode('utf-8')).hexdigest()[:8]
    return None


def revert_audit(rev, branches):
    m = re.search(r'This reverts commit ([0-9a-f]{7,40})', _git('log', '--format=%B', '-1', rev))
    feat = m.group(1) if m else None
    print('== revert %s  撤销的是 %s ==' % (rev[:8], (feat or '?')[:8]))
    dele = _deleted_rows(rev)
    for f, d in sorted(dele.items()):
        print('  被删行 %s: %s' % (f, sorted(d)))

    print(NL + '-- ② 被删 ID 的外部引用（真/假命中按列语义判） --')
    files = [x for x in _git('ls-tree', '-r', '--name-only', rev, 'tsv/').splitlines() if x.endswith('.tsv')]
    ids = set(i for d in dele.values() for i in d)
    hits = 0
    for f in files:
        blob = _git('show', '%s:%s' % (rev, f))
        if not any(i in blob for i in ids):               # 一级预筛：整文件无该数字串直接跳过
            continue
        rows = list(csv.reader(io.StringIO(blob), delimiter=TAB))
        if len(rows) < 7:
            continue
        ref3 = rows[2]                                     # 表头第 3 行 = 跨表引用
        for r in rows[6:]:
            if not any(i in c for c in r for i in ids):     # 二级预筛：整行无命中直接跳过
                continue
            for j, c in enumerate(r):
                if not c:
                    continue
                for i in ids & set(re.split(r'[^0-9]+', c)):
                    tag = ref3[j] if j < len(ref3) else ''
                    why = ('自身主键→假命中' if j == 0 else
                           ('无跨表声明→多半假命中' if not tag else '真引用[%s]→必查' % tag))
                    print('  %s pk=%s col%d val=%s :: %s (id=%s)' % (f, r[0], j + 1, c[:40], why, i))
                    hits += 1
    if not hits:
        print('  无命中（引用完整性全绿）')

    tp = next((f for f in dele if 'Text__Text' in f), None)
    if tp:
        print(NL + '-- ③ i18n 连坐检查（被删行备份列里的存量 key 是否另有归属行） --')
        live = set()
        for r in _tsv(rev, tp)[6:]:
            if r:
                live |= set(r[0].split('|'))
        for pk, line in sorted(dele[tp].items()):
            col = line.split(TAB)
            own = set(col[0].split('|'))
            for k in (col[2].split('|') if len(col) > 2 and col[2] else []):
                if k and k not in own:
                    print('  %s: %s' % (k, 'OK 另有归属行' if k in live else '!! 缺失，存量文案被连坐删除'))

    print(NL + '-- ④吞改 / ⑤分支矩阵（★ = 该分支在 feature 之后改过被删行 → 必出 modify/delete 真冲突） --')
    contains = set(x.strip() for x in _git('branch', '-r', '--contains', feat or rev).splitlines()) if feat else set()
    for b in branches:
        if not _git('rev-parse', '-q', '--verify', b).strip():
            print('  %s: ref 缺失' % b)
            continue
        bad = []
        if feat:
            for f, d in dele.items():
                for pk in d:
                    a, c = _row_md5(feat, f, pk), _row_md5(b, f, pk)
                    if a and c and a != c:
                        bad.append('%s#%s' % (f.split('__')[-1][:-4], pk))
        print('  %s %-46s %-12s 与feature原版不一致的行: %s'
              % ('★' if bad else ' ', b, 'feature在' if b in contains else 'feature不在', bad or '无'))


def embedded_audit(branches):
    """ActvEmbeddedTask（旁挂/宿主）四查：配对存在性 / 同 hub / 窗口对齐 / 批次完整性。

    见模块 docstring「旁挂类改动」一节。只读当前 worktree 的 tsv + git 对象库。
    """
    ao_rows, ao_h = load('tsv/ActvOnline__ActvOnline.tsv')
    ao = {r[0]: r for r in ao_rows[6:] if r and r[0].isdigit()}
    col = {n: i for i, n in enumerate(ao_h)}

    def f(aid, name):
        r = ao.get(aid)
        return (r[col[name]] if r and col[name] < len(r) else '')

    def remark(aid):
        r = ao.get(aid)
        return (r[1] if r and len(r) > 1 else '')

    sc_rows, _ = load('tsv/ActvOnline__ActvGroupSchedule.tsv')
    sched = {}
    for r in sc_rows[6:]:
        if r and r[0].isdigit() and len(r) > 8 and r[4]:
            sched[r[4]] = (r[2], r[6], r[7], r[8])   # MainActvID, StartTime, DurationType, DurationTime

    em_rows, em_h = load('tsv/ActvOnline__ActvEmbeddedTask.tsv')
    pairs = [r for r in em_rows[6:] if r and r[0].isdigit()]
    children = set()

    print('== ① 配对存在性 / ② 同 hub / ③ 窗口对齐 ==')
    for r in pairs:
        rid, on, host, child = r[0], r[1], r[2], r[3]
        children.add(child)
        tag = []
        for aid, role in ((host, '宿主'), (child, '旁挂')):
            if aid not in ao:
                tag.append('!!%s %s 不在 ActvOnline' % (role, aid))
        if host in ao and child in ao:
            gh, gc = f(host, 'GroupId'), f(child, 'GroupId')
            if gh != gc:
                tag.append('!!GroupId 不同 host=%s child=%s' % (gh or '空', gc or '空'))
            sh, sc = sched.get(host), sched.get(child)
            if sh and sc:
                tag.append('窗口同源 OK' if sh == sc else '!!调度不一致 host=%s child=%s' % (sh, sc))
            elif sh or sc:
                tag.append('!!只有一侧有 ActvGroupSchedule（host=%s child=%s）' % (bool(sh), bool(sc)))
            else:
                tag.append('两侧均无调度行 → 窗口靠 iGame 提单，配置层查不到，必须回头核对提单')
        print('  #%s IsOn=%s %s(%s) <- %s(%s) | %s'
              % (rid, on, host, f(host, 'ActvName'), child, f(child, 'ActvName'), '; '.join(tag) or 'OK'))

    print(NL + '== ④ 批次完整性：同名（★强信号）/ 同 ActvType（·弱信号）的兄弟旁挂有没有漏挂 ==')
    types = {f(c, 'ActvType') for c in children if c in ao}
    names = {f(c, 'ActvName') for c in children if c in ao}
    live = [b for b in branches if _git('rev-parse', '-q', '--verify', b).strip()]
    for aid in sorted(ao):
        if aid in children:
            continue
        strong = f(aid, 'ActvName') in names
        if not strong and f(aid, 'ActvType') not in types:
            continue
        print('  %s %s %s group=%s | %s'
              % ('★' if strong else '·', aid, f(aid, 'ActvName'), f(aid, 'GroupId') or '空', remark(aid)))
        s = sched.get(aid)
        print('     调度: %s' % (('main=%s start=%s durType=%s dur=%s' % s) if s else '无（iGame 提单）'))
        if not strong:
            continue
        if s:                                    # 本分支内同窗的其它活动 = 现成宿主候选
            print('     本分支同窗候选宿主: %s' % ([k for k, v in sched.items() if v == s and k != aid] or '无'))
        for b in live:                           # 宿主是不是还压在别的分支（典型：节日分支 dev_festival）
            b_ao = {r[0] for r in _tsv(b, 'tsv/ActvOnline__ActvOnline.tsv') if r and r[0].isdigit()}
            b_sc = [r for r in _tsv(b, 'tsv/ActvOnline__ActvGroupSchedule.tsv')
                    if r and r[0].isdigit() and len(r) > 8]
            miss = [r[4] for r in b_sc
                    if r[4] not in ao and r[4] in b_ao and s and r[2] == s[0]]
            if miss:
                print('     ★ %s 上有本分支没有、且与它同 MainActvID 的活动: %s → 宿主很可能还没同步过来'
                      % (b, sorted(set(miss))))


def _row_by_pk(ref, path, pk, field):
    rows = _tsv(ref, path)
    hdr = rows[5]
    if field not in hdr:
        for r in rows[:200]:
            if r and r[0] == 'ID' and field in r:
                hdr = r; break
    col = hdr.index(field)
    for r in rows[6:]:
        if r and r[0] == str(pk):
            return [int(x) for x in r[col].split(',') if x.strip()]
    return None


def _group_rewards(ref, path, group):
    """Group/Index/ItemID/ItemNum 形态的奖励表 → {index: ['ItemID x Num', ...]}"""
    rows = _tsv(ref, path)
    hdr = rows[5]
    gi, ii, di, ni = (hdr.index(k) for k in ('Group', 'Index', 'ItemID', 'ItemNum'))
    out = {}
    for r in rows[6:]:
        if r and r[gi] == str(group):
            out.setdefault(int(r[ii]), []).append('%s x%s' % (r[di], r[ni]))
    return out


def tier_insert_audit(path, pk, field, base, head='HEAD', reward_path=None, group=None):
    old = _row_by_pk(base, path, pk, field)
    new = _row_by_pk(head, path, pk, field)
    print('== %s[%s].%s  %s -> %s ==' % (path, pk, field, base, head))
    print('  base(%d): %s' % (len(old), old))
    print('  head(%d): %s' % (len(new), new))
    if old == new:
        print('  未改动'); return
    if new[:len(old)] == old:
        kind = '末尾追加 → 安全（存量下标不变）'
    elif new[-len(old):] == old:
        kind = '头部插入 → 全部下标漂移'
    elif set(old) <= set(new):
        kind = '中间插入 → 插入位之后的下标漂移'
    elif set(new) < set(old):
        kind = '删档 → 删除位之后的下标漂移'
    else:
        kind = '换值/混合 → 逐档核'
    print('  判定: %s' % kind)
    if any(x != sorted(x) for x in (old, new)):
        print('  ★ 列表非严格递增，服务端 while 推进会卡档/跳档')
    rw_old = _group_rewards(base, reward_path, group) if reward_path else {}
    rw_new = _group_rewards(head, reward_path, group) if reward_path else {}
    print(NL + '  旧idx  旧阈值 -> 新idx  | 说明' + ('  | 旧奖励 -> 新奖励(同下标)' if reward_path else ''))
    for i, v in enumerate(old):
        j = new.index(v) if v in new else None
        note = '不动' if j == i else ('漂移 %+d' % (j - i) if j is not None else '★ 被删')
        line = '  %5d  %7d -> %s  | %s' % (i, v, ('%5d' % j) if j is not None else '   --', note)
        if reward_path and j != i:
            line += '  | 老玩家停在 idx%d 时按新表拿 %s（原本应拿 %s）' % (
                i, rw_new.get(i, ['无']), rw_old.get(i, ['无']))
        print(line)
    ins = [(j, v) for j, v in enumerate(new) if v not in old]
    for j, v in ins:
        print('  新增 idx%d = %d%s' % (j, v, ('  奖励 %s' % rw_new.get(j)) if reward_path else ''))
    if kind.startswith('末尾追加'):
        return
    print(NL + '  ⚠ 若服务端按下标指针存进度（grep 结算函数看 Idx++），已开活动实例上：')
    if ins:
        print('    - 进度已 >= idx%d 的玩家永远拿不到新增档 %s' % (ins[0][0], [v for _, v in ins]))
    shifted = [i for i, v in enumerate(old) if v in new and new.index(v) != i]
    if shifted:
        print('    - 进度停在 idx%s 的玩家会按新表重领同下标奖励（见上表右列）' % shifted)
    print('    活动未部署/新实例 = 无风险；已开 = 不能热更，改成末尾追加或换奖不动阈值')


def _rows_by_pred(ref, path, pred):
    out = {}
    for r in _tsv(ref, path)[6:]:
        if r and r[0] and pred(r):
            out[r[0]] = TAB.join(r)
    return out


def _parse_pk_spec(spec):
    """'41001500-41001544' ID 区间 / 'rid:1028045-1028062' 按第 2 列（RewardID 等分组列）区间 / 'a,b,c' 逐个主键"""
    col = 0
    if ':' in spec:
        tag, spec = spec.split(':', 1)
        col = 1 if tag in ('rid', 'col2') else int(tag)
    if '-' in spec and ',' not in spec:
        lo, hi = spec.split('-', 1)
        lo, hi = int(lo), int(hi)
        return lambda r: len(r) > col and r[col].isdigit() and lo <= int(r[col]) <= hi
    keys = set(spec.split(','))
    return lambda r: len(r) > col and r[col] in keys


def mirror_audit(path, pk_spec, refs=None):
    """同一改动走两条镜像分支（如 qa_xxx 与 feature/xxx@dev_festival）时，核「commit 文案说的一致」是不是真的：
    ① 每条本地分支 vs 其 origin 对应分支的未推 commit 数（最后一笔撤回最容易只落一边 / 两边都没推）；
    ② 这批行在每个 ref 上的存在性 + 行内容 md5，并把两两不一致的主键列出来（含各 ref 独有的行）。
    2026-09-07 立：审成就礼包 W2-W4，qa 侧 243c4c83 / feature 侧 a0b453e4 两笔撤回都没 push，
    两个 origin 仍含 9 行技能书/金属；commit 文案的「dev_festival 侧」其实是 feature 分支，dev_festival 本身没有。"""
    pred = _parse_pk_spec(pk_spec)
    if not refs:
        cur = _git('rev-parse', '--abbrev-ref', 'HEAD').strip()
        refs = [cur, 'origin/' + cur, 'origin/master', 'origin/qa', 'origin/dev', 'origin/dev_festival']
    print('== mirror-audit %s  rows[%s] ==' % (path, pk_spec))
    print('-- ① 本地分支未推送 commit（本地有、origin 没有） --')
    for ref in refs:
        if ref.startswith('origin/') or ref == 'HEAD':
            continue
        if not _git('rev-parse', '--verify', '-q', 'refs/remotes/origin/' + ref).strip():
            print('  %-50s origin 无对应分支' % ref)
            continue
        ahead = [l for l in _git('log', '--oneline', 'origin/%s..%s' % (ref, ref)).splitlines() if l]
        behind = [l for l in _git('log', '--oneline', '%s..origin/%s' % (ref, ref)).splitlines() if l]
        flag = ('★ 未推 %d' % len(ahead)) if ahead else '已同步'
        print('  %-50s %s%s' % (ref, flag, ('  (落后 origin %d)' % len(behind)) if behind else ''))
        for l in ahead[:5]:
            print('      + ' + l[:110])
    print('-- ② 行存在性 / 内容 md5 --')
    rows = {}
    for ref in refs:
        if not _git('rev-parse', '--verify', '-q', ref).strip():
            print('  %-50s (ref 不存在)' % ref)
            continue
        rows[ref] = _rows_by_pred(ref, path, pred)
        md5 = hashlib.md5('\n'.join(rows[ref][k] for k in sorted(rows[ref])).encode('utf-8')).hexdigest()[:8]
        print('  %-50s rows=%-4d md5=%s' % (ref, len(rows[ref]), md5))
    if not rows:
        return
    print('-- ③ 两两差异（以第一个 ref 为基准；差异按列名逐列打，别截断整行） --')
    base_ref = next(iter(rows))
    base = rows[base_ref]
    # 表头第 6 行（idx5）是英文列名行；差异定位到列名比看截断的整行快一个量级
    hdr = _tsv(base_ref, path)[5]
    for ref, cur in rows.items():
        if ref == base_ref:
            continue
        only_base = sorted(set(base) - set(cur))
        only_cur = sorted(set(cur) - set(base))
        changed = sorted(k for k in set(base) & set(cur) if base[k] != cur[k])
        if not (only_base or only_cur or changed):
            print('  %-50s 与 %s 逐行一致' % (ref, base_ref))
            continue
        print('  %-50s vs %s:' % (ref, base_ref))
        if only_base:
            print('      仅 %s 有: %s' % (base_ref, ','.join(only_base[:20])))
        if only_cur:
            print('      仅 %s 有: %s' % (ref, ','.join(only_cur[:20])))
        for k in changed[:20]:
            a, b = base[k].split(TAB), cur[k].split(TAB)
            cells = [(hdr[i] if i < len(hdr) and hdr[i] else 'col%d' % (i + 1), x, y)
                     for i, (x, y) in enumerate(zip(a, b)) if x != y]
            if len(a) != len(b):
                cells.append(('<列数>', str(len(a)), str(len(b))))
            print('      %s 不同: %s' % (k, '  '.join(
                '%s[%s=%r %s=%r]' % (c, base_ref, x, ref, y) for c, x, y in cells)))


def export_fresh(temp_dir, ref='HEAD'):
    import time, glob
    ct = int(_git('log', '-1', '--format=%ct', ref))
    print('== %s  commit %s @ %s ==' % (temp_dir, ref, time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ct))))
    pys = glob.glob(os.path.join(temp_dir, 'data', '*.py'))
    if not pys:
        print('  无 data/*.py 产物'); return
    mt = max(os.path.getmtime(p) for p in pys)
    verdict = 'FRESH' if mt >= ct else 'STALE ★ 产物早于 commit，重跑 cd Tools/table_exporter && python ExportTable.py'
    print('  产物最新 mtime %s → %s' % (time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mt)), verdict))
    changed = _git('diff', '--name-only', ref + '~1', ref, '--', 'tsv/').splitlines()
    for f in changed:
        sheet = os.path.basename(f).split('__')[-1][:-4]
        p = os.path.join(temp_dir, 'data', sheet + 'Data.py')
        if os.path.exists(p):
            m = os.path.getmtime(p)
            print('  %-40s %sData.py %s %s' % (f, sheet, time.strftime('%H:%M:%S', time.localtime(m)),
                                               'ok' if m >= ct else '★ 旧'))
        else:
            print('  %-40s %sData.py 不存在' % (f, sheet))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'sched-crosscut'
    if cmd == 'transpose':        transpose(sys.argv[2], sys.argv[3].split(','))
    elif cmd == 'sched-crosscut': sched_crosscut()
    elif cmd == 'type-census':    type_census(sys.argv[2])
    elif cmd == 'cellconflict':   cellconflict(*sys.argv[2:7])
    elif cmd == 'embedded-audit': embedded_audit((sys.argv[2] if len(sys.argv) > 2
                                                  else 'origin/master,origin/qa,origin/dev,origin/dev_festival').split(','))
    elif cmd == 'revert-audit':   revert_audit(sys.argv[2], (sys.argv[3] if len(sys.argv) > 3
                                               else 'origin/master,origin/qa,origin/dev,origin/dev_festival').split(','))
    elif cmd == 'tier-insert-audit':
        a = sys.argv[2:]
        tier_insert_audit(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else 'HEAD',
                          a[5] if len(a) > 5 else None, a[6] if len(a) > 6 else None)
    elif cmd == 'export-fresh':   export_fresh(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'HEAD')
    elif cmd == 'mirror-audit':
        a = sys.argv[2:]
        mirror_audit(a[0], a[1], a[2].split(',') if len(a) > 2 else None)
    else: print(__doc__)
