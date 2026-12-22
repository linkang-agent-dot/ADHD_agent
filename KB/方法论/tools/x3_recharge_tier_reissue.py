#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
X3 节日累充「活动晚开/断档 -> 期间充值进度未计」补发件生成器。

背景与判据(必读)：
  KB/产出-补发邮件/X3/2026-09-21_周年累充100601开启延迟_README_决策记录.md
  核心规律：ActvTask.PreTrace=1(AFRESH) => 活动开启前的充值永远进不了进度，必须人工补，且无双发风险。
  本脚本自动校验 PreTrace，若 =0(USE_CURRENT) 直接拒绝并提示「进度会自动补上，别补发」。

用法:
  python x3_recharge_tier_reissue.py --actv 100601 \
      --start "2026-09-21 08:00:00" --end "2026-09-21 15:30:00" \
      --outdir "C:/ADHD_agent/KB/产出-补发邮件/X3" --tag 周年累充100601开启延迟

可选:
  --below-first-tier grant       未达首档者也补首档(默认 skip=不发)
  --branch origin/dev_festival   读配置的分支
  --repo   C:/x3-project/gdconfig

产出: {outdir}/{date}_{tag}_奖励导入.csv (GBK,6列,无表头) + _补发名单.csv (UTF-8-sig)

注意: created_at 是**北京时间**(ods_user_order.time_zone_name=Asia/Shanghai)，--start/--end 按北京时间填。
"""
import argparse
import collections
import csv
import datetime
import io
import os
import subprocess
import sys

sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql


def show(repo, branch, path):
    out = subprocess.run(['git', 'show', branch + ':' + path], cwd=repo, capture_output=True)
    if out.returncode != 0:
        raise SystemExit('git show 失败 %s:%s\n%s' % (branch, path, out.stderr.decode('utf-8', 'replace')[:300]))
    return [l.split('\t') for l in out.stdout.decode('utf-8').split('\n')]


def header_row(rows, first='ID'):
    for i, r in enumerate(rows):
        if r and r[0] == first:
            return i
    raise SystemExit('找不到表头行')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--actv', required=True, help='ActvOnline.ID，如 100601')
    ap.add_argument('--start', required=True, help='窗口起(北京时间) "YYYY-MM-DD HH:MM:SS"')
    ap.add_argument('--end', required=True, help='窗口止(北京时间)')
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--tag', required=True, help='文件名标签')
    ap.add_argument('--below-first-tier', choices=['skip', 'grant'], default='skip',
                    help='未达首档者: skip=不发(默认) / grant=补首档')
    ap.add_argument('--repo', default='C:/x3-project/gdconfig')
    ap.add_argument('--branch', default='origin/dev_festival')
    ap.add_argument('--dry-run', action='store_true', help='只打印统计，不写文件')
    a = ap.parse_args()

    # 1) ActvOnline: 白名单 + ContentID
    #    ☠ 按表头名定位，禁硬编列号——该列历史上漂过 51->50->49
    ao = show(a.repo, a.branch, 'tsv/ActvOnline__ActvOnline.tsv')
    h = header_row(ao)
    W = ao[h].index('RechargePointPackWhitelist')
    C = ao[h].index('ContentID')
    row = None
    for r in ao[h + 1:]:
        if r and r[0] == a.actv:
            row = r
            break
    if row is None:
        raise SystemExit('ActvOnline 找不到 %s' % a.actv)
    wl = [x.strip() for x in row[W].split('|') if x.strip()]
    cid = row[C].strip()
    if not wl:
        raise SystemExit('%s 白名单为空 => 走全局累充(900)，本脚本不适用' % a.actv)
    print('[1] ActvOnline %s  ContentID=%s  白名单 %d 包' % (a.actv, cid, len(wl)))

    # 2) ActvTask: 档位 + PreTrace 校验（决定该不该补的唯一开关）
    at = show(a.repo, a.branch, 'tsv/ActvTask__ActvTask.tsv')
    ha = header_row(at)
    iC = at[ha].index('ContentID')
    iT = at[ha].index('TaskType')
    iN = at[ha].index('Count')
    iP = at[ha].index('PreTrace')
    iR = at[ha].index('Reward')
    tiers = [r for r in at[ha + 1:] if len(r) > iR and r[iC] == cid and r[iT] == '902']
    if not tiers:
        raise SystemExit('ActvTask 找不到 ContentID=%s 的 902 档位' % cid)
    pre = set(r[iP] for r in tiers)
    if pre != {'1'}:
        raise SystemExit('⛔ PreTrace=%s 非全 1(AFRESH)。PreTrace=0 时进度会从存档累计自动补上，'
                         '补发=双发。停止。' % sorted(pre))
    print('[2] 档位 %d 档，PreTrace 全=1(AFRESH) => 确认进度补不上，需补发' % len(tiers))

    # 3) Reward 展开
    rw = show(a.repo, a.branch, 'tsv/Reward__Reward.tsv')
    hr = header_row(rw)
    jR = rw[hr].index('RewardID')
    jId = rw[hr].index('ItemID')
    jN = rw[hr].index('MinNum')
    reward = collections.defaultdict(list)
    for r in rw[hr + 1:]:
        if len(r) > jN and r[jR]:
            reward[r[jR]].append((r[jId], int(r[jN] or 0)))
    TIERS = sorted(((int(r[iN]), r[iR]) for r in tiers), key=lambda x: x[0])
    print('[3] 档位表:')
    for cnt, rid in TIERS:
        items = reward.get(rid, [])
        print('      积分>=%-6d ($%-5d) -> %s' % (cnt, cnt // 10,
              ', '.join('%sx%d' % (i, n) for i, n in items)))

    # 4) 订单（积分 = USD x 10，用 pay_price；别用 actual_charge，TOKEN 单位是 USDx100）
    inlist = "','".join(wl)
    sql = """
