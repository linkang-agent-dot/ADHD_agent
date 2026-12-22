# -*- coding: utf-8 -*-
"""x3_unity_lease.py —— 单机共享 Unity（C:\\x3-project\\client）的看板 + 租约工具。

参照《多机协作：别让 agent 排队》（x3dev）的 status / claim / release 做法，裁成单机版。
归属文件仍是 `共享Unity_20261102.json`，只改 current_owner / state / at / owner_last_update /
lease 五个字段并往 history 追加一条，其余历史字段原样保留（按文件原缩进/换行回写，逐字节兼容）。

子命令：
  status                                   看板（只读）：owner/占用时长/Unity 进程/桥接/Play+编译/主仓 git status/三盘空间
  claim   --who 名字 --why 事由 [--expect-free]   登记：owner 是 leader 或空才写；写前自动备份
  release --who 名字 [--receipt 回执] [--force --reason 原因]   归还：只有 owner 本人；主仓 git status 条数须等于基线

通用参数：--json-path（默认真登记文件）、--baseline（主仓 git status 基线条数，默认 128；12-21 主仓升级后由 58 改）
每条子命令最后一行输出 `RESULT: {json}`（ok/code/owner/evidence）。
退出码：0 成功/空闲；1 失败；2 被占用或需要等待；3 环境异常（桥接不通、锁拿不到、文件被并发改写等）。

约束：主仓只读 git（git --no-optional-locks，不刷新 index）；不启动/不关闭 Unity。
后续可扩展：reclaim（挂死回收三步）、snapshot / verify-restore（统一同步还原）。
"""
import argparse
import datetime as _dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

DEFAULT_JSON = (r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030'
                r'\共享Unity_20261102.json')
MAIN_REPO = r'C:\x3-project'
PROJECT_DIR = r'C:\x3-project\client'
BRIDGE_PORTS = (21891, 21892, 21893, 21894, 21895, 21896)
DEFAULT_BASELINE = 128  # 2026-12-21 主仓升级到 df c9c843af6e6 后重定（旧 58 对应 12-17 前的工作区）；全是 Unity 重导入噪声，见 项目工作台/pipeline/refs/主仓升级_20261221.md
HANG_HOURS = 6
FREE_OWNERS = ('', 'leader')
FREE_STATES = ('', '空闲', 'idle', 'free')
LOCK_WAIT_S = 15
LOCK_STALE_S = 300
TOOL = 'x3_unity_lease.py'


# ---------------------------------------------------------------- 基础
def now():
    return _dt.datetime.now().astimezone()


def iso(t=None):
    return (t or now()).isoformat()


def parse_time(s):
    if not s or not isinstance(s, str):
        return None
    s = s.strip().replace(' ', 'T', 1)
    for cand in (s, s + ':00'):
        try:
            t = _dt.datetime.fromisoformat(cand)
            return t if t.tzinfo else t.astimezone()
        except ValueError:
            continue
    return None


