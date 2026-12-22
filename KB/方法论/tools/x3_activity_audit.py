# -*- coding: utf-8 -*-
r"""X3 活动上线前四层体检：外键 / DK三层+guid反查 / i18n缺失 / i18n语言不全 / 前节日残留词。

## 为什么要这个（每条都是踩出来的）
1. **i18n 审计的扫描面必须是「活动全链路的每一行」**，不是「本次新建的 key」。
   周年庆 W1 做过两轮"全量 i18n 体检"，仍漏 36 条 —— 漏的全在 Pack / ChainPack /
   ActvLogin / RankCfg / RuleTips / ActvExchange 这些**二三层子表**上。本工具递归跟外键。
2. **DK 有没有图，判据是 guid 能不能反查到真实文件**，不是「key 名 == png 文件名」。
   按文件名匹配会有大量假阳性（通用件的 key 名和文件名本来就不一样，如
   DK_Bg_CM_Item0 -> img_cm_bg_iconkuang.png），也会漏掉**伪造 guid**
   （周年卡 90 的 DK_video_memorial_card_84_face1 guid 是手编的，按文件名查根本发现不了）。
3. **缺 i18n key 要用「同表同列覆盖率 + 克隆源横比」双重剔误报**。
   有些列惯例就不入 i18n（Pack.Tag 纯百分比、ActvScoreMulti.StageName），
   只看"这个 key 不在表里"会报一堆假问题 —— 巡检假阳性比漏报更伤信任。

## 用法
    # 1) 准备 client 侧三层 dump（只需在换分支/换仓时重跑）
    python x3_activity_audit.py dump-client --client C:\x3-project --ref origin/dev_festival --out .\_clientdump

    # 2) 跑体检
    # --repo 默认 C:\x3-project（读 gdconfig\tsv 磁盘；2026-09-23 起，老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许），传过来会拒绝）
    python x3_activity_audit.py audit --repo C:\x3-project --clientdump .\_clientdump \
        --actv 102806:ActvVoyage:ID:2806:大富翁W1 101031:ActvCrafting:ID:1518:福箱池1 \
        --groups 147 148 --badwords 马戏 深海 樱花

    # --actv 格式: <ActvOnline.ID>:<内容表>:<内容表里对应的列名>:<ContentID值>[:<标签>]
"""
import argparse
import csv
import glob
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

MAXDEPTH = 3
SKIP_TABLES = {'ActvOnline', 'Hero', 'Skin', 'Building', 'Soldier', 'Ship', 'UnitCity', 'TimeCycle'}
LANGS = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']


# ---------- tsv ----------
class Repo:
    def __init__(self, root):
        self.tsv = os.path.join(root, 'tsv')
        self._c = {}

    def load(self, table):
        if table in self._c:
            return self._c[table]
        cands = (glob.glob(os.path.join(self.tsv, '**', table + '__' + table + '.tsv'), recursive=True)
                 or glob.glob(os.path.join(self.tsv, '**', '*__' + table + '.tsv'), recursive=True)
                 or glob.glob(os.path.join(self.tsv, '**', table + '__*.tsv'), recursive=True))
        if not cands:
            self._c[table] = None
            return None
        rows = list(csv.reader(io.open(cands[0], encoding='utf-8', newline=''), delimiter='\t'))
        ds = next((i for i, r in enumerate(rows) if r and r[0].strip().isdigit()), None)
        if ds is None or ds < 2:
            self._c[table] = None
            return None
        t = {'path': cands[0], 'fk': rows[2] if len(rows) > 2 else [], 'cn': rows[ds - 2],
             'name': rows[ds - 1], 'data': [r for r in rows[ds:] if r and r[0].strip().isdigit()]}
        t['byid'] = {}
        for r in t['data']:
            t['byid'].setdefault(r[0].strip(), r)
        self._c[table] = t
        return t

    @staticmethod
    def col(t, field):
        for i, n in enumerate(t['name']):
            if n.strip() == field:
                return i
        for i, n in enumerate(t['cn']):
            if n.strip() == field:
                return i
        return None


