# -*- coding: utf-8 -*-
"""万圣勋章 1235 回收多补 —— 每 3 小时复查「已回收未领」的人，新领了补钻邮件的追加扣除（每个勋章 75 钻）。

计划任务 ClaudeX3MedalDebtLoop 直调 python（不烧 token）。每轮：
 1. 数仓：回收流水 × 补钻领取（reason item_op_activity_close_item_recycle_replace，按道具拆行）
    某人有一行 == 勋章数×100 ⇒ 勋章那份按 100 钻领了（热更后按 25 结算的人金额对不上，自然不进）
 2. 减去台账（扣除台账.csv，已进过任一批次的 uid）⇒ 本轮新增
 3. 只推 master（10-26 用户定，df/dev/qa 不管）：
      上一批 MR 还开着 ⇒ 追加到同一分支（不升版本也行，但版本号统一取 state.version）
      已合并 ⇒ 从 origin/<分支> 拉新分支 + 新 MR
    版本号：master 的当前 MR 已合并 ⇒ version+1（DebtRecycle 水印按玩家取最大 VersionID，新批次必须更大）
 4. 写台账 + 批次 CSV + 日志，弹气泡提醒去找 Maintainer 合
用法：python debt_loop.py [--dry-run]
"""
import csv, io, json, os, subprocess, sys, datetime, urllib.request, shutil, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, '_loop_state.json')
LEDGER = os.path.join(HERE, '扣除台账.csv')
LOG = os.path.join(HERE, '_loop_log.txt')
REPO = r'C:\x3-project'
TSV = 'gdconfig/tsv/DebtRecycle__DebtRecycle.tsv'
TARGETS = ['master']   # 10-26 用户定：只走 master，df/dev/qa 不管
END = datetime.datetime(2026, 11, 26, 8, 0)   # 回收补钻邮件保存 30 天
API = 'https://git.tap4fun.com/api/v4/projects/2859'
DRY = '--dry-run' in sys.argv


def log(msg):
    line = f"{datetime.datetime.now():%m-%d %H:%M} {msg}"
    print(line)
    with io.open(LOG, 'a', encoding='utf-8') as f: f.write(line + '\n')


def toast(msg):
    msg = msg.replace("'", '').replace('"', '')
    ps = ("Add-Type -AssemblyName System.Windows.Forms;$n=New-Object System.Windows.Forms.NotifyIcon;"
          "$n.Icon=[System.Drawing.SystemIcons]::Information;$n.Visible=$true;"
          f"$n.ShowBalloonTip(15000,'万圣勋章扣回','{msg}','Info');Start-Sleep 16;$n.Dispose()")
    subprocess.Popen(['powershell', '-NoProfile', '-Command', ps])


def gl(path, data=None, method='GET'):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(data).encode() if data else None,
                                 headers={'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN'], 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req))


def git(*a, cwd=REPO):
    env = dict(os.environ, MSYS_NO_PATHCONV='1')
    return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True, encoding='utf-8', env=env).stdout