SELECT server_id, user_id, round(sum(pay_price),2) usd
FROM v1090.ods_user_order
WHERE partition_date BETWEEN '%s' AND '%s'
  AND pay_status=1
  AND created_at >= timestamp '%s' AND created_at < timestamp '%s'
  AND iap_id IN ('%s')
GROUP BY 1,2 ORDER BY 3 DESC
""" % (a.start[:10], a.end[:10], a.start, a.end, inlist)
    rows = execute_sql(sql, 'TRINO_HF')
    print('[4] 窗口内白名单充值玩家 %d 人' % len(rows))

    # 5) 积分 -> 档位 -> 道具
    out = []
    for r in rows:
        pts = int(round(float(r['usd']) * 10))
        got = [rid for cnt, rid in TIERS if pts >= cnt]
        below = not got
        if below:
            if a.below_first_tier == 'skip':
                continue
            got = [TIERS[0][1]]
        agg = collections.Counter()
        for rid in got:
            for iid, n in reward.get(rid, []):
                agg[iid] += n
        out.append({'server_id': r['server_id'], 'user_id': r['user_id'],
                    'usd': float(r['usd']), 'points': pts,
                    'items': dict(agg), 'below': below})

    total = collections.Counter()
    for o in out:
        for i, n in o['items'].items():
            total[i] += n
    print('[5] 收件 %d 人 / 服 %d 个' % (len(out), len(set(o['server_id'] for o in out))))
    print('    道具合计: %s' % ', '.join('%sx%d' % (i, n) for i, n in total.items()))
    print('    未达首档: %d 人 (模式=%s)' % (sum(1 for o in out if o['below']), a.below_first_tier))

    if a.dry_run:
        print('[6] --dry-run，未写文件')
        return

    os.makedirs(a.outdir, exist_ok=True)
    d = datetime.date.today().isoformat()
    p1 = '%s/%s_%s_奖励导入.csv' % (a.outdir, d, a.tag)
    with io.open(p1, 'w', encoding='gbk', newline='') as f:
        w = csv.writer(f)
        for o in out:
            s = ', '.join('%s*%d' % (i, n) for i, n in o['items'].items())
            w.writerow([o['server_id'], o['user_id'], '[' + s + ']', '', '', ''])
    p2 = '%s/%s_%s_补发名单.csv' % (a.outdir, d, a.tag)
    with io.open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['server_id', 'user_id', '窗口内充值USD', '累充积分', '道具', '未达首档'])
        for o in out:
            w.writerow([o['server_id'], o['user_id'], o['usd'], o['points'],
                        ' '.join('%sx%d' % (i, n) for i, n in o['items'].items()),
                        '是' if o['below'] else ''])
    print('[6] 产出:\n    %s\n    %s' % (p1, p2))
    print('')
    print('下一步: 文案用 Text 表官方译文裁剪(见 README)，再跑')
    print('    python ~/.claude/skills/igame-skill/scripts/igame_mail_send.py \\')
    print('        --csv <奖励导入> --content <content.json> --remark "..."')
    print('    缺省 dry-run，加 --send 才真发；发后 status=2 需另一个人去 iGame 放行。')


if __name__ == '__main__':
    main()