def fmt_dur(sec):
    if sec is None:
        return 'unknown'
    sec = int(sec)
    return '%dh%02dm' % (sec // 3600, sec % 3600 // 60)


def emit(ok, code, owner, evidence, msg=None):
    res = {'ok': ok, 'code': code, 'owner': owner, 'at': iso(), 'evidence': evidence}
    if msg:
        res['msg'] = msg
    print('RESULT: ' + json.dumps(res, ensure_ascii=False, default=str))
    sys.exit(code)


# ---------------------------------------------------------------- 登记文件读写
def detect_style(text):
    nl = '\r\n' if '\r\n' in text else '\n'
    indent = 1
    lines = text.split(nl)
    if len(lines) > 1:
        ln = lines[1]
        indent = (len(ln) - len(ln.lstrip(' '))) or 1
    return {'nl': nl, 'indent': indent, 'trailing_nl': text.endswith(nl),
            'ascii': '\\u' in text and not any(ord(c) > 127 for c in text)}


def dump_styled(data, st):
    s = json.dumps(data, ensure_ascii=st['ascii'], indent=st['indent'])
    s = s.replace('\n', st['nl'])
    return s + (st['nl'] if st['trailing_nl'] else '')


def load_reg(path):
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8-sig')
    data = json.loads(text)
    st = detect_style(text)
    st['roundtrip_exact'] = dump_styled(data, st).encode('utf-8') == raw
    return data, raw, st


class Lock:
    """json 同目录的 <name>.lock，O_CREAT|O_EXCL 原子创建；超过 LOCK_STALE_S 视为残留锁。"""

    def __init__(self, path, who):
        self.path = path + '.lock'
        self.who = who
        self.held = False
        self.note = None

    def __enter__(self):
        deadline = time.time() + LOCK_WAIT_S
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, json.dumps({'pid': os.getpid(), 'who': self.who, 'at': iso()},
                                        ensure_ascii=False).encode('utf-8'))
                os.close(fd)
                self.held = True
                return self
            except FileExistsError:
                try:
                    age = time.time() - os.path.getmtime(self.path)
                except OSError:
                    continue
                if age > LOCK_STALE_S:
                    try:
                        self.note = 'stale lock removed: ' + open(self.path, encoding='utf-8', errors='replace').read()[:200]
                        os.remove(self.path)
                    except OSError:
                        pass
                    continue
                if time.time() > deadline:
                    try:
                        holder = open(self.path, encoding='utf-8', errors='replace').read()[:200]
                    except OSError:
                        holder = '?'
                    raise LockBusy(holder)
                time.sleep(0.5)

    def __exit__(self, *a):
        if self.held:
            try:
                os.remove(self.path)
            except OSError:
                pass


class LockBusy(Exception):
    pass


def write_reg(path, data, st, raw_before):
    """写前：备份 + 复查文件未被锁外写入方改过；写：临时文件 + os.replace 原子替换。"""
    cur = open(path, 'rb').read()
    if hashlib.sha256(cur).hexdigest() != hashlib.sha256(raw_before).hexdigest():
        raise RuntimeError('登记文件在读取后被其他写入方改过（锁外手改），已放弃写入，请重跑')
    bak = '%s.bak_%s' % (path, now().strftime('%Y%m%d_%H%M%S'))
    shutil.copy2(path, bak)
    tmp = path + '.tmp_%d' % os.getpid()
    with open(tmp, 'wb') as f:
        f.write(dump_styled(data, st).encode('utf-8'))
    os.replace(tmp, path)
    json.loads(open(path, 'rb').read().decode('utf-8'))  # 回读校验
    return bak


def owner_of(d):
    o = d.get('current_owner')
    return '' if o is None else str(o).strip()


def is_free(d):
    return owner_of(d) in FREE_OWNERS


def occupied_since(d):
    """当前 owner 的占用起点：lease.claimed_at > history 里最后一条 to==owner > 顶层 at。"""
    o = owner_of(d)
    lease = d.get('lease') if isinstance(d.get('lease'), dict) else None
    if lease and lease.get('who') == o and lease.get('claimed_at'):
        return lease['claimed_at'], 'lease.claimed_at'
    for e in reversed(d.get('history') or []):
        if isinstance(e, dict) and str(e.get('to', '')).strip() == o and e.get('at'):
            return e['at'], 'history[-].at(to==owner)'
    return d.get('at'), 'top.at'


