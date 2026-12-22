#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""X3「文案换皮」完整性体检 —— 换主题(异星探索→海底探秘/节日换皮/活动改名)后查漏改。

与 x3_activity_audit.py [4][5] 的分工（别再重复造）：
  x3_activity_audit  从「已存在的 TXT_ key」出发，需 --clientdump，查指定活动的 i18n 缺失/语言不全/残留词。
  x3_reskin_audit    从「旧主题词」出发，不需 clientdump，专查换皮漏改，覆盖它看不到的三类：
    (a) 手工 key 家族（TXT_ActvDigKeys_* 这种不由配置表生成的包装词/宝物名）
    (b) ★延时雷：配置源列已填旧词、但 Text 里还没生成对应 key —— 从 key 出发的工具永远看不见，
        下次 i18n 扫描会按旧中文生成 key 并翻 16 语，把换皮成果覆盖回去
    (c) 逐列判「本地化源列 vs 纯备注」，避免把策划备注误报成玩家可见文案

用法：
  python x3_reskin_audit.py --old 异星,能量铲,核心电量,无人机,Alien     # 默认 --repo C:/x3-project
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
  python x3_reskin_audit.py --repo <x3-project worktree> --old 异星,能量铲 --keyprefix TXT_ActvDigKeys_ \
         --refsrc ActvDigKeys__ActvDigKeysTreasure.tsv

判读铁律（沿用 sibling-row 审查法）：
  报异常前先拉克隆源/兄弟行横比 —— 不一致才是异常，一致就是设计如此。
  备注列旧词几乎总是无害；★本地化源列 与 Text 表 col4-19 的旧词才是玩家可见。