def query(ledger):
    """返回本轮要扣的人：[{uid,sid,m,val}]。
    用户 10-26：①最多扣到当前钻石余额，不扣负 ②余额后来又有了可以再扣，直到扣满 勋章×75。
    ⇒ 应扣总额 owed=勋章×75；已出表 billed=台账里该人各批之和；本轮 val=min(owed-billed, 当前余额)。
    ☠ 防同一份余额扣两次：已出过表的人，只有数仓里实扣(reason cfg:apply:recycle，10-26 15:00 后)≥ billed
      （上一批确实落地了）才再出下一批；还没登录入账的这轮跳过。"""
    sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
    from _datain_api import execute_sql
    rec = execute_sql("""SELECT user_id, max(server_id) sid, sum(change_count) m FROM v1090.ods_user_asset
      WHERE asset_id='Item_1235' AND reason_id='item_op_activity_close_item_recycle' AND partition_date>='2026-10-26' GROUP BY 1""", 'TRINO_HF')
    cl = execute_sql("""SELECT user_id, change_count c FROM v1090.ods_user_asset WHERE asset_id='Item_1002'
      AND reason_id='item_op_activity_close_item_recycle_replace' AND partition_date>='2026-10-26'""", 'TRINO_HF')
    claims = {}
    for r in cl: claims.setdefault(r['user_id'], []).append(int(r['c']))
    billed = {}
    for r in ledger: billed[r['玩家UID']] = billed.get(r['玩家UID'], 0) + int(r['扣钻'])
    cand = []
    for r in rec:
        m = int(r['m'])
        if m > 0 and (m * 100) in claims.get(r['user_id'], []):
            owe = m * 75 - billed.get(r['user_id'], 0)
            if owe > 0:
                cand.append({'uid': r['user_id'], 'sid': r['sid'], 'm': m, 'owe': owe, 'billed': billed.get(r['user_id'], 0)})
    if not cand:
        return []
    inl = ','.join("'%s'" % r['uid'] for r in cand)
    bal = {b['user_id']: int(b['balance']) for b in execute_sql(f"""
      WITH last AS (SELECT user_id, balance, row_number() OVER (PARTITION BY user_id ORDER BY created_at DESC) rn
       FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND asset_id='Item_1002' AND user_id IN ({inl}) AND balance IS NOT NULL)
      SELECT user_id, balance FROM last WHERE rn=1""", 'TRINO_HF')}
    olds = [r['uid'] for r in cand if r['billed'] > 0]
    got = {}
    if olds:
        inl2 = ','.join("'%s'" % u for u in olds)
        got = {g['user_id']: int(g['n']) for g in execute_sql(f"""SELECT user_id, sum(change_count) n FROM v1090.ods_user_asset
          WHERE partition_date>='2026-10-26' AND created_at>=timestamp '2026-10-26 18:00:00' AND asset_id='Item_1002'
          AND reason_id IN ('cfg:apply:recycle','cfg:cap:recycle') AND user_id IN ({inl2}) GROUP BY 1""", 'TRINO_HF')}
    # 封顶模式（cfg:cap:recycle）落地过的人：实扣可能 < 出表值且不挂欠帐 ⇒ 以实扣为准重算还欠多少
    capped = set()
    if olds:
        capped = {g['user_id'] for g in execute_sql(f"""SELECT DISTINCT user_id FROM v1090.ods_user_asset
          WHERE partition_date>='2026-10-26' AND asset_id='Item_1002' AND reason_id='cfg:cap:recycle' AND user_id IN ({inl2})""", 'TRINO_HF')}
    out = []
    for r in cand:
        if r['uid'] not in bal:
            continue
        if r['uid'] in capped:
            r = dict(r, owe=r['m'] * 75 - got.get(r['uid'], 0))
            if r['owe'] <= 0:
                continue
        elif r['billed'] > 0 and got.get(r['uid'], 0) < r['billed']:
            continue   # 上一批还没落地（没登录 / 旧逻辑在扣欠账），这轮不再出表
        v = min(r['owe'], bal[r['uid']])
        if v > 0:
            out.append(dict(r, val=v))
    return out


def append_rows(path, rows, ver):
    # Arg2:[1]＝封顶模式（!4392）：服务端执行时只扣当下持有量、余数不挂欠帐；Val 仍按出表余额封顶，代码未热更时也安全
    raw = io.open(path, 'rb').read()
    if b'\r\n' in raw: raise SystemExit('tsv 含 CRLF')
    if not raw.endswith(b'\n'): raw += b'\n'
    ids = [int(l.split(b'\t')[0]) for l in raw.split(b'\n') if l[:1].isdigit() and l.split(b'\t')[0].isdigit() and len(l.split(b'\t')[0]) >= 5]
    nid = max(ids)
    lines = []
    for r in rows:
        nid += 1
        if r['val'] <= 0:
            nid -= 1; continue
        lines.append(f'{nid}\t{r["uid"]}\t{r["sid"]}\t"[{{""ID"":1002,""Val"":{r["val"]},""Arg1"":0,""Arg2"":[1]}}]"\t{ver}')
    io.open(path, 'wb').write(raw + ('\n'.join(lines) + '\n').encode())


