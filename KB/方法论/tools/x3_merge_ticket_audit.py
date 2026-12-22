# -*- coding: utf-8 -*-
"""X3 合服 × iGame 活动单 体检：找出「合服之后才开始、却同时部署在源服和目标服」的活动单。

为什么（2026-10-19 万圣之约双实例事故）：
  活动单提单时源服还在 → 源服、目标服各建一份实例。合服时源服实例按「单服部署必迁」迁进目标服。
  合服隔离 ServerMergeShield 只在「合服时间 >= 目标服实例开始时间」时才隐藏目标服那份
  （server/GameServer/Modules/ActivityMgr.cs GetSeaAreaActivityList），
  所以合服之后才开始的活动，迁入玩家会同时看到两份一模一样的活动。

用法:
  python x3_merge_ticket_audit.py                     # 合服表=origin/master Server 表；只看开始时间 >= 现在 的单
  python x3_merge_ticket_audit.py --since 2026-10-19  # 只看开始时间 >= 该 UTC 日期的单（合服日期）
  python x3_merge_ticket_audit.py --branch dev_festival
退出码: 0=无命中 1=有命中 2=环境问题。只读：只调 iGame /ark/activity/list，不改任何东西。
依赖: ~/.igame-auth.json（igame-x3-activity-deploy 同款 token）；C:\\x3-project 可 fetch。

处置口径（见 memory reference_x3_server_merge_shield「活动单跨合服」节）：
  未开始的单 → 合服前把源服从单里剔掉（撤单重提 / 改单）；已开始的单 → 逐服删源服那份实例，
  删之前先确认该 ActvType 的 OnRemoveActivity 会不会回收共享道具（拜访礼包会清空邀请函）。
"""
import argparse, csv, datetime, io, json, pathlib, ssl, subprocess, sys, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument('--branch', default='master', help='读哪个分支的 Server 表（合服批次先落 master）')
ap.add_argument('--since', default=None, help='合服时刻 UTC，"YYYY-MM-DD" 或 "YYYY-MM-DD HH:MM"；开始时间严格晚于它的单才算（早于合服开始的，目标服那份会被 shield 隐藏，不重复）；默认=现在')
ap.add_argument('--repo', default=r'C:\x3-project')
a = ap.parse_args()

try:
    subprocess.run(['git', '-C', a.repo, 'fetch', '-q', 'origin', a.branch], check=False, capture_output=True)
    raw = subprocess.check_output(['git', '-C', a.repo, 'show', 'origin/%s:gdconfig/tsv/Server__Server.tsv' % a.branch])
except Exception as e:
    print('读 Server 表失败:', e); sys.exit(2)
merged = {}
for r in csv.reader(io.StringIO(raw.decode('utf-8', 'replace')), delimiter='\t'):
    if r and r[0].isdigit() and len(r) > 2 and r[2].strip().isdigit():
        merged[r[0]] = r[2].strip()   # 源服 -> 目标服
print('合服表(origin/%s): %d 个源服' % (a.branch, len(merged)))

if a.since:
    fmt = '%Y-%m-%d %H:%M' if ' ' in a.since else '%Y-%m-%d'
    t0 = int(datetime.datetime.strptime(a.since, fmt).replace(tzinfo=datetime.timezone.utc).timestamp() * 1000)
else:
    t0 = int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000)

HOST = 'https://webgw-cn.tap4fun.com'; UI = 'https://igame.tap4fun.com'
try:
    auth = json.loads((pathlib.Path.home() / '.igame-auth.json').read_text(encoding='utf-8'))
except Exception as e:
    print('缺 ~/.igame-auth.json:', e); sys.exit(2)
H = {'accept': '*/*', 'authorization': 'Bearer ' + auth['token'], 'clientid': auth.get('clientId') or auth.get('clientid'),
     'gameid': auth.get('gameId', '1090'), 'regionid': auth.get('regionId', '201'), 'origin': UI, 'referer': UI + '/'}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
tickets = []
for pi in range(1, 20):
    d = json.loads(urllib.request.urlopen(urllib.request.Request(HOST + '/ark/activity/list?pageIndex=%d&pageSize=300' % pi, headers=H),
                                          timeout=120, context=ctx).read().decode('utf-8', 'replace'))
    d = d.get('data') if isinstance(d, dict) else d
    if not d:
        break
    tickets += d
f = lambda t: datetime.datetime.fromtimestamp(t / 1000, datetime.timezone.utc).strftime('%m-%d %H:%M')
hits = 0
for t in sorted(tickets, key=lambda x: x.get('startTime', 0)):
    if t.get('status') not in (2, 4, 5, 7):      # 待审/已审/上线中/生效中
        continue
    if t.get('startTime', 0) <= t0 or t.get('acrossServer'):   # 跨服活动不受影响（不迁、shield 无效）
        continue
    srv = set(s for g in (t.get('servers') or []) for s in g)
    pairs = sorted((s, merged[s]) for s in srv if s in merged and merged[s] in srv)
    if not pairs:
        continue
    hits += 1
    print('id=%s cfg=%s status=%s %s~%s UTC 服=%d 源+目标同单=%d %s' % (t['id'], t.get('activityConfigId'), t.get('status'),
          f(t['startTime']), f(t['endTime']), len(srv), len(pairs), (t.get('name') or '')[:30]))
    print('    ' + ' '.join('%s->%s' % p for p in pairs))
print('命中 %d 张' % hits)
sys.exit(1 if hits else 0)