# ---------- client dump ----------
def dump_client(client, ref, out):
    import subprocess
    os.makedirs(out, exist_ok=True)

    def git(*a):
        return subprocess.run(['git', '-C', client] + list(a), capture_output=True, text=True,
                              encoding='utf-8', errors='replace').stdout

    io.open(os.path.join(out, 'spirits_list.txt'), 'w', encoding='utf-8').write(
        git('ls-tree', '-r', '--name-only', ref, 'client/Assets/Res/UI/Spirits'))
    dk = git('ls-tree', '-r', '--name-only', ref, 'client/Assets/Editor/Config/DisplayKey')
    buf = []
    for line in dk.splitlines():
        if line.strip().endswith('.asset'):
            buf.append('### ' + line.strip())
            buf.append(git('show', ref + ':' + line.strip()))
    io.open(os.path.join(out, 'dk_registry_all.txt'), 'w', encoding='utf-8').write('\n'.join(buf))
    io.open(os.path.join(out, 'tableResInfo.txt'), 'w', encoding='utf-8').write(
        git('show', ref + ':client/Assets/Editor/Config/tableResInfo.txt'))
    # 全仓 .meta 的 guid —— DK「有没有图」的唯一可靠判据
    io.open(os.path.join(out, 'all_guids.txt'), 'w', encoding='utf-8').write(
        git('grep', '-h', '-o', '-E', 'guid: [0-9a-f]{32}', ref, '--', '*.meta'))
    print('dump 完成 ->', out)


def load_client(d):
    sp = {}
    for line in io.open(os.path.join(d, 'spirits_list.txt'), encoding='utf-8'):
        p = line.strip()
        if p.lower().endswith('.png'):
            sp.setdefault(os.path.basename(p)[:-4].lower(), p)
    reg, cur, curfile = {}, None, ''
    for line in io.open(os.path.join(d, 'dk_registry_all.txt'), encoding='utf-8', errors='replace'):
        s = line.strip()
        if s.startswith('### '):
            curfile = os.path.basename(s[4:])
        elif s.startswith('- key: '):
            cur = s[7:].strip()
            reg[cur.lower()] = [curfile, '']
        elif cur and s.startswith('guid: '):
            reg[cur.lower()][1] = s[6:].strip()
            cur = None
    wl = set(l.strip().lower() for l in io.open(os.path.join(d, 'tableResInfo.txt'),
                                                encoding='utf-8', errors='replace') if l.strip())
    guids = set(l.strip()[6:] for l in io.open(os.path.join(d, 'all_guids.txt'), encoding='utf-8')
                if l.strip().startswith('guid: '))
    return sp, reg, wl, guids


# ---------- i18n ----------
def load_i18n(repo):
    p = os.path.join(repo.tsv, 'i18n', 'Text__Text.tsv')
    rows = list(csv.reader(io.open(p, encoding='utf-8', newline=''), delimiter='\t'))
    idx = {}
    for i, h in enumerate(rows[0]):
        if h.strip() in LANGS and h.strip() not in idx:
            idx[h.strip()] = i
    d = {}
    for r in rows[4:]:
        if not r or not r[0].strip():
            continue
        vals = {l: (r[i].strip() if i < len(r) else '') for l, i in idx.items()}
        for k in r[0].split('|'):   # 首列是 | 打包多 key，必须展开
            k = k.strip()
            if k:
                d.setdefault(k, vals)
    return d