"""
import argparse
import collections
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

LANGS = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh',
         'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']
TEXT_REL = 'tsv/i18n/Text__Text.tsv'
# Text__Text.tsv 表头只有 4 行，data 从 idx4；col1=key col2=校对结果 col3=中文修改备份 col4..19=16语
TEXT_HDR = 4
TEXT_CN = 3          # 0-indexed
TEXT_BACKUP = 2      # 「中文修改备份」列：旧词残留在这里是无害备份，不要报


def read_tsv(path):
    try:
        with open(path, encoding='utf-8') as f:
            return [l.rstrip('\n').split('\t') for l in f]
    except Exception:
        return []


def cell(row, i):
    return row[i] if i < len(row) else ''


def load_text(repo):
    """return key -> row(list)"""
    out = {}
    for r in read_tsv(os.path.join(repo, TEXT_REL))[TEXT_HDR:]:
        if not r or not r[0]:
            continue
        for k in r[0].split('|'):
            out[k.strip()] = r
    return out


def infer_loc_cols(repo, text, table_file):
    """实证反推「本地化源列」列位 —— 表头 cnname/en 为空时唯一可靠的办法。

    做法：对表内每行 id，取 Text 里 TXT_<Table>_<Field>_<id> 的 CN 值，
    看它等于该行哪一列 -> 命中最多的列就是该 Field 的源列。
    返回 {col_index: field_name}
    """
    base = os.path.basename(table_file)
    tbl = base.split('__')[0]
    rows = read_tsv(table_file)
    if len(rows) < 7:
        return {}
    data = rows[6:]
    # 该表在 Text 中出现过的字段名
    fields = set()
    pre = 'TXT_%s_' % tbl
    for k in text:
        if k.startswith(pre):
            rest = k[len(pre):].rsplit('_', 1)
            if len(rest) == 2 and rest[1].isdigit():
                fields.add(rest[0])
    hit = collections.Counter()
    for r in data:
        rid = r[0].strip() if r else ''
        if not rid:
            continue
        for fd in fields:
            tr = text.get('TXT_%s_%s_%s' % (tbl, fd, rid))
            if not tr:
                continue
            cn = cell(tr, TEXT_CN).strip()
            if not cn:
                continue
            for i, c in enumerate(r):
                if c.strip() and c.strip() == cn:
                    hit[(fd, i)] += 1
    best = {}
    for (fd, i), n in hit.most_common():
        if n < 5:                       # 样本太少不足以定论
            continue
        if fd not in [v for v in best.values()]:
            if i not in best:
                best[i] = fd
    return best


def classify_col(rows, i, loc_cols):
    """判列语义：★本地化源列 / 备注(不导出) / 导出无key(需确认)"""
    if i in loc_cols:
        return '*** 本地化源列(%s)' % loc_cols[i], 'loc'
    cn_name = cell(rows[4], i)
    cn_desc = cell(rows[3], i)
    if 'TXT_' in cn_name or 'TXT_' in cn_desc:
        return '*** 本地化源列(表头TXT_)', 'loc'
    dom = cell(rows[0], i).strip()
    if not dom:
        return '    备注(dom空,不导出)', 'note'
    return '  ?  导出列无TXT_key(需确认是否显示)', 'maybe'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（默认 %(default)s）')
    ap.add_argument('--old', required=True,
                    help='旧主题词，逗号分隔，如 异星,能量铲,核心电量,Alien')
    ap.add_argument('--keyprefix', default=None,
                    help='手工 key 家族前缀，如 TXT_ActvDigKeys_（查 16 语覆盖 + 死key）')
    ap.add_argument('--refsrc', default=None,
                    help='引用方表（逗号分隔文件名），用于判 keyprefix 家族里哪些是无引用的死 key')
    ap.add_argument('--max', type=int, default=40)
    args = ap.parse_args()

    repo = RR.gdconfig_dir(args.repo)   # 拒老仓；下游 TEXT_REL / tsv/ 相对 gdconfig 目录
    words = [w.strip() for w in args.old.split(',') if w.strip()]
    pat = re.compile('|'.join(re.escape(w) for w in words), re.I)
    text = load_text(repo)
    if not text:
        print('!! 读不到 %s' % TEXT_REL)
        return 2

    print('== X3 换皮完整性体检 ==  repo=%s  旧词=%s' % (repo, ','.join(words)))

    # ---------- [1] 全库配置表旧词扫描 + 列语义分类 ----------
    print('\n[1] 配置表旧词扫描（按列语义分类）')
    loc_hits, maybe_hits, note_cnt = [], [], collections.Counter()
    files = sorted(glob.glob(os.path.join(repo, 'tsv', '**', '*.tsv'), recursive=True))
    tbl_cache = {}
    for f in files:
        if f.replace(os.sep, '/').endswith(TEXT_REL):
            continue
        rows = read_tsv(f)
        if len(rows) < 7:
            continue
        if not any(pat.search(c) for r in rows[6:] for c in r):
            continue
        loc_cols = infer_loc_cols(repo, text, f)
        tbl_cache[f] = (rows, loc_cols)
        for ln, r in enumerate(rows[6:], start=7):
            for i, c in enumerate(r):
                if pat.search(c):
                    tag, kind = classify_col(rows, i, loc_cols)
                    rec = (os.path.basename(f), ln, i + 1, tag, cell(r, 0), c[:46])
                    if kind == 'loc':
                        loc_hits.append(rec)
                    elif kind == 'maybe':
                        maybe_hits.append(rec)
                    else:
                        note_cnt[os.path.basename(f)] += 1
    for rec in loc_hits:
        print('   %s:%d col%d %s id=%s %r' % rec)
    print('   ★本地化源列命中 %d 处（玩家可见，必须改）' % len(loc_hits))
    for rec in maybe_hits[:args.max]:
        print('   %s:%d col%d %s id=%s %r' % rec)
    if maybe_hits:
        print('   ?导出列无key %d 处（多为策划内部名；若同列全表多为裸中文=内部名，低风险）'
              % len(maybe_hits))
    if note_cnt:
        print('   备注列命中（无害）: %s'
              % ', '.join('%s×%d' % (k, v) for k, v in note_cnt.most_common()))

    # ---------- [2] ★延时雷：源列旧词 + Text 里尚无对应 key ----------
    print('\n[2] ★延时雷：配置源列已填旧词，但 Text 里还没生成对应 key')
    print('    （下次 i18n 扫描会按旧中文生成 key 并翻 16 语，把换皮覆盖回去）')
    bomb = 0
    for f, (rows, loc_cols) in tbl_cache.items():
        tbl = os.path.basename(f).split('__')[0]
        for ln, r in enumerate(rows[6:], start=7):
            rid = cell(r, 0).strip()
            if not rid:
                continue
            for i, fd in loc_cols.items():
                v = cell(r, i)
                if v and pat.search(v):
                    key = 'TXT_%s_%s_%s' % (tbl, fd, rid)
                    if key not in text:
                        print('   %s:%d id=%s %s(col%d)=%r  -> %s 尚未生成'
                              % (os.path.basename(f), ln, rid, fd, i + 1, v[:34], key))
                        bomb += 1
    print('   延时雷 %d 处' % bomb)

    # ---------- [3] Text 表内旧词残留 ----------
    print('\n[3] Text 表旧词残留（col3「中文修改备份」不计，那是无害备份）')
    seen = set()
    real = 0
    for k, r in text.items():
        if k in seen:
            continue
        for i in range(TEXT_CN, min(TEXT_CN + 16, len(r))):
            if pat.search(r[i]):
                filled = sum(1 for j in range(TEXT_CN, min(TEXT_CN + 16, len(r)))
                             if cell(r, j).strip())
                print('   %-46s [%s] %r   (%d/16 语有值)'
                      % (k, LANGS[i - TEXT_CN], r[i][:44], filled))
                seen.add(k)
                real += 1
                break
    print('   真残留 %d 个 key（注意词根误伤，如 чуж⊂жемчужина、Alien⊂Aliento）' % real)

    # ---------- [4] 手工 key 家族：16 语覆盖 + 死 key ----------
    if args.keyprefix:
        print('\n[4] key 家族 %s：16 语覆盖 + 死 key' % args.keyprefix)
        fam = {k: v for k, v in text.items() if k.startswith(args.keyprefix)}
        refs = set()
        if args.refsrc:
            for fn in args.refsrc.split(','):
                for g in glob.glob(os.path.join(repo, 'tsv', '**', fn.strip()), recursive=True):
                    for r in read_tsv(g)[6:]:
                        for c in r:
                            if c.startswith(args.keyprefix):
                                refs.add(c.strip())
        short = 0
        for k, r in sorted(fam.items()):
            filled = [LANGS[j] for j in range(16)
                      if cell(r, TEXT_CN + j).strip()]
            if len(filled) < 16:
                print('   %-46s 仅 %d/16 语: %s' % (k, len(filled), ','.join(filled)))
                short += 1
        print('   家族共 %d key，语言不全 %d 个' % (len(fam), short))
        if refs:
            dead = sorted(set(fam) - refs)
            print('   配置表引用 %d 个；无引用(死key，可不改) %d 个: %s'
                  % (len(refs), len(dead), ','.join(d[len(args.keyprefix):] for d in dead[:20])))

    print('\n判读铁律：★本地化源列 + Text col4-19 = 玩家可见，必改；'
          '备注列旧词无害；延时雷现在不改＝翻译完再返工。')
    return 0


if __name__ == '__main__':
    sys.exit(main())
