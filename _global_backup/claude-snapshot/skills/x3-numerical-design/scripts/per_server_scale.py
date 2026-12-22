#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""X3「单服规模」分布查询 —— 定全服限量 / 限购 / 人数类门槛前先跑这个。

为什么需要：X3 单服真实规模比直觉小一个量级。2026-08 马戏节 87 服实测单服 DAU 中位仅 104、
日付费人数中位 7.55、日节日买家中位 2.75 —— 所以「全服限量 300」这类数永远触发不了＝限量形同虚设。
拍脑袋定限量的教训见 .cursor\\x3-config-library\\must-check.md「四、数值」。

出四张分布表（均值/中位/P90/max，按服聚合后再取分位）：
  1. 单服 DAU（近 N 日均）
  2. 单服日付费人数（全大盘）
  3. 单服日「节日」买家数（需 --packs）
  4. 各价位档：单量 / 服均每日单量 / 单服单日单量分位  ← 定限量最直接的一张

用法：
    # 服列表 + 节日包白名单都从节日监控脚本/配置自动取
    python per_server_scale.py --servers-from-monitor x3_circus_daily.py \
        --recharge-actv 100599 --start 2026-07-31 --end 2026-08-04 --out r.txt

    # 或直接给
    python per_server_scale.py --servers 1170,1270,1310 --start 2026-07-31 --end 2026-08-04
    python per_server_scale.py --servers-from-monitor x3_circus_daily.py --no-fest

口径依据：
  - DAU 走 ods_user_login（dl_active_user_d 没有 server_id 不能用）——reference_x3_server_coverage_query
  - 收入 USD：currency_type='usd' 取 actual_charge，否则 pay_price（TOKEN 的 actual_charge 是 USD×100）
  - 数仓时区＝北京，partition_date 按北京日切 —— reference_x3_festival_monitor
  - 节日包全集＝ActvOnline 累充活动行的 RechargePointPackWhitelist（别用 iap_id 前缀猜）
"""
import argparse
import csv
import io
import os
import re
import subprocess
import sys
from datetime import datetime

NL = chr(10)
TAB = chr(9)
DS = 'TRINO_HF'
MONITOR_DIR = r'C:\ADHD_agent\skills\x3-festival-monitor'
GDCONFIG = r'C:\x3\gdconfig'

for p in (r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts', MONITOR_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)
try:
    from _datain_api import execute_sql
except ImportError:
    sys.exit('找不到 _datain_api，检查 ai-to-sql skill 路径')


def servers_from_monitor(fname):
    """从节日监控脚本里抠 _XXX_SERVERS 显式清单（别用 BETWEEN，合服空 id 要剔）。"""
    path = fname if os.path.isabs(fname) else os.path.join(MONITOR_DIR, fname)
    src = io.open(path, encoding='utf-8').read()
    m = re.search(r'_[A-Z]+_SERVERS\s*=\s*\((.*?)\)\s*' + NL, src, re.S)
    if not m:
        sys.exit('没在 %s 里找到 _*_SERVERS' % path)
    ids = sorted(set(i for i in re.findall(r'(\d{4})', m.group(1)) if 1000 <= int(i) <= 2999))
    return ids


def packs_from_config(actv_id, branch='origin/dev'):
    """从 ActvOnline 的 RechargePointPackWhitelist 取节日包全集。
    走 git show 读指定分支：主仓工作树常年带脏改动/在别的分支，直读会拿到错的白名单。"""
    out = subprocess.run(['git', '-C', GDCONFIG, 'show',
                          '%s:tsv/ActvOnline__ActvOnline.tsv' % branch], capture_output=True)
    if out.returncode != 0:
        sys.exit('git show 失败：%s' % out.stderr.decode('utf-8', 'ignore')[:200])
    # ⚠️ 必须用 csv.reader：该表有跨行的引号包裹单元格，裸 split(NL) 会错位
    rows = list(csv.reader(io.StringIO(out.stdout.decode('utf-8')), delimiter=TAB))
    wh = None
    for r in rows[:12]:
        for ci, c in enumerate(r):
            if 'RechargePointPackWhitelist' in c:
                wh = ci
    if wh is None:
        sys.exit('没找到 RechargePointPackWhitelist 列')
    for r in rows:
        if r and r[0] == str(actv_id) and len(r) > wh:
            return [p for p in r[wh].split('|') if p.strip()]
    sys.exit('ActvOnline 里没有 %s 行' % actv_id)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--servers', help='逗号分隔 server_id')
    ap.add_argument('--servers-from-monitor', help='节日监控脚本文件名，自动抠 _*_SERVERS')
    ap.add_argument('--packs', help='逗号分隔 iap_id')
    ap.add_argument('--recharge-actv', help='累充活动 ContentID，自动取该节日包白名单')
    ap.add_argument('--branch', default='origin/dev', help='读配置的分支，默认 origin/dev')
    ap.add_argument('--start', required=True, help='窗口起（北京日，含）')
    ap.add_argument('--end', required=True, help='窗口止（北京日，含）；建议排除进行中的当天')
    ap.add_argument('--dau-days', type=int, default=7, help='DAU 取近 N 日均，默认 7')
    ap.add_argument('--no-fest', action='store_true', help='跳过节日相关两张表')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()

    if a.servers_from_monitor:
        ids = servers_from_monitor(a.servers_from_monitor)
    elif a.servers:
        ids = sorted(set(x.strip() for x in a.servers.split(',') if x.strip()))
    else:
        sys.exit('要给 --servers 或 --servers-from-monitor')
    SRV = ','.join(ids)
    NS = len(ids)

    packs = None
    if not a.no_fest:
        if a.recharge_actv:
            packs = packs_from_config(a.recharge_actv, a.branch)
        elif a.packs:
            packs = [x.strip() for x in a.packs.split(',') if x.strip()]
    PK = ','.join("'%s'" % p for p in packs) if packs else None

    # ⚠️ 天数必须用真日期差（闭区间 +1）。别用「截日号相减」——跨月会算出负数/1 天，
    #    2026-07-31~08-04 曾因此把服均单量放大 5 倍（1678/87/2 而非 /5）。
    _d1 = datetime.strptime(a.start, '%Y-%m-%d')
    _d2 = datetime.strptime(a.end, '%Y-%m-%d')
    days = (_d2 - _d1).days + 1
    if days < 1:
        sys.exit('BLOCK: --end 早于 --start')
    L = ['单服规模分布  服数=%d  窗口=%s~%s  节日包=%s'
         % (NS, a.start, a.end, (len(packs) if packs else '未指定'))]

    def run(title, sql):
        L.append(NL + '=== ' + title + ' ===')
        try:
            rows = execute_sql(sql.strip().rstrip(';'), DS)
        except Exception as e:
            L.append('QUERY FAIL: %s' % e)
            return
        if not rows:
            L.append('(空)')
            return
        keys = list(rows[0].keys())
        L.append(' | '.join(keys))
        for r in rows[:60]:
            L.append(' | '.join(str(r.get(k)) for k in keys))

    run('① 单服 DAU（近 %d 日均）' % a.dau_days, """
