#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""X3 配置行「备注被合并冲空」体检 —— 找出下一个被误占的 TimeCycle 行。

为什么需要它（2026-09-15 酒馆争霸误开事故）：
  TimeCycle 1516 本有备注「活动-100702 跨服最佳酒馆-占位 (iGame 后台手动开)」，
  07-15~07-21 期间被合并**反复冲掉**（6 个 commit 间「有→空→有→空」来回跳，
  因为别的分支上存着"无备注版"），最终彻底变空。
  两个月后有人看到这行 **空备注 + TriggerTime=2099**，判定为空闲占位行，
  改成「26周年庆-拜访装扮W2」+ 2026-09-11 ⇒ 酒馆争霸从 09-11 起自动开启 7 天。

  ⇒ **空备注不代表没人用，很可能是被合并冲掉的。**
     一行「被引用 + 备注空」就是下一个事故。

判据：
  应有备注 = 若干历史版本里出现过的**非空**备注（取并集，谁先有算谁）
  被冲空    = 应有备注非空 && 当前为空
  高危      = 被冲空 && 仍被 ActvOnline 引用（引用看 col8 TimeController，不看备注）

用法：
    python x3_tc_note_wipe_audit.py                 # 默认 --repo C:/x3-project
    （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
    python x3_tc_note_wipe_audit.py --revs "origin/master@{2026-06-10},abc1234"
    python x3_tc_note_wipe_audit.py --show-all   # 连未被引用的也列

☠ 注意：`<rev>@{date}` 依赖**本地 reflog**，换台机器/新 clone 可能取不到；
  取不到的 rev 会被跳过并提示，不影响其余。想稳就传具体 commit sha。
"""
import argparse
import csv
import io
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

if sys.stdout.encoding and sys.stdout.encoding.lower() not in ('utf-8', 'utf8'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TC_REL = RR.TSV + 'TimeCycle__TimeCycle.tsv'     # 仓根相对：gdconfig/tsv/...
AO_REL = RR.TSV + 'ActvOnline__ActvOnline.tsv'
AO_TC_COL = 7          # ActvOnline col8(1-based) = TimeController
DEFAULT_REVS = ['origin/master@{2026-06-10}', 'origin/master@{2026-07-01}',
                'origin/master@{2026-07-15}', 'origin/master@{2026-08-15}']


def parse(text):
    return [r for r in csv.reader(io.StringIO(text, newline=''), delimiter='\t')]


def read_file(path):
    return io.open(path, encoding='utf-8', newline='').read()


def git_show(repo, rev, rel):
    r = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (rev, rel)],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return None if r.returncode != 0 else r.stdout.decode('utf-8', 'replace')


def notes(text, id_col=0, note_col=1):
    out = {}
    for r in parse(text):
        if r and len(r) > note_col and r[id_col].strip().isdigit():
            out[r[id_col].strip()] = r[note_col]
    return out


def main():
    ap = argparse.ArgumentParser(description='X3 TimeCycle 备注被冲空体检')
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（只读，默认 %(default)s）')
    ap.add_argument('--revs', help='历史版本，逗号分隔；默认取四个月度快照')
    ap.add_argument('--show-all', action='store_true', help='连"未被引用"的也全部列出')
    a = ap.parse_args()
    a.repo = RR.resolve(a.repo)   # 拒老仓；git show 必须在仓根

    tc_path = os.path.join(a.repo, TC_REL)
    ao_path = os.path.join(a.repo, AO_REL)
    for p in (tc_path, ao_path):
        if not os.path.exists(p):
            raise SystemExit('找不到 %s' % p)

    cur = notes(read_file(tc_path))

    revs = [x.strip() for x in a.revs.split(',')] if a.revs else DEFAULT_REVS
    best, used, skipped = {}, [], []
    for rev in revs:
        t = git_show(a.repo, rev, TC_REL)
        if t is None:
            skipped.append(rev)
            continue
        used.append(rev)
        for k, v in notes(t).items():
            if v.strip() and k not in best:
                best[k] = v
    if skipped:
        print('⚠ 这些 rev 取不到（多半是本地 reflog 没有该时间点），已跳过：')
        for r in skipped:
            print('    %s' % r)
    if not used:
        raise SystemExit('没有可用的历史版本，换 --revs 传具体 commit sha')
    print('历史基线 rev：%s\n' % ', '.join(used))

    ref = {}
    for r in parse(read_file(ao_path)):
        if not (r and r[0].strip().isdigit()):
            continue
        t = (r[AO_TC_COL] if len(r) > AO_TC_COL else '').strip()
        if t.isdigit() and t != '0':
            ref.setdefault(t, []).append((r[0], r[1] if len(r) > 1 else ''))

    wiped = [(k, best[k]) for k, v in cur.items()
             if not v.strip() and best.get(k, '').strip()]
    hot = [(k, n) for k, n in wiped if k in ref]
    cold = [(k, n) for k, n in wiped if k not in ref]

    print('=' * 70)
    print('🔴 高危：备注被冲空【且仍被活动引用】—— 下一个被误占的就是它们')
    print('=' * 70)
    if not hot:
        print('  （无）')
    for k, note in sorted(hot, key=lambda x: int(x[0])):
        row = [r for r in parse(read_file(tc_path)) if r and r[0].strip() == k]
        trig = row[0][5] if row and len(row[0]) > 5 else ''
        print('  TC=%-8s 原备注=[%s]' % (k, note[:52]))
        print('           当前触发=[%s]' % trig)
        for aid, aname in ref[k]:
            print('           <- AO %s %s' % (aid, (aname or '(无名)')[:34]))
    print('\n' + '-' * 70)
    print('备注被冲空但【无活动引用】：%d 条（已下线残留，占用了也不会误开活动）' % len(cold))
    if a.show_all:
        for k, note in sorted(cold, key=lambda x: int(x[0])):
            print('    TC=%-8s [%s]' % (k, note[:52]))
    print('-' * 70)
    print('合计被冲空 %d 条，其中高危 %d 条' % (len(wiped), len(hot)))
    if hot:
        print('\n修法：把原备注补回去，并写明「归属 AO 号 + 为什么是这个时间 + 勿占用」。')
        print('      ☠ dev/qa/master 三分支必须一起补 —— 冲空的机制就是分支间互相覆盖，')
        print('        只补一个分支，下次合并又被冲回去。')
    return 1 if hot else 0


if __name__ == '__main__':
    sys.exit(main())