def push_target(b, st, rows, ver, stamp):
    t = st['targets'][b]
    mr = gl(f"/merge_requests/{t['mr']}") if t.get('mr') else None
    reuse = mr is not None and mr['state'] == 'opened'
    if mr is not None and mr['state'] == 'closed':
        raise RuntimeError(f'{b} MR !{t["mr"]} 被关了，停下来等人看')
    branch = t['branch'] if reuse else f'fix/hw-medal-debt-v{ver}-{b}-{stamp}'
    base = f'origin/{t["branch"]}' if reuse else f'origin/{b}'
    git('fetch', '-q', 'origin', b, *( [t['branch']] if reuse else []))
    wt = tempfile.mkdtemp(prefix='x3medal_')
    shutil.rmtree(wt)
    try:
        git('worktree', 'add', '-q', '--no-checkout', '-B', branch, wt, base)
        git('sparse-checkout', 'set', '--no-cone', '/' + TSV, cwd=wt)
        git('checkout', '-q', branch, cwd=wt)
        append_rows(os.path.join(wt, TSV), rows, ver)
        msg = f'X3NEW-万圣勋章1235回收多补扣回: DebtRecycle VersionID={ver} 追加{len(rows)}人(新领补钻), 合计{sum(r["val"] for r in rows)}钻(按余额封顶)'
        git('commit', '-q', '-am', msg, cwd=wt)
        if DRY:
            log(f'[dry] {b}: 会推 {branch}（{"追加到 !" + str(t["mr"]) if reuse else "新 MR"}）')
            return
        git('push', '-q', '-u', 'origin', branch, cwd=wt)
    finally:
        try: git('worktree', 'remove', '--force', wt)
        except Exception: pass
        try: git('branch', '-D', branch)
        except Exception: pass
    if not reuse:
        j = gl('/merge_requests', {'source_branch': branch, 'target_branch': b, 'remove_source_branch': True,
                                   'title': f'X3NEW-万圣勋章回收多补扣回 VersionID={ver} → {b}',
                                   'description': f'万圣集市 101352 勋章按 100 钻/个多补，已领补钻邮件的玩家每个勋章扣 75 钻。'
                                                  f'每人按当前钻石余额封顶、不扣成欠账；余额后来又有的下批再扣，直到扣满。本批 {len(rows)} 人（每 3 小时复查自动生成，脚本 KB\\产出-数据分析\\X3_万圣_勋章回收多发_20261026\\debt_loop.py）。'},
               'POST')
        t['branch'], t['mr'] = branch, j['iid']
    log(f'{b}: {"追加到" if reuse else "新建"} !{t["mr"]} ({branch})')


def main():
    if datetime.datetime.now() > END:
        log('超过邮件有效期，停任务'); subprocess.run(['schtasks', '/Change', '/TN', 'ClaudeX3MedalDebtLoop', '/DISABLE']); return
    st = json.load(io.open(STATE, encoding='utf-8'))
    ledger = list(csv.DictReader(io.open(LEDGER, encoding='utf-8-sig')))
    new = query(ledger)
    if not new:
        log(f'无新增（台账 {len(ledger)} 行）'); return
    ver = st['version']
    master_mr = gl(f"/merge_requests/{st['targets']['master']['mr']}")
    if master_mr['state'] == 'merged':
        ver += 1
    stamp = datetime.datetime.now().strftime('%m%d%H%M')
    for b in TARGETS:
        push_target(b, st, new, ver, stamp)
    if DRY:
        log(f'[dry] 新增 {len(new)} 人 / {sum(r["val"] for r in new):,} 钻，VersionID={ver}'); return
    st['version'] = ver
    json.dump(st, io.open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with io.open(LEDGER, 'a', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        for r in new: w.writerow([r['uid'], r['sid'], r['m'], r['val'], ver, stamp])
    total = sum(r['val'] for r in new)
    log(f'新增 {len(new)} 人 / {total:,} 钻 VersionID={ver}')
    mrs = ' '.join(f"!{st['targets'][b]['mr']}" for b in TARGETS)
    toast(f'{len(new)}人追加扣{total:,}钻(新领补钻/余额又有了的再扣，均按余额封顶) v{ver}，MR {mrs} 待合')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        log(f'失败: {e!r}'); toast(f'复查失败: {str(e)[:80]}'); raise