# ---------- 递归采集 ----------
def collect(repo, actvs, groups):
    dks, txts, fkerr, seen, items = {}, {}, [], set(), set()

    def scan(tname, r, rowid, depth, origin):
        if (tname, rowid) in seen:
            return
        seen.add((tname, rowid))
        t = repo.load(tname)
        for i, (n, c) in enumerate(zip(t['name'], t['cn'])):
            v = r[i].strip() if i < len(r) else ''
            if not v:
                continue
            cl = (c or '') + '|' + (n or '')
            if 'DK' in cl or v.startswith('DK_'):
                for m in re.finditer(r"DK_[A-Za-z0-9_']+", v):
                    dks.setdefault(m.group(0), set()).add(origin + ':' + tname + '[' + rowid + '].' + n)
            if 'TXT' in cl:
                txts.setdefault(tname + '|' + n + '|' + rowid, {'v': v, 'origin': origin})
            fk = t['fk'][i].strip() if i < len(t['fk']) else ''
            if not fk or fk == 'ActvOnline':
                continue
            tbl, _, fcol = fk.partition('.')
            if tbl == 'Reward' and not fcol:
                fcol = 'RewardID'          # Reward 的组号在 col1 不是主键
            tgt = repo.load(tbl)
            if tgt is None:
                continue
            if fcol:
                gi = repo.col(tgt, fcol)
                if gi is None:
                    continue
                keys = set(x[gi].strip() for x in tgt['data'] if gi < len(x))
            else:
                gi, keys = 0, set(tgt['byid'])
            for tok in re.split(r'[|;]', v):
                tok = tok.strip().split(',')[0].strip()
                if not tok or not tok.lstrip('-').isdigit() or tok == '0':
                    continue
                if tok not in keys:
                    fkerr.append('%s %s[%s].%s(%s) = %s 不在 %s' % (origin, tname, rowid, n, c, tok, fk))
                    continue
                if tbl == 'Item':
                    items.add(tok)
                if depth >= MAXDEPTH or tbl in SKIP_TABLES:
                    continue
                for x in tgt['data']:
                    if gi < len(x) and x[gi].strip() == tok:
                        scan(tbl, x, x[0], depth + 1, origin)

    ao = repo.load('ActvOnline')
    for aid, ctable, ccol, cid, label in actvs:
        if aid not in ao['byid']:
            print('!! ActvOnline 无此行', aid)
            continue
        scan('ActvOnline', ao['byid'][aid], aid, 0, label)
        t = repo.load(ctable)
        if not t:
            print('!! 内容表未找到', ctable)
            continue
        ci = repo.col(t, ccol)
        hit = [x for x in t['data'] if ci is not None and ci < len(x) and x[ci].strip() == cid]
        if not hit:
            print('!! %s: %s.%s=%s 无行' % (label, ctable, ccol, cid))
        for x in hit:
            scan(ctable, x, x[0], 1, label)
    g = repo.load('ActvGroup')
    for gid in groups:
        if gid in g['byid']:
            scan('ActvGroup', g['byid'][gid], gid, 0, 'ActvGroup' + gid)
    return dks, txts, fkerr, seen, items


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('dump-client')
    d.add_argument('--client', required=True)
    d.add_argument('--ref', default='origin/dev_festival')
    d.add_argument('--out', required=True)
    a = sub.add_parser('audit')
    a.add_argument('--repo', default=RR.DEFAULT_REPO,
                   help='x3-project 仓根/worktree 根或其 gdconfig 目录（默认 C:/x3-project，只读磁盘；老仓一律拒绝）')
    a.add_argument('--clientdump', required=True)
    a.add_argument('--actv', nargs='+', required=True, help='ID:内容表:列名:ContentID[:标签]')
    a.add_argument('--groups', nargs='*', default=[])
    a.add_argument('--badwords', nargs='*', default=['马戏', '深海', '尼罗', '樱花', '世界杯', 'Circus'])
    args = ap.parse_args()

    if args.cmd == 'dump-client':
        return dump_client(args.client, args.ref, args.out)

    repo = Repo(RR.gdconfig_dir(args.repo))
    actvs = []
    for s in args.actv:
        p = s.split(':')
        actvs.append((p[0], p[1], p[2], p[3], p[4] if len(p) > 4 else p[0]))
    dks, txts, fkerr, seen, items = collect(repo, actvs, args.groups)
    sp, reg, wl, guids = load_client(args.clientdump)
    i18n = load_i18n(repo)

    print('=' * 78)
    print('扫描 %d 行 | DK %d | TXT %d | 道具 %d' % (len(seen), len(dks), len(txts), len(items)))
    print('\n[1] 外键断链: %d' % len(fkerr))
    for e in fkerr:
        print('   ', e)

    print('\n[2] DK 三层 + guid 反查异常:')
    bad = 0
    for k in sorted(dks):
        base = k[3:].lower() if k.startswith('DK_') else k.lower()
        r = reg.get(base)
        in_wl = k.lower() in wl
        gu = r[1] if r else ''
        resolved = bool(gu) and gu in guids     # guid 反查到真实文件 = 硬判据
        ok = r and gu and in_wl and (resolved or base in sp)
        if ok:
            continue
        bad += 1
        why = []
        if not r:
            why.append('未注册')
        elif not gu:
            why.append('注册无guid')
        elif not resolved:
            why.append('guid反查不到资源(伪造/失效)')
        if not in_wl:
            why.append('不在白名单')
        print('   %-52s %-30s %s' % (k[:52], '/'.join(why), ','.join(sorted(dks[k]))[:60]))
    print('   异常 %d / %d' % (bad, len(dks)))

    print('\n[3] i18n 缺 key（已按同表同列覆盖率剔除「该列惯例不入 i18n」的误报）:')
    miss = {}
    for k, info in txts.items():
        tn, fd, rid = k.split('|')
        if 'TXT_%s_%s_%s' % (tn, fd, rid) not in i18n:
            miss.setdefault((tn, fd), []).append((rid, info))
    total = 0
    for (tn, fd), lst in sorted(miss.items()):
        t = repo.load(tn)
        ci = repo.col(t, fd)
        ne = [r[0].strip() for r in t['data'] if ci is not None and ci < len(r) and r[ci].strip()]
        have = sum(1 for i in ne if 'TXT_%s_%s_%s' % (tn, fd, i) in i18n)
        rate = have / len(ne) if ne else 0
        tag = '*真缺' if rate >= 0.5 else '(该列不入i18n,忽略)'
        print('   %-24s %-22s 该列覆盖率 %3.0f%%  缺 %2d 条  %s' % (tn, fd, rate * 100, len(lst), tag))
        if rate >= 0.5:
            total += len(lst)
            for rid, info in sorted(lst):
                print('        TXT_%s_%s_%s  [%s]  %s' % (tn, fd, rid, info['origin'], info['v'][:44]))
    print('   *真缺合计 %d 条（仍建议逐条与克隆源同名行横比再定）' % total)

    print('\n[4] i18n 语言不全:')
    for k, info in sorted(txts.items()):
        tn, fd, rid = k.split('|')
        v = i18n.get('TXT_%s_%s_%s' % (tn, fd, rid))
        if not v:
            continue
        e = [l for l in LANGS if not v.get(l)]
        if e:
            print('   %-50s [%s] 缺 %s' % ('TXT_%s_%s_%s' % (tn, fd, rid), info['origin'], ','.join(e)))

    print('\n[5] 前节日/旧名残留词:')
    for k, info in sorted(txts.items()):
        tn, fd, rid = k.split('|')
        v = i18n.get('TXT_%s_%s_%s' % (tn, fd, rid))
        if not v:
            continue
        hit = sorted({w for l in LANGS for w in args.badwords if w in (v.get(l) or '')})
        if hit:
            print('   %-50s [%s] %s  cn=%s' % ('TXT_%s_%s_%s' % (tn, fd, rid), info['origin'],
                                               ','.join(hit), (v.get('cn') or '')[:46]))
    print('\n判读铁律：报异常前先拉克隆源同名行横比 —— 不一致才是异常，一致就是设计如此。')


if __name__ == '__main__':
    main()