# ---------------------------------------------------------------- 采集
def run(cmd, timeout=60):
    p = subprocess.run(cmd, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout.decode('utf-8', 'replace'), p.stderr.decode('utf-8', 'replace')


def probe_git(repo, baseline):
    t = iso()
    g = ['git', '--no-optional-locks', '-C', repo]
    try:
        rc, out, err = run(g + ['status', '--porcelain'], timeout=180)
        if rc != 0:
            return {'at': t, 'ok': False, 'error': err.strip()[:200]}
        lines = [x for x in out.splitlines() if x.strip()]
        _, head, _ = run(g + ['rev-parse', 'HEAD'])
        _, br, _ = run(g + ['branch', '--show-current'])
        return {'at': t, 'ok': True, 'rows': len(lines), 'baseline': baseline,
                'match_baseline': len(lines) == baseline, 'delta': len(lines) - baseline,
                'head': head.strip()[:12], 'branch': br.strip(),
                'status_sha256': hashlib.sha256(out.encode('utf-8')).hexdigest()[:16]}
    except Exception as e:
        return {'at': t, 'ok': False, 'error': repr(e)[:200]}


def probe_unity_procs():
    t = iso()
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='Unity.exe'\" | "
          "Select-Object ProcessId,ParentProcessId,"
          "@{n='Start';e={$_.CreationDate.ToString('o')}},CommandLine | ConvertTo-Json -Compress")
    try:
        rc, out, err = run(['powershell', '-NoProfile', '-Command', ps], timeout=60)
        out = out.strip()
        items = json.loads(out) if out else []
        if isinstance(items, dict):
            items = [items]
        procs = []
        for it in items:
            cl = it.get('CommandLine') or ''
            low = cl.lower()
            proj = None
            if '-projectpath' in low:
                rest = cl[low.index('-projectpath') + len('-projectpath'):].strip()
                proj = rest[1:].split('"')[0] if rest.startswith('"') else rest.split(' ')[0]
            worker = ('assetimportworker' in low) or ('-batchmode' in low)
            procs.append({'pid': it.get('ProcessId'), 'start': it.get('Start'), 'project': proj,
                          'role': 'worker' if worker else 'editor'})
        editors = [p for p in procs if p['role'] == 'editor']
        on_main = [p for p in editors if p['project'] and
                   os.path.normcase(os.path.normpath(p['project'])) == os.path.normcase(PROJECT_DIR)]
        return {'at': t, 'ok': True, 'editors': editors, 'workers': len(procs) - len(editors),
                'main_project_editor_pids': [p['pid'] for p in on_main]}
    except Exception as e:
        return {'at': t, 'ok': False, 'error': repr(e)[:200]}