WITH d AS (
  SELECT server_id, partition_date, COUNT(DISTINCT user_id) AS dau
  FROM iceberg.v1090.ods_user_login
  WHERE partition_date BETWEEN date_format(date '%s' - INTERVAL '%d' DAY,'%%Y-%%m-%%d') AND '%s'
    AND TRY_CAST(server_id AS INTEGER) IN (%s)
  GROUP BY server_id, partition_date),
s AS (SELECT server_id, AVG(dau) AS v FROM d GROUP BY server_id)
SELECT COUNT(*) AS servers, ROUND(AVG(v),0) AS mean, ROUND(approx_percentile(v,0.5),0) AS p50,
       ROUND(approx_percentile(v,0.9),0) AS p90, ROUND(MAX(v),0) AS max_v, ROUND(MIN(v),0) AS min_v
FROM s
""" % (a.end, a.dau_days, a.end, SRV))

    run('② 单服日付费人数（全大盘）', """
WITH d AS (
  SELECT server_id, partition_date, COUNT(DISTINCT user_id) AS p
  FROM iceberg.v1090.ods_user_order
  WHERE pay_status=1 AND partition_date BETWEEN '%s' AND '%s'
    AND TRY_CAST(server_id AS INTEGER) IN (%s)
  GROUP BY server_id, partition_date),
s AS (SELECT server_id, AVG(p) AS v FROM d GROUP BY server_id)
SELECT COUNT(*) AS servers, ROUND(AVG(v),2) AS mean, ROUND(approx_percentile(v,0.5),2) AS p50,
       ROUND(approx_percentile(v,0.9),2) AS p90, ROUND(MAX(v),2) AS max_v
FROM s
""" % (a.start, a.end, SRV))

    if PK:
        run('③ 单服日「节日」买家数', """
WITH d AS (
  SELECT server_id, partition_date, COUNT(DISTINCT user_id) AS p
  FROM iceberg.v1090.ods_user_order
  WHERE pay_status=1 AND partition_date BETWEEN '%s' AND '%s'
    AND TRY_CAST(server_id AS INTEGER) IN (%s) AND iap_id IN (%s)
  GROUP BY server_id, partition_date),
s AS (SELECT server_id, AVG(p) AS v FROM d GROUP BY server_id)
SELECT COUNT(*) AS servers, ROUND(AVG(v),2) AS mean, ROUND(approx_percentile(v,0.5),2) AS p50,
       ROUND(approx_percentile(v,0.9),2) AS p90, ROUND(MAX(v),2) AS max_v
FROM s
""" % (a.start, a.end, SRV, PK))

        run('④ ★各价位档：单服单日单量分位（定限量直接看这张）', """
WITH t AS (
  SELECT server_id, partition_date,
         ROUND(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END,2) AS usd,
         COUNT(*) AS c
  FROM iceberg.v1090.ods_user_order
  WHERE pay_status=1 AND partition_date BETWEEN '%s' AND '%s'
    AND TRY_CAST(server_id AS INTEGER) IN (%s) AND iap_id IN (%s)
  GROUP BY 1,2,3)
SELECT usd, SUM(c) AS orders_total, ROUND(SUM(c)*1.0/%d/%d,3) AS per_server_per_day,
       ROUND(AVG(c),2) AS mean_c, ROUND(approx_percentile(c,0.5),1) AS p50,
       ROUND(approx_percentile(c,0.9),1) AS p90, MAX(c) AS max_c
FROM t GROUP BY usd HAVING COUNT(*) >= 5 ORDER BY usd
""" % (a.start, a.end, SRV, PK, NS, days))

        L.append(NL + '定限量提示：低价/走量档卡到 p90 附近（中位服不触发、大服售罄＝稀缺感真实）；'
                      '高价档放宽当保险丝（卡顶档=重演 X3 买光即止的天花板）。')

    txt = NL.join(L)
    if a.out:
        io.open(a.out, 'w', encoding='utf-8').write(txt + NL)
        print('written ' + a.out)
    else:
        sys.stdout.buffer.write((txt + NL).encode('utf-8'))


if __name__ == '__main__':
    main()