def _inv(port, body, timeout=8):
    req = urllib.request.Request('http://127.0.0.1:%d/invoke' % port,
                                 data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'}, method='POST')
    try:
        return json.load(urllib.request.urlopen(req, timeout=timeout))
    except Exception as e:
        return {'ok': False, 'error': {'message': repr(e)[:160]}}


def _get(port, typ, member):
    r = _inv(port, {'type': typ, 'member': member, 'kind': 'get'})
    return r.get('result') if r.get('ok') else 'unknown'


def probe_bridge():
    t = iso()
    tried = {}
    for p in BRIDGE_PORTS:
        t0 = time.time()
        r = _inv(p, {'type': 'UnityEngine.Application', 'member': 'unityVersion', 'kind': 'get'}, timeout=6)
        if r.get('ok'):
            info = {'at': t, 'ok': True, 'port': p, 'latency_ms': int((time.time() - t0) * 1000),
                    'unity_version': r.get('result'),
                    'data_path': _get(p, 'UnityEngine.Application', 'dataPath'),
                    'isPlaying': _get(p, 'UnityEditor.EditorApplication', 'isPlaying'),
                    'isCompiling': _get(p, 'UnityEditor.EditorApplication', 'isCompiling'),
                    'isUpdating': _get(p, 'UnityEditor.EditorApplication', 'isUpdating'),
                    'probe2_at': iso()}
            # 第二次只读探活，防「端口在听但主线程卡死」（Listener 是后台线程）
            r2 = _inv(p, {'type': 'UnityEditor.EditorApplication', 'member': 'timeSinceStartup', 'kind': 'get'})
            info['probe2_ok'] = bool(r2.get('ok'))
            return info
        tried[p] = (r.get('error') or {}).get('message', '')[:60]
    return {'at': t, 'ok': False, 'port': None, 'isPlaying': 'unknown', 'isCompiling': 'unknown',
            'error': 'ports 21891-21896 no answer', 'tried': tried}


def probe_disks():
    t = iso()
    out = {}
    for dr in ('C:\\', 'D:\\', 'E:\\'):
        try:
            u = shutil.disk_usage(dr)
            out[dr[0]] = round(u.free / 1024 ** 3, 1)
        except OSError:
            out[dr[0]] = None
    return {'at': t, 'free_gib': out, 'low_lt_5gib': [k for k, v in out.items() if v is not None and v < 5]}


# ---------------------------------------------------------------- 子命令
def cmd_status(a):
    ev = {'json_path': a.json_path}
    try:
        d, raw, st = load_reg(a.json_path)
        reg_at = iso()
        o = owner_of(d)
        since, src = occupied_since(d)
        ts = parse_time(since)
        dur = (now() - ts).total_seconds() if (ts and not is_free(d)) else None
        ev['registry'] = {'at': reg_at, 'current_owner': o, 'state': d.get('state'), 'top_at': d.get('at'),
                          'free': is_free(d), 'occupied_since': since, 'since_source': src,
                          'occupied_for': fmt_dur(dur) if dur is not None else None,
                          'suspected_hang': bool(dur and dur > HANG_HOURS * 3600),
                          'history_len': len(d.get('history') or []),
                          'last_history': (d.get('history') or [{}])[-1],
                          'format_roundtrip_exact': st['roundtrip_exact']}
    except Exception as e:
        ev['registry'] = {'at': iso(), 'error': repr(e)[:200]}
    ev['unity'] = probe_unity_procs()
    ev['bridge'] = probe_bridge()
    ev['git'] = probe_git(a.repo, a.baseline)
    ev['disk'] = probe_disks()

    r, u, b, g, k = ev['registry'], ev['unity'], ev['bridge'], ev['git'], ev['disk']
    print('== 共享 Unity 看板  %s' % iso())
    if 'error' in r:
        print('[登记] 读取失败: %s' % r['error'])
    else:
        flag = '  ☠疑似挂死(>%dh)' % HANG_HOURS if r['suspected_hang'] else ''
        print('[登记 %s] owner=%s state=%s %s%s' % (
            r['at'][11:19], r['current_owner'] or '(空)', r['state'],
            '空闲' if r['free'] else '占用 %s (起点 %s, 取自 %s)' % (r['occupied_for'], r['occupied_since'], r['since_source']),
            flag))
        lh = r['last_history'] or {}
        print('        最近一条 history: %s %s→%s %s' % (lh.get('at', ''), lh.get('from', ''), lh.get('to', ''),
                                                    str(lh.get('why') or lh.get('action') or lh.get('note') or '')[:80]))
    if u.get('ok'):
        print('[进程 %s] Unity 编辑器 %d 个, worker %d 个' % (u['at'][11:19], len(u['editors']), u['workers']))
        for p in u['editors']:
            print('        PID %s 启动 %s 工程 %s' % (p['pid'], p['start'], p['project']))
    else:
        print('[进程] 采集失败: %s' % u.get('error'))
    if b.get('ok'):
        print('[桥接 %s] 端口 %s %dms 二次探活=%s  Unity %s  dataPath=%s' % (
            b['at'][11:19], b['port'], b['latency_ms'], b['probe2_ok'], b['unity_version'], b['data_path']))
        print('        isPlaying=%s isCompiling=%s isUpdating=%s' % (b['isPlaying'], b['isCompiling'], b['isUpdating']))
    else:
        print('[桥接 %s] 不通: %s  isPlaying=unknown isCompiling=unknown' % (b['at'][11:19], b.get('error')))
    if g.get('ok'):
        print('[主仓 %s] %s @%s  git status %d 条 / 基线 %d  %s' % (
            g['at'][11:19], g['branch'], g['head'], g['rows'], g['baseline'],
            '一致' if g['match_baseline'] else '差 %+d' % g['delta']))
    else:
        print('[主仓] git 失败: %s' % g.get('error'))
    print('[磁盘 %s] 剩余 GiB  %s%s' % (k['at'][11:19], '  '.join('%s:%s' % kv for kv in k['free_gib'].items()),
                                    ('  ⚠低于5G: ' + ','.join(k['low_lt_5gib'])) if k['low_lt_5gib'] else ''))

    env_bad = (not b.get('ok')) or (not u.get('ok')) or (not g.get('ok')) or ('error' in r) \
        or not u.get('main_project_editor_pids') or (b.get('ok') and not b.get('probe2_ok'))
    if env_bad:
        code, ok, msg = 3, False, 'environment anomaly (bridge/unity/git/registry)'
    elif not r['free']:
        code, ok, msg = 2, True, 'occupied' + (' (suspected hang)' if r['suspected_hang'] else '')
    else:
        code, ok, msg = 0, True, 'free'
    summary = {'json_path': a.json_path,
               'owner_state': r.get('state'), 'free': r.get('free'), 'occupied_for': r.get('occupied_for'),
               'suspected_hang': r.get('suspected_hang'),
               'unity_pids': u.get('main_project_editor_pids'),
               'bridge_port': b.get('port'), 'isPlaying': b.get('isPlaying'), 'isCompiling': b.get('isCompiling'),
               'git_rows': g.get('rows'), 'baseline': a.baseline, 'git_match': g.get('match_baseline'),
               'head': g.get('head'), 'branch': g.get('branch'),
               'disk_free_gib': k['free_gib'], 'disk_low_lt_5gib': k['low_lt_5gib'], 'collected': {x: ev[x].get('at') for x in
                                                             ('registry', 'unity', 'bridge', 'git', 'disk')}}
    emit(ok, code, r.get('current_owner'), summary, msg)


def cmd_claim(a):
    ev = {'json_path': a.json_path, 'who': a.who}
    if a.who.strip() in FREE_OWNERS:
        emit(False, 1, None, ev, '--who 不能是 leader/空；leader 收回请用 release')
    if a.expect_free:
        b = probe_bridge()
        ev['bridge'] = {k: b.get(k) for k in ('at', 'ok', 'port', 'isPlaying', 'isCompiling')}
        if not b.get('ok'):
            emit(False, 3, None, ev, '--expect-free: 桥接不通')
        if b.get('isPlaying') is True or b.get('isCompiling') is True:
            emit(False, 2, None, ev, '--expect-free: Unity 在 Play 或编译中')
    try:
        with Lock(a.json_path, a.who) as lk:
            if lk.note:
                ev['lock_note'] = lk.note
            d, raw, st = load_reg(a.json_path)  # 锁内先读
            o = owner_of(d)
            ev['read_owner'] = o
            ev['read_state'] = d.get('state')
            if o == a.who:
                emit(True, 0, o, ev, 'already owner, nothing written')
            if not is_free(d):
                since, _ = occupied_since(d)
                ev['occupied_since'] = since
                emit(False, 2, o, ev, '被占用：current_owner=%s，未写入' % o)
            if a.expect_free and str(d.get('state') or '').strip() not in FREE_STATES:
                emit(False, 2, o, ev, '--expect-free: owner 是 %s 但 state=%s，未写入' % (o or '(空)', d.get('state')))
            t = iso()
            d['current_owner'] = a.who
            d['state'] = '占用'
            d['at'] = t
            d['owner_last_update'] = t
            d['lease'] = {'who': a.who, 'why': a.why, 'claimed_at': t, 'from': o or '(空)', 'tool': TOOL}
            d.setdefault('history', []).append({'at': t, 'from': o or '(空)', 'to': a.who, 'why': a.why,
                                                'action': 'claim', 'tool': TOOL})
            ev['backup'] = write_reg(a.json_path, d, st, raw)
            ev['roundtrip_exact_before'] = st['roundtrip_exact']
    except LockBusy as e:
        emit(False, 3, None, ev, '拿不到锁（%s）' % e)
    except Exception as e:
        emit(False, 3, None, ev, repr(e)[:200])
    print('claim ok: %s 占用共享 Unity（原 owner=%s），备份 %s' % (a.who, ev['read_owner'] or '(空)', ev['backup']))
    emit(True, 0, a.who, ev)


def cmd_release(a):
    ev = {'json_path': a.json_path, 'who': a.who, 'receipt': a.receipt}
    if a.force and (a.who != 'leader' or not a.reason):
        emit(False, 1, None, ev, '--force 只允许 --who leader 且必须带 --reason')
    if a.receipt and not os.path.exists(a.receipt):
        emit(False, 1, None, ev, '回执路径不存在: %s' % a.receipt)
    g = probe_git(a.repo, a.baseline)
    ev['git'] = g
    try:
        with Lock(a.json_path, a.who) as lk:
            if lk.note:
                ev['lock_note'] = lk.note
            d, raw, st = load_reg(a.json_path)
            o = owner_of(d)
            ev['read_owner'] = o
            if o != a.who and not a.force:
                emit(False, 1, o, ev, '只有当前 owner 本人能还：current_owner=%s' % (o or '(空)'))
            if not g.get('ok'):
                if not a.force:
                    emit(False, 3, o, ev, '主仓 git status 采集失败')
            elif not g['match_baseline'] and not a.force:
                emit(False, 1, o, ev, '主仓 git status %d 条 ≠ 基线 %d（差 %+d），拒绝归还；先还原或由 leader --force'
                     % (g['rows'], a.baseline, g['delta']))
            t = iso()
            d['current_owner'] = 'leader'
            d['state'] = '空闲'
            d['at'] = t
            d['owner_last_update'] = t
            if a.receipt:
                d['receipt'] = a.receipt
            if isinstance(d.get('lease'), dict):
                d['lease'] = dict(d['lease'], released_at=t, released_by=a.who)
            h = {'at': t, 'from': o or '(空)', 'to': 'leader', 'why': a.reason or 'release',
                 'action': 'force_release' if a.force else 'release', 'tool': TOOL,
                 'git_status_rows': g.get('rows'), 'baseline': a.baseline, 'head': g.get('head')}
            if a.receipt:
                h['receipt'] = a.receipt
            d.setdefault('history', []).append(h)
            ev['backup'] = write_reg(a.json_path, d, st, raw)
    except LockBusy as e:
        emit(False, 3, None, ev, '拿不到锁（%s）' % e)
    except SystemExit:
        raise
    except Exception as e:
        emit(False, 3, None, ev, repr(e)[:200])
    print('release ok: %s → leader，git status %s/%s，备份 %s' % (ev['read_owner'], g.get('rows'), a.baseline, ev['backup']))
    emit(True, 0, 'leader', ev)


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    ap = argparse.ArgumentParser(description='单机共享 Unity 看板 + 租约')
    ap.add_argument('--json-path', default=DEFAULT_JSON)
    ap.add_argument('--baseline', type=int, default=DEFAULT_BASELINE, help='主仓 git status 基线条数')
    ap.add_argument('--repo', default=MAIN_REPO)
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('status')
    c = sp.add_parser('claim')
    c.add_argument('--who', required=True)
    c.add_argument('--why', required=True)
    c.add_argument('--expect-free', action='store_true', help='另要求 state 为空闲且 Unity 不在 Play/编译')
    r = sp.add_parser('release')
    r.add_argument('--who', required=True)
    r.add_argument('--receipt')
    r.add_argument('--force', action='store_true', help='只限 --who leader，必须 --reason')
    r.add_argument('--reason')
    # 通用参数也允许写在子命令后面
    for p in (sp.choices['status'], c, r):
        p.add_argument('--json-path', dest='json_path', default=argparse.SUPPRESS)
        p.add_argument('--baseline', type=int, default=argparse.SUPPRESS)
        p.add_argument('--repo', default=argparse.SUPPRESS)
    a = ap.parse_args()
    {'status': cmd_status, 'claim': cmd_claim, 'release': cmd_release}[a.cmd](a)


if __name__ == '__main__':
    main()
