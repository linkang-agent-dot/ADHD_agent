# -*- coding: utf-8 -*-
"""x3_agent_queue.py —— Claude / Codex / Agy 多 Agent 排队、路径防撞锁与统一监控看板。

参照超哥《多机协作：别让 agent 排队》的看板/租约/三步回收规范，扩展为单机多运行时统一防撞系统：
  - 支持资源：
      * unity            —— 独占锁（自动联动并兼容旧 `x3_unity_lease.py` 的 `共享Unity_20261102.json`）
      * server3080       —— 独占锁（本地 3080 GameServer 启停/热更）
      * main_repo        —— 路径级并发锁（`--paths` 不重叠可并行，重叠或省略 `--paths` 则自动冲突排队）
      * gdconfig:<branch>/kb:<scope>/任意自定义资源名 —— 省略 `--paths` 为独占，带 `--paths` 为路径级防撞
  - 支持 FIFO 排队、心跳保活、超 15m 静默预警、超 6h 挂死三步回收、单文件自刷新 HTML 监控看板。
  - 每条子命令最后一行固定输出 `RESULT: {json}`。
  - 退出码：0=成功/空闲，1=参数或权限错误，2=冲突/被占用/已排队，3=环境或文件锁异常。

约束：主仓只读探测（`git --no-optional-locks`），绝不启停 Unity 或修改业务代码。
"""
import argparse
import datetime as _dt
import hashlib
import html as _html
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tarfile
import time
import urllib.request

DEFAULT_STATE = r'C:\ADHD_agent\KB\方法论\多模型协同\agent_queue_state.json'
DEFAULT_HTML = r'C:\ADHD_agent\KB\方法论\多模型协同\agent_queue_board.html'
DEFAULT_DEMO_SLUG = 'x3-agent-queue-board_20261208'
DEFAULT_DEMO_URL = 'https://demo.tap4fun.com/%s/' % DEFAULT_DEMO_SLUG
LOGIN_GATE_JS = """<script>
(function () {
  var VERIFY = "https://demo.tap4fun.com/demo-auth/verify";
  var LOGIN  = "https://demo.tap4fun.com/demo-auth/login";
  fetch(VERIFY, { credentials: "include" })
    .then(function (r) { return r.json(); })
    .then(function (info) {
      if (!info.loggedIn) {
        window.location.href = LOGIN + "?returnUrl=" + encodeURIComponent(window.location.href);
      }
    })
    .catch(function () {
      window.location.href = LOGIN + "?returnUrl=" + encodeURIComponent(window.location.href);
    });
})();
</script>"""
LEGACY_UNITY_JSON = (
    r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030'
    r'\共享Unity_20261102.json'
)
MAIN_REPO = r'C:\x3-project'
PROJECT_DIR = r'C:\x3-project\client'
BRIDGE_PORTS = (21891, 21892, 21893, 21894, 21895, 21896)
SERVER_3080_PORTS = (3080, 13080, 23080)

FREE_OWNERS = ('', 'leader')
LOCK_WAIT_S = 15
LOCK_STALE_S = 300
HEARTBEAT_WARN_MIN = 15
HANG_HOURS = 6
MAX_HISTORY = 200
MAX_BACKUPS = 15
VALID_RUNTIMES = ('claude', 'codex', 'agy', 'human', 'other')
TOOL = 'x3_agent_queue.py'


# ---------------------------------------------------------------- 基础时间与输出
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
        return '-'
    sec = max(0, int(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return '%dh%02dm' % (h, m)
    if m > 0:
        return '%dm%02ds' % (m, s)
    return '%ds' % s


def emit(ok, code, resource, owner, data, msg=None, exit_now=True):
    res = {
        'ok': ok,
        'code': code,
        'resource': resource,
        'owner': owner,
        'at': iso(),
        'data': data,
    }
    if msg:
        res['msg'] = msg
    print('RESULT: ' + json.dumps(res, ensure_ascii=False, default=str))
    if exit_now:
        sys.exit(code)
    return res


# ---------------------------------------------------------------- 路径归一化与冲突检测
def normalize_paths(raw):
    """解析逗号/分号分隔的路径列表；空或含 '*' 视为全量独占 ['*']。"""
    if not raw:
        return ['*']
    if isinstance(raw, (list, tuple)):
        items = raw
    else:
        items = str(raw).replace(';', ',').split(',')
    cleaned = []
    for item in items:
        p = str(item).strip().replace('\\', '/')
        while p.startswith('./'):
            p = p[2:]
        p = p.strip('/')
        if not p:
            continue
        if p in ('*', '.', 'all', 'ALL'):
            return ['*']
        cleaned.append(p)
    if not cleaned:
        return ['*']
    # 去重保序
    seen = set()
    uniq = []
    for p in cleaned:
        k = p.lower()
        if k not in seen:
            seen.add(k)
            uniq.append(p)
    return uniq


def _path_pair_overlaps(a, b):
    al = a.lower().strip('/')
    bl = b.lower().strip('/')
    if al == '*' or bl == '*' or al == bl:
        return True
    return al.startswith(bl + '/') or bl.startswith(al + '/')


def find_path_overlaps(paths_a, paths_b):
    """返回所有冲突的路径对 [(a, b), ...]。"""
    pa = normalize_paths(paths_a)
    pb = normalize_paths(paths_b)
    hits = []
    for a in pa:
        for b in pb:
            if _path_pair_overlaps(a, b):
                hits.append((a, b))
    return hits


def is_exclusive_resource(resource):
    return resource in ('unity', 'server3080')


def effective_paths(resource, raw_paths):
    if is_exclusive_resource(resource):
        return ['*']
    return normalize_paths(raw_paths)


# ---------------------------------------------------------------- 文件锁与原子读写
class LockBusy(Exception):
    pass


class FileLock:
    """原子 .lock 锁（O_CREAT|O_EXCL），超时 >300s 视为残留锁自动清理。"""

    def __init__(self, path, who):
        self.path = path + '.lock'
        self.who = who
        self.held = False
        self.note = None

    def __enter__(self):
        parent = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(parent, exist_ok=True)
        deadline = time.time() + LOCK_WAIT_S
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                payload = json.dumps({'pid': os.getpid(), 'who': self.who, 'at': iso()}, ensure_ascii=False)
                os.write(fd, payload.encode('utf-8'))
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
                        old = open(self.path, encoding='utf-8', errors='replace').read()[:200]
                        self.note = 'stale lock removed: ' + old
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
                time.sleep(0.3)

    def __exit__(self, *a):
        if self.held:
            try:
                os.remove(self.path)
            except OSError:
                pass


def empty_state():
    return {
        'version': 1,
        'updated_at': iso(),
        'tool': TOOL,
        'active': {},
        'queues': {},
        'history': [],
    }


def load_state(path):
    if not os.path.exists(path):
        return empty_state(), None
    raw = open(path, 'rb').read()
    data = json.loads(raw.decode('utf-8-sig'))
    data.setdefault('version', 1)
    data.setdefault('active', {})
    data.setdefault('queues', {})
    data.setdefault('history', [])
    return data, raw


def _prune_backups(path):
    d = os.path.dirname(os.path.abspath(path))
    prefix = os.path.basename(path) + '.bak_'
    try:
        baks = sorted(f for f in os.listdir(d) if f.startswith(prefix))
        for old in baks[:-MAX_BACKUPS]:
            try:
                os.remove(os.path.join(d, old))
            except OSError:
                pass
    except OSError:
        pass


def save_state(path, data, raw_before):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    if os.path.exists(path) and raw_before is not None:
        cur = open(path, 'rb').read()
        if hashlib.sha256(cur).hexdigest() != hashlib.sha256(raw_before).hexdigest():
            raise RuntimeError('状态文件在读取后被锁外修改，已放弃写入，请重跑')
        bak = '%s.bak_%s' % (path, now().strftime('%Y%m%d_%H%M%S'))
        shutil.copy2(path, bak)
        _prune_backups(path)
    data['updated_at'] = iso()
    if len(data.get('history', [])) > MAX_HISTORY:
        data['history'] = data['history'][-MAX_HISTORY:]
    text = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    tmp = path + '.tmp_%d' % os.getpid()
    with open(tmp, 'wb') as f:
        f.write(text.encode('utf-8'))
    os.replace(tmp, path)
    json.loads(open(path, 'rb').read().decode('utf-8'))


# ---------------------------------------------------------------- 兼容旧 x3_unity_lease.py
def _detect_json_style(text):
    nl = '\r\n' if '\r\n' in text else '\n'
    indent = 1
    lines = text.split(nl)
    if len(lines) > 1:
        ln = lines[1]
        indent = (len(ln) - len(ln.lstrip(' '))) or 1
    return {
        'nl': nl,
        'indent': indent,
        'trailing_nl': text.endswith(nl),
        'ascii': '\\u' in text and not any(ord(c) > 127 for c in text),
    }


def _dump_styled(data, st):
    s = json.dumps(data, ensure_ascii=st['ascii'], indent=st['indent'])
    s = s.replace('\n', st['nl'])
    return s + (st['nl'] if st['trailing_nl'] else '')


def read_legacy_unity(unity_json_path):
    if not unity_json_path or not os.path.exists(unity_json_path):
        return None
    try:
        raw = open(unity_json_path, 'rb').read()
        d = json.loads(raw.decode('utf-8-sig'))
        owner = str(d.get('current_owner') or '').strip()
        free = owner in FREE_OWNERS
        lease = d.get('lease') if isinstance(d.get('lease'), dict) else {}
        since = (
            lease.get('claimed_at')
            if lease.get('who') == owner and lease.get('claimed_at')
            else d.get('at')
        )
        why = lease.get('why') or ''
        if not why:
            for h in reversed(d.get('history') or []):
                if isinstance(h, dict) and str(h.get('to', '')).strip() == owner:
                    why = str(h.get('why') or h.get('note') or '')
                    break
        return {
            'ok': True,
            'path': unity_json_path,
            'owner': owner,
            'state': d.get('state'),
            'free': free,
            'claimed_at': since,
            'last_heartbeat': d.get('owner_last_update') or since,
            'why': why,
            'tool': lease.get('tool') or 'legacy_unity_lease',
        }
    except Exception as e:
        return {'ok': False, 'path': unity_json_path, 'error': repr(e)[:160]}


def sync_legacy_unity_claim(unity_json_path, who, runtime, why):
    """在 unity 资源获取时同步写旧登记文件；若已被他人占用则返回 (False, owner)。"""
    if not unity_json_path or not os.path.exists(unity_json_path):
        return True, None
    with FileLock(unity_json_path, who):
        raw = open(unity_json_path, 'rb').read()
        text = raw.decode('utf-8-sig')
        d = json.loads(text)
        st = _detect_json_style(text)
        o = str(d.get('current_owner') or '').strip()
        if o not in FREE_OWNERS and o != who:
            return False, o
        t = iso()
        d['current_owner'] = who
        d['state'] = '占用'
        d['at'] = t
        d['owner_last_update'] = t
        d['lease'] = {
            'who': who,
            'runtime': runtime,
            'why': why,
            'claimed_at': t,
            'from': o or '(空)',
            'tool': TOOL,
        }
        d.setdefault('history', []).append({
            'at': t,
            'from': o or '(空)',
            'to': who,
            'why': why,
            'action': 'claim',
            'tool': TOOL,
        })
        tmp = unity_json_path + '.tmp_%d' % os.getpid()
        with open(tmp, 'wb') as f:
            f.write(_dump_styled(d, st).encode('utf-8'))
        os.replace(tmp, unity_json_path)
    return True, o


def sync_legacy_unity_release(unity_json_path, who, force=False, reason='', receipt=None):
    """释放 unity 资源时同步归还旧登记文件。"""
    if not unity_json_path or not os.path.exists(unity_json_path):
        return
    with FileLock(unity_json_path, who):
        raw = open(unity_json_path, 'rb').read()
        text = raw.decode('utf-8-sig')
        d = json.loads(text)
        st = _detect_json_style(text)
        o = str(d.get('current_owner') or '').strip()
        if o != who and not force:
            return
        t = iso()
        d['current_owner'] = 'leader'
        d['state'] = '空闲'
        d['at'] = t
        d['owner_last_update'] = t
        if receipt:
            d['receipt'] = receipt
        if isinstance(d.get('lease'), dict):
            d['lease'] = dict(d['lease'], released_at=t, released_by=who)
        h = {
            'at': t,
            'from': o or '(空)',
            'to': 'leader',
            'why': reason or 'release',
            'action': 'reclaim' if force else 'release',
            'tool': TOOL,
        }
        if receipt:
            h['receipt'] = receipt
        d.setdefault('history', []).append(h)
        tmp = unity_json_path + '.tmp_%d' % os.getpid()
        with open(tmp, 'wb') as f:
            f.write(_dump_styled(d, st).encode('utf-8'))
        os.replace(tmp, unity_json_path)


def sync_legacy_unity_heartbeat(unity_json_path, who):
    if not unity_json_path or not os.path.exists(unity_json_path):
        return
    try:
        with FileLock(unity_json_path, who):
            raw = open(unity_json_path, 'rb').read()
            text = raw.decode('utf-8-sig')
            d = json.loads(text)
            st = _detect_json_style(text)
            if str(d.get('current_owner') or '').strip() != who:
                return
            d['owner_last_update'] = iso()
            tmp = unity_json_path + '.tmp_%d' % os.getpid()
            with open(tmp, 'wb') as f:
                f.write(_dump_styled(d, st).encode('utf-8'))
            os.replace(tmp, unity_json_path)
    except Exception:
        pass


# ---------------------------------------------------------------- 只读环境探测
def _run(cmd, timeout=30):
    p = subprocess.run(cmd, capture_output=True, timeout=timeout)
    return (
        p.returncode,
        p.stdout.decode('utf-8', 'replace'),
        p.stderr.decode('utf-8', 'replace'),
    )


def probe_git(repo):
    t = iso()
    if not os.path.isdir(repo):
        return {'at': t, 'ok': False, 'error': 'repo not found'}
    g = ['git', '--no-optional-locks', '-C', repo]
    try:
        rc, out, err = _run(g + ['status', '--porcelain'], timeout=60)
        if rc != 0:
            return {'at': t, 'ok': False, 'error': err.strip()[:160]}
        lines = [x for x in out.splitlines() if x.strip()]
        _, head, _ = _run(g + ['rev-parse', 'HEAD'], timeout=15)
        _, br, _ = _run(g + ['branch', '--show-current'], timeout=15)
        return {
            'at': t,
            'ok': True,
            'branch': br.strip(),
            'head': head.strip()[:12],
            'dirty_rows': len(lines),
        }
    except Exception as e:
        return {'at': t, 'ok': False, 'error': repr(e)[:160]}


def _inv(port, body, timeout=4):
    req = urllib.request.Request(
        'http://127.0.0.1:%d/invoke' % port,
        data=json.dumps(body).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
        method='POST',
    )
    try:
        return json.load(urllib.request.urlopen(req, timeout=timeout))
    except Exception as e:
        return {'ok': False, 'error': repr(e)[:120]}


def _get_bridge_val(port, typ, member):
    r = _inv(port, {'type': typ, 'member': member, 'kind': 'get'})
    return r.get('result') if r.get('ok') else 'unknown'


def probe_bridge():
    t = iso()
    for p in BRIDGE_PORTS:
        t0 = time.time()
        r = _inv(p, {'type': 'UnityEngine.Application', 'member': 'unityVersion', 'kind': 'get'}, timeout=3)
        if r.get('ok'):
            r2 = _inv(p, {'type': 'UnityEditor.EditorApplication', 'member': 'timeSinceStartup', 'kind': 'get'}, timeout=3)
            return {
                'at': t,
                'ok': True,
                'port': p,
                'latency_ms': int((time.time() - t0) * 1000),
                'unity_version': r.get('result'),
                'isPlaying': _get_bridge_val(p, 'UnityEditor.EditorApplication', 'isPlaying'),
                'isCompiling': _get_bridge_val(p, 'UnityEditor.EditorApplication', 'isCompiling'),
                'probe2_ok': bool(r2.get('ok')),
            }
    return {'at': t, 'ok': False, 'port': None, 'isPlaying': 'unknown', 'isCompiling': 'unknown'}


def probe_server3080():
    t = iso()
    open_ports = []
    for p in SERVER_3080_PORTS:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        try:
            if s.connect_ex(('127.0.0.1', p)) == 0:
                open_ports.append(p)
        finally:
            s.close()
    return {'at': t, 'alive': bool(open_ports), 'ports': open_ports}


def probe_disks():
    t = iso()
    out = {}
    for dr in ('C:\\', 'D:\\', 'E:\\'):
        try:
            u = shutil.disk_usage(dr)
            out[dr[0]] = round(u.free / (1024 ** 3), 1)
        except OSError:
            out[dr[0]] = None
    warnings = []
    if out.get('C') is not None and out['C'] < 40:
        warnings.append('C:%.1fG(<40G新WT阈值)' % out['C'])
    for d in ('D', 'E'):
        if out.get(d) is not None and out[d] < 20:
            warnings.append('%s:%.1fG(<20G阈值)' % (d, out[d]))
    return {'at': t, 'free_gib': out, 'warnings': warnings}


# ---------------------------------------------------------------- 合并视图与冲突判定
def merged_active_for(state, resource, unity_json_path):
    """返回指定资源当前有效占用列表（自动合并旧 Unity 登记文件）。"""
    holders = list((state.get('active') or {}).get(resource) or [])
    if resource == 'unity' and unity_json_path:
        leg = read_legacy_unity(unity_json_path)
        if leg and leg.get('ok') and not leg.get('free'):
            owner = leg['owner']
            if not any(h.get('who') == owner for h in holders):
                holders.append({
                    'who': owner,
                    'runtime': _guess_runtime(owner),
                    'paths': ['*'],
                    'why': leg.get('why') or '(旧 x3_unity_lease.py 登记)',
                    'claimed_at': leg.get('claimed_at'),
                    'last_heartbeat': leg.get('last_heartbeat') or leg.get('claimed_at'),
                    'source': 'legacy_unity_lease',
                })
    return holders


def _guess_runtime(who):
    low = str(who or '').lower()
    if 'codex' in low or 'gpt' in low:
        return 'codex'
    if 'agy' in low or 'gemini' in low:
        return 'agy'
    if 'claude' in low or 'linkang' in low:
        return 'claude'
    return 'other'


def detect_blockers(state, resource, who, req_paths, unity_json_path, check_queue=True):
    """检查 (resource, req_paths) 是否被现有占用或排在前面的队列项阻塞。"""
    active_blockers = []
    for h in merged_active_for(state, resource, unity_json_path):
        if h.get('who') == who:
            continue
        ov = find_path_overlaps(req_paths, h.get('paths') or ['*'])
        if ov:
            active_blockers.append({
                'kind': 'active',
                'who': h.get('who'),
                'runtime': h.get('runtime', 'other'),
                'paths': h.get('paths') or ['*'],
                'why': h.get('why', ''),
                'claimed_at': h.get('claimed_at'),
                'overlaps': ov[:6],
                'source': h.get('source', 'queue'),
            })
    queue_blockers = []
    if check_queue:
        q = (state.get('queues') or {}).get(resource) or []
        for idx, item in enumerate(q, 1):
            if item.get('who') == who:
                break  # 只看排在自己前面的项
            ov = find_path_overlaps(req_paths, item.get('paths') or ['*'])
            if ov:
                queue_blockers.append({
                    'kind': 'queue_ahead',
                    'position': idx,
                    'who': item.get('who'),
                    'runtime': item.get('runtime', 'other'),
                    'paths': item.get('paths') or ['*'],
                    'why': item.get('why', ''),
                    'queued_at': item.get('queued_at'),
                    'overlaps': ov[:6],
                })
    return active_blockers, queue_blockers


def find_unblocked_waiters(state, resource, unity_json_path):
    """找出某资源队列中当前已不再受阻、可立即接棒的排队者。"""
    ready = []
    q = (state.get('queues') or {}).get(resource) or []
    for idx, item in enumerate(q, 1):
        ab, qb = detect_blockers(
            state, resource, item.get('who'), item.get('paths') or ['*'], unity_json_path, check_queue=True
        )
        if not ab and not qb:
            ready.append({
                'position': idx,
                'who': item.get('who'),
                'runtime': item.get('runtime', 'other'),
                'paths': item.get('paths') or ['*'],
                'why': item.get('why', ''),
            })
    return ready


def _lease_health(entry, now_dt):
    claimed = parse_time(entry.get('claimed_at'))
    hb = parse_time(entry.get('last_heartbeat')) or claimed
    elapsed = (now_dt - claimed).total_seconds() if claimed else None
    hb_age = (now_dt - hb).total_seconds() if hb else None
    status = 'ok'
    label = '运行正常'
    if elapsed is not None and elapsed > HANG_HOURS * 3600:
        status = 'hang'
        label = '☠ 疑似挂死 (>%dh)' % HANG_HOURS
    elif hb_age is not None and hb_age > HEARTBEAT_WARN_MIN * 60:
        status = 'stale_hb'
        label = '⚠ 超过%dm未心跳' % HEARTBEAT_WARN_MIN
    return {
        'elapsed_s': int(elapsed) if elapsed is not None else None,
        'elapsed_str': fmt_dur(elapsed),
        'hb_age_s': int(hb_age) if hb_age is not None else None,
        'hb_age_str': fmt_dur(hb_age),
        'health': status,
        'health_label': label,
    }


def build_snapshot(state_path, unity_json_path, repo, with_probes=True):
    state, _ = load_state(state_path)
    now_dt = now()
    resources = sorted(
        set(['unity', 'server3080', 'main_repo'])
        | set((state.get('active') or {}).keys())
        | set((state.get('queues') or {}).keys())
    )
    active_rows = []
    queue_rows = []
    for res in resources:
        for h in merged_active_for(state, res, unity_json_path):
            hl = _lease_health(h, now_dt)
            active_rows.append({
                'resource': res,
                'who': h.get('who'),
                'runtime': h.get('runtime', 'other'),
                'paths': h.get('paths') or ['*'],
                'why': h.get('why', ''),
                'note': h.get('note', ''),
                'claimed_at': h.get('claimed_at'),
                'last_heartbeat': h.get('last_heartbeat'),
                'source': h.get('source', 'queue'),
                **hl,
            })
        q = (state.get('queues') or {}).get(res) or []
        for idx, item in enumerate(q, 1):
            qt = parse_time(item.get('queued_at'))
            wait_s = (now_dt - qt).total_seconds() if qt else None
            ab, qb = detect_blockers(
                state, res, item.get('who'), item.get('paths') or ['*'], unity_json_path, check_queue=True
            )
            blocked_by = [b['who'] for b in (ab + qb)]
            queue_rows.append({
                'resource': res,
                'position': idx,
                'who': item.get('who'),
                'runtime': item.get('runtime', 'other'),
                'paths': item.get('paths') or ['*'],
                'why': item.get('why', ''),
                'queued_at': item.get('queued_at'),
                'wait_s': int(wait_s) if wait_s is not None else None,
                'wait_str': fmt_dur(wait_s),
                'ready': not blocked_by,
                'blocked_by': blocked_by,
            })
    probes = {}
    if with_probes:
        probes = {
            'bridge': probe_bridge(),
            'server3080': probe_server3080(),
            'git': probe_git(repo),
            'disk': probe_disks(),
        }
    return {
        'generated_at': iso(now_dt),
        'state_path': state_path,
        'unity_json_path': unity_json_path,
        'active': active_rows,
        'queues': queue_rows,
        'history': list(reversed((state.get('history') or [])[-12:])),
        'probes': probes,
    }


# ---------------------------------------------------------------- HTML 单文件看板 + Demo 在线同步
def render_html(snap, with_login_gate=False):
    esc = _html.escape

    def rt_badge(rt):
        cls = rt if rt in ('claude', 'codex', 'agy') else 'other'
        return '<span class="badge rt-%s">%s</span>' % (cls, esc(rt.upper()))

    def paths_html(paths):
        if not paths or paths == ['*']:
            return '<span class="path-chip excl">全量独占 (*)</span>'
        return ''.join('<span class="path-chip">%s</span>' % esc(p) for p in paths)

    active_trs = []
    for r in snap['active']:
        hcls = {'ok': 'h-ok', 'stale_hb': 'h-warn', 'hang': 'h-bad'}.get(r['health'], 'h-ok')
        src = ' <span class="src-tag">legacy</span>' if r['source'] == 'legacy_unity_lease' else ''
        active_trs.append(
            '<tr>'
            '<td><code>%s</code>%s</td>'
            '<td>%s <b>%s</b></td>'
            '<td>%s</td>'
            '<td>%s</td>'
            '<td>%s</td>'
            '<td><span class="%s">%s</span><div class="sub">心跳 %s 前</div></td>'
            '</tr>'
            % (
                esc(r['resource']), src, rt_badge(r['runtime']), esc(r['who']),
                paths_html(r['paths']), esc(r['why']), esc(r['elapsed_str']),
                hcls, esc(r['health_label']), esc(r['hb_age_str']),
            )
        )
    if not active_trs:
        active_trs.append('<tr><td colspan="6" class="empty">当前全部共享资源空闲，可直接 acquire 开工</td></tr>')

    queue_trs = []
    for q in snap['queues']:
        st_html = (
            '<span class="h-ok">✅ 已轮到，可立即 acquire</span>'
            if q['ready']
            else '<span class="h-warn">等待：%s</span>' % esc(', '.join(q['blocked_by']))
        )
        queue_trs.append(
            '<tr>'
            '<td><code>%s</code> #%d</td>'
            '<td>%s <b>%s</b></td>'
            '<td>%s</td>'
            '<td>%s</td>'
            '<td>%s</td>'
            '<td>%s</td>'
            '</tr>'
            % (
                esc(q['resource']), q['position'], rt_badge(q['runtime']), esc(q['who']),
                paths_html(q['paths']), esc(q['why']), esc(q['wait_str']), st_html,
            )
        )
    if not queue_trs:
        queue_trs.append('<tr><td colspan="6" class="empty">当前排队队列为空</td></tr>')

    hist_trs = []
    for h in snap['history']:
        hist_trs.append(
            '<tr>'
            '<td class="mono">%s</td>'
            '<td><code>%s</code></td>'
            '<td>%s</td>'
            '<td>%s <b>%s</b></td>'
            '<td>%s</td>'
            '</tr>'
            % (
                esc(str(h.get('at', ''))[:19].replace('T', ' ')),
                esc(str(h.get('resource', ''))),
                esc(str(h.get('action', ''))),
                rt_badge(str(h.get('runtime', 'other'))),
                esc(str(h.get('who', ''))),
                esc(str(h.get('why') or h.get('note') or '')),
            )
        )
    if not hist_trs:
        hist_trs.append('<tr><td colspan="5" class="empty">暂无历史记录</td></tr>')

    p = snap.get('probes') or {}
    br = p.get('bridge') or {}
    sv = p.get('server3080') or {}
    gt = p.get('git') or {}
    dk = p.get('disk') or {}
    free_str = ' / '.join('%s:%sG' % (k, v) for k, v in (dk.get('free_gib') or {}).items()) or '-'

    unity_pill = (
        '<span class="pill ok">Unity 桥接 :%s · Play=%s · Compile=%s</span>'
        % (br.get('port'), br.get('isPlaying'), br.get('isCompiling'))
        if br.get('ok')
        else '<span class="pill warn">Unity 桥接离线/忙碌</span>'
    )
    sv_pill = (
        '<span class="pill ok">3080 本机服在线 (%s)</span>' % ','.join(map(str, sv.get('ports') or []))
        if sv.get('alive')
        else '<span class="pill muted">3080 本机服未监听</span>'
    )
    git_pill = (
        '<span class="pill info">主仓 %s @%s · dirty=%s</span>'
        % (esc(str(gt.get('branch', '?'))), esc(str(gt.get('head', '?'))), gt.get('dirty_rows', '?'))
        if gt.get('ok')
        else '<span class="pill muted">主仓未探测</span>'
    )
    disk_cls = 'warn' if dk.get('warnings') else 'ok'
    disk_pill = '<span class="pill %s">磁盘剩余 %s</span>' % (disk_cls, esc(free_str))

    return (r"""<!doctype html>
<html lang="zh-CN">
<head>
""" + (LOGIN_GATE_JS + "\n" if with_login_gate else "") + r"""<meta charset="utf-8">
<meta http-equiv="refresh" content="15">
<title>X3 多 Agent 排队与防撞监控看板</title>
<style>
  :root { --bg:#0d1117; --card:#161b22; --line:#30363d; --fg:#e6edf3; --muted:#8b949e;
          --ok:#3fb950; --warn:#d29922; --bad:#f85149; --accent:#58a6ff; }
  * { box-sizing:border-box; }
  body { margin:0; padding:24px; background:var(--bg); color:var(--fg);
         font:14px/1.55 "Segoe UI","Microsoft YaHei",sans-serif; }
  .wrap { max-width:1240px; margin:0 auto; }
  header { display:flex; justify-content:space-between; align-items:flex-end; gap:16px;
           border-bottom:1px solid var(--line); padding-bottom:14px; margin-bottom:18px; flex-wrap:wrap; }
  h1 { margin:0; font-size:22px; letter-spacing:.3px; }
  .meta { color:var(--muted); font-size:12px; }
  .pills { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:18px; }
  .pill { padding:5px 11px; border-radius:999px; font-size:12px; border:1px solid var(--line); background:var(--card); }
  .pill.ok { border-color:rgba(63,185,80,.45); color:#7ee787; }
  .pill.warn { border-color:rgba(210,153,34,.55); color:#f2cc60; }
  .pill.info { border-color:rgba(88,166,255,.45); color:#79c0ff; }
  .pill.muted { color:var(--muted); }
  .grid { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin-bottom:18px; }
  .kpi { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }
  .kpi .num { font-size:28px; font-weight:700; margin-top:4px; }
  .kpi .lbl { font-size:12px; color:var(--muted); }
  .card { background:var(--card); border:1px solid var(--line); border-radius:10px; margin-bottom:16px; overflow:hidden; }
  .card h2 { margin:0; padding:12px 16px; font-size:15px; border-bottom:1px solid var(--line); background:#1c2128; }
  table { width:100%%; border-collapse:collapse; }
  th, td { text-align:left; padding:10px 14px; border-bottom:1px solid #21262d; vertical-align:top; }
  th { color:var(--muted); font-weight:600; font-size:12px; }
  tr:last-child td { border-bottom:none; }
  code { background:#21262d; padding:2px 6px; border-radius:5px; font-size:12px; color:#79c0ff; }
  .mono { font-family:Consolas,monospace; font-size:12px; color:var(--muted); white-space:nowrap; }
  .empty { text-align:center; color:var(--muted); padding:20px; }
  .badge { display:inline-block; padding:1px 7px; border-radius:5px; font-size:11px; font-weight:700; margin-right:6px; }
  .rt-claude { background:rgba(217,119,6,.22); color:#fbbf24; border:1px solid rgba(251,191,36,.35); }
  .rt-codex  { background:rgba(16,185,129,.22); color:#34d399; border:1px solid rgba(52,211,153,.35); }
  .rt-agy    { background:rgba(99,102,241,.25); color:#a5b4fc; border:1px solid rgba(165,180,252,.4); }
  .rt-other  { background:rgba(139,148,158,.2); color:#c9d1d9; border:1px solid var(--line); }
  .path-chip { display:inline-block; background:#21262d; border:1px solid #30363d; color:#d2a8ff;
               font:12px Consolas,monospace; padding:1px 7px; border-radius:4px; margin:2px 4px 2px 0; }
  .path-chip.excl { color:#ffa657; border-color:rgba(255,166,87,.35); }
  .src-tag { font-size:10px; background:#30363d; color:#8b949e; padding:1px 5px; border-radius:4px; margin-left:4px; }
  .h-ok { color:var(--ok); font-weight:600; }
  .h-warn { color:var(--warn); font-weight:600; }
  .h-bad { color:var(--bad); font-weight:700; }
  .sub { font-size:11px; color:var(--muted); margin-top:2px; }
  .cmdbox { background:#0b0f14; border:1px solid var(--line); border-radius:8px; padding:12px 14px;
            font:12px/1.6 Consolas,monospace; color:#c9d1d9; overflow-x:auto; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>X3 多 Agent 排队与防撞监控看板（Claude · Codex · Agy）</h1>
      <div class="meta">更新时间：%s ｜ 每 15s 自动刷新（运行 <code>x3_agent_queue.py watch</code> 可持续推送最新状态）</div>
    </div>
    <div class="meta">状态真源：<code>%s</code></div>
  </header>

  <div class="pills">%s %s %s %s</div>

  <div class="grid">
    <div class="kpi"><div class="lbl">当前占用锁</div><div class="num">%d</div></div>
    <div class="kpi"><div class="lbl">排队等待中</div><div class="num">%d</div></div>
    <div class="kpi"><div class="lbl">异常/挂死预警</div><div class="num">%d</div></div>
  </div>

  <div class="card">
    <h2>🔒 当前占用（Active Leases）</h2>
    <table>
      <thead><tr><th>资源</th><th>占用方</th><th>锁定路径范围</th><th>任务说明</th><th>已占用</th><th>健康/心跳</th></tr></thead>
      <tbody>%s</tbody>
    </table>
  </div>

  <div class="card">
    <h2>⏳ 排队队列（FIFO Wait Queues）</h2>
    <table>
      <thead><tr><th>资源 / 顺位</th><th>排队方</th><th>申请路径范围</th><th>任务说明</th><th>已等</th><th>状态 / 阻塞方</th></tr></thead>
      <tbody>%s</tbody>
    </table>
  </div>

  <div class="card">
    <h2>📜 最近交接记录（Recent Handoffs）</h2>
    <table>
      <thead><tr><th>时间</th><th>资源</th><th>动作</th><th>执行方</th><th>说明</th></tr></thead>
      <tbody>%s</tbody>
    </table>
  </div>

  <div class="card">
    <h2>⚡ 常用命令速查（Claude / Codex / Agy 通用）</h2>
    <div style="padding:14px">
      <div class="cmdbox"># 1. 开工前先看看板（不撞车）
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py board

# 2. 申请路径级防撞锁（不重叠可并行，重叠自动入队返回 exit 2）
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py acquire --who &lt;会话ID&gt; --runtime &lt;claude|codex|agy&gt; --resource main_repo --paths "client/Assets/Scripts/UI/CollectCard" --why "做什么" --auto-queue

# 3. 申请 Unity / 3080 独占锁（自动联动旧共享 Unity 登记表）
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py acquire --who &lt;会话ID&gt; --runtime &lt;claude|codex|agy&gt; --resource unity --why "实机验收" --auto-queue

# 4. 阻塞等待直到轮到自己自动拿锁 / 收工立刻释放并通知下一位
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py wait --who &lt;会话ID&gt; --runtime &lt;claude|codex|agy&gt; --resource unity --why "实机验收"
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py release --who &lt;会话ID&gt; --resource all --note "已完成"</div>
    </div>
  </div>
</div>
</body>
</html>
""" % (
        esc(snap['generated_at'][:19].replace('T', ' ')),
        esc(snap['state_path']),
        unity_pill, sv_pill, git_pill, disk_pill,
        len(snap['active']),
        len(snap['queues']),
        sum(1 for r in snap['active'] if r['health'] != 'ok'),
        ''.join(active_trs),
        ''.join(queue_trs),
        ''.join(hist_trs),
    ))


def maybe_write_html(html_path, snap):
    if not html_path:
        return
    parent = os.path.dirname(os.path.abspath(html_path))
    os.makedirs(parent, exist_ok=True)
    tmp = html_path + '.tmp_%d' % os.getpid()
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(render_html(snap, with_login_gate=False))
    os.replace(tmp, html_path)


def sync_to_demo(snap, slug=DEFAULT_DEMO_SLUG, timeout=6):
    """将最新看板以单文件 index.html 同步推送到内网 demo.tap4fun.com（失败不阻塞本地锁）。"""
    if not slug:
        return {'ok': False, 'skipped': True}
    home = os.path.expanduser('~')
    token_path = os.path.join(home, '.demo-token')
    pref_path = os.path.join(home, '.demo-deployer-login-pref')
    if not os.path.isfile(token_path):
        return {'ok': False, 'error': 'no ~/.demo-token'}
    try:
        token = open(token_path, encoding='utf-8').read().strip()
        need_login = True
        if os.path.isfile(pref_path):
            pref = open(pref_path, encoding='utf-8').read().strip().lower()
            need_login = (pref != 'no')
        page_bytes = render_html(snap, with_login_gate=need_login).encode('utf-8')
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode='w:gz') as tf:
            ti = tarfile.TarInfo(name='index.html')
            ti.size = len(page_bytes)
            ti.mtime = int(time.time())
            tf.addfile(ti, io.BytesIO(page_bytes))
        tar_bytes = buf.getvalue()

        boundary = '----X3AgentQueueBoundary%d' % int(time.time() * 1000)
        body = (
            ('--%s\r\n'
             'Content-Disposition: form-data; name="archive"; filename="archive.tar.gz"\r\n'
             'Content-Type: application/gzip\r\n\r\n' % boundary).encode('ascii')
            + tar_bytes
            + ('\r\n--%s--\r\n' % boundary).encode('ascii')
        )
        url = 'https://demo.tap4fun.com/upload-folder/Demo-tap4fun/%s?clean=true' % slug
        req = urllib.request.Request(
            url,
            data=body,
            method='POST',
            headers={
                'Authorization': 'Bearer ' + token,
                'X-Deployer-Tool': 'antigravity',
                'X-Deployer-Login': 'yes' if need_login else 'no',
                'Content-Type': 'multipart/form-data; boundary=' + boundary,
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode('utf-8', 'replace')
            return {
                'ok': resp.status == 200,
                'http': resp.status,
                'url': 'https://demo.tap4fun.com/%s/' % slug,
                'login': need_login,
                'resp': raw[:200],
            }
    except Exception as e:
        return {'ok': False, 'error': repr(e)[:160]}


def refresh_boards(state_path, unity_json_path, html_path, demo_slug, with_probes=False, do_demo=True):
    snap = build_snapshot(state_path, unity_json_path, MAIN_REPO, with_probes=with_probes)
    if html_path:
        maybe_write_html(html_path, snap)
    demo_res = None
    if do_demo and demo_slug:
        demo_res = sync_to_demo(snap, slug=demo_slug)
    return snap, demo_res


# ---------------------------------------------------------------- 打印控制台看板
def print_board(snap):
    print('== X3 多 Agent 排队与防撞监控看板  %s' % snap['generated_at'][:19].replace('T', ' '))
    p = snap.get('probes') or {}
    if p:
        br = p.get('bridge') or {}
        sv = p.get('server3080') or {}
        gt = p.get('git') or {}
        dk = p.get('disk') or {}
        if br.get('ok'):
            print('[Unity桥接] :%s (%dms, probe2=%s) Play=%s Compile=%s' % (
                br['port'], br['latency_ms'], br['probe2_ok'], br['isPlaying'], br['isCompiling']))
        else:
            print('[Unity桥接] 不通或正在编译/重载')
        print('[本机3080 ] %s' % (('在线 ports=%s' % sv['ports']) if sv.get('alive') else '未监听'))
        if gt.get('ok'):
            print('[主仓 git ] %s @%s  dirty=%d 条' % (gt['branch'], gt['head'], gt['dirty_rows']))
        if dk:
            free = '  '.join('%s:%sG' % kv for kv in (dk.get('free_gib') or {}).items())
            warn = ('  ⚠ ' + ', '.join(dk['warnings'])) if dk.get('warnings') else ''
            print('[三盘剩余 ] %s%s' % (free, warn))

    print('-- 占用中 (%d) --' % len(snap['active']))
    if not snap['active']:
        print('  (全部空闲)')
    for r in snap['active']:
        ps = '*' if r['paths'] == ['*'] else ','.join(r['paths'])
        src = ' [legacy]' if r['source'] == 'legacy_unity_lease' else ''
        print('  [%s%s] (%s) %s | 范围: %s | 已占 %s | 心跳 %s前 | %s | %s' % (
            r['resource'], src, r['runtime'], r['who'], ps,
            r['elapsed_str'], r['hb_age_str'], r['health_label'], r['why'][:60],
        ))

    print('-- 排队中 (%d) --' % len(snap['queues']))
    if not snap['queues']:
        print('  (队列为空)')
    for q in snap['queues']:
        ps = '*' if q['paths'] == ['*'] else ','.join(q['paths'])
        st = 'READY(可立即拿锁)' if q['ready'] else ('等 ' + ','.join(q['blocked_by']))
        print('  [%s #%d] (%s) %s | 范围: %s | 已等 %s | %s | %s' % (
            q['resource'], q['position'], q['runtime'], q['who'], ps,
            q['wait_str'], st, q['why'][:60],
        ))


# ---------------------------------------------------------------- 子命令实现
def cmd_board(a):
    unity_path = None if a.no_unity_sync else a.unity_json
    snap = build_snapshot(a.state_path, unity_path, a.repo, with_probes=not a.no_probes)
    print_board(snap)
    if a.html:
        maybe_write_html(a.html, snap)
        print('[看板HTML] 已更新: %s' % a.html)
    demo_res = None
    if not a.no_demo_sync and not a.no_unity_sync and a.demo_slug:
        demo_res = sync_to_demo(snap, slug=a.demo_slug)
        if demo_res.get('ok'):
            print('[在线Demo] 已同步: %s' % demo_res['url'])
    code = 2 if (snap['active'] or snap['queues']) else 0
    emit(True, code, 'all', None, {
        'active_count': len(snap['active']),
        'queue_count': len(snap['queues']),
        'active': snap['active'],
        'queues': snap['queues'],
        'probes': snap['probes'],
        'html': a.html,
        'demo': demo_res,
    })


def cmd_check(a):
    unity_path = None if a.no_unity_sync else a.unity_json
    state, _ = load_state(a.state_path)
    req_paths = effective_paths(a.resource, a.paths)
    ab, qb = detect_blockers(state, a.resource, a.who or '', req_paths, unity_path, check_queue=True)
    if not ab and not qb:
        print('CHECK OK: %s 路径 %s 当前无冲突，可直接 acquire' % (a.resource, req_paths))
        emit(True, 0, a.resource, a.who, {'paths': req_paths, 'blockers': []})
    print('CHECK CONFLICT: %s 路径 %s 存在冲突（占用阻塞 %d / 前序排队 %d）' % (
        a.resource, req_paths, len(ab), len(qb)))
    for b in ab + qb:
        print('  - [%s] (%s) %s 范围=%s 重叠=%s (%s)' % (
            b['kind'], b['runtime'], b['who'], b['paths'], b['overlaps'], b['why'][:50]))
    emit(False, 2, a.resource, (ab or qb)[0]['who'], {
        'paths': req_paths, 'active_blockers': ab, 'queue_blockers': qb,
    }, 'conflict detected')


def _do_acquire(state_path, unity_json_path, resource, who, runtime, why, raw_paths, auto_queue, html_path, demo_slug=None):
    req_paths = effective_paths(resource, raw_paths)
    t = iso()
    with FileLock(state_path, who):
        state, raw_before = load_state(state_path)
        ab, qb = detect_blockers(state, resource, who, req_paths, unity_json_path, check_queue=True)
        if ab or qb:
            q_pos = None
            if auto_queue:
                q = state.setdefault('queues', {}).setdefault(resource, [])
                existing = next((i for i, x in enumerate(q) if x.get('who') == who), None)
                entry = {
                    'who': who,
                    'runtime': runtime,
                    'paths': req_paths,
                    'why': why,
                    'queued_at': q[existing]['queued_at'] if existing is not None else t,
                    'last_heartbeat': t,
                }
                if existing is not None:
                    q[existing] = entry
                    q_pos = existing + 1
                else:
                    q.append(entry)
                    q_pos = len(q)
                    state.setdefault('history', []).append({
                        'at': t, 'resource': resource, 'action': 'enqueue',
                        'who': who, 'runtime': runtime, 'paths': req_paths, 'why': why,
                    })
                save_state(state_path, state, raw_before)
            if auto_queue and (html_path or demo_slug):
                refresh_boards(state_path, unity_json_path, html_path, demo_slug, with_probes=False, do_demo=bool(demo_slug))
            return False, 2, {
                'paths': req_paths,
                'queued': bool(auto_queue),
                'queue_position': q_pos,
                'active_blockers': ab,
                'queue_blockers': qb,
            }, '被占用或前序队列冲突'

        # 若是 unity 资源，先同步写旧登记表，防与旧工具撞车
        if resource == 'unity' and unity_json_path:
            ok_leg, leg_owner = sync_legacy_unity_claim(unity_json_path, who, runtime, why)
            if not ok_leg:
                return False, 2, {'legacy_owner': leg_owner}, '旧 Unity 登记表被 %s 占用' % leg_owner

        holders = state.setdefault('active', {}).setdefault(resource, [])
        existing = next((h for h in holders if h.get('who') == who), None)
        if existing:
            existing['paths'] = req_paths
            existing['why'] = why or existing.get('why', '')
            existing['last_heartbeat'] = t
            existing['runtime'] = runtime
            action = 'renew'
        else:
            holders.append({
                'who': who,
                'runtime': runtime,
                'paths': req_paths,
                'why': why,
                'claimed_at': t,
                'last_heartbeat': t,
                'source': 'queue',
            })
            action = 'acquire'

        # 如果原本在排队队列里，拿锁后自动移出队列
        q = (state.get('queues') or {}).get(resource)
        if q:
            state['queues'][resource] = [x for x in q if x.get('who') != who]
            if not state['queues'][resource]:
                del state['queues'][resource]

        state.setdefault('history', []).append({
            'at': t, 'resource': resource, 'action': action,
            'who': who, 'runtime': runtime, 'paths': req_paths, 'why': why,
        })
        save_state(state_path, state, raw_before)

    if html_path or demo_slug:
        refresh_boards(state_path, unity_json_path, html_path, demo_slug, with_probes=False, do_demo=bool(demo_slug))
    return True, 0, {'paths': req_paths, 'action': action}, 'acquired'


def cmd_acquire(a):
    if a.who.strip() in FREE_OWNERS:
        emit(False, 1, a.resource, None, {}, '--who 不能为 leader 或空')
    unity_path = None if a.no_unity_sync else a.unity_json
    demo_slug = None if (a.no_demo_sync or a.no_unity_sync) else a.demo_slug
    try:
        ok, code, data, msg = _do_acquire(
            a.state_path, unity_path, a.resource, a.who.strip(), a.runtime,
            a.why, a.paths, a.auto_queue, a.html, demo_slug=demo_slug,
        )
    except LockBusy as e:
        emit(False, 3, a.resource, None, {'lock_holder': str(e)}, '状态文件锁繁忙')
    except Exception as e:
        emit(False, 3, a.resource, None, {'error': repr(e)[:200]}, '执行异常')

    if ok:
        print('ACQUIRE OK: (%s) %s 拿到 [%s] 锁，范围=%s' % (a.runtime, a.who, a.resource, data['paths']))
        emit(True, 0, a.resource, a.who, data, msg)

    blockers = (data.get('active_blockers') or []) + (data.get('queue_blockers') or [])
    print('ACQUIRE BUSY: [%s] 路径 %s 冲突（%s）' % (
        a.resource, data.get('paths'),
        ('已排第 #%s 位' % data['queue_position']) if data.get('queued') else '未入队，可加 --auto-queue',
    ))
    for b in blockers:
        print('  - [%s] (%s) %s 范围=%s 重叠=%s (%s)' % (
            b['kind'], b['runtime'], b['who'], b['paths'], b['overlaps'], b['why'][:50]))
    owner = blockers[0]['who'] if blockers else data.get('legacy_owner')
    emit(False, code, a.resource, owner, data, msg)


def cmd_wait(a):
    if a.who.strip() in FREE_OWNERS:
        emit(False, 1, a.resource, None, {}, '--who 不能为 leader 或空')
    unity_path = None if a.no_unity_sync else a.unity_json
    demo_slug = None if (a.no_demo_sync or a.no_unity_sync) else a.demo_slug
    deadline = time.time() + a.timeout
    attempt = 0
    while True:
        attempt += 1
        ok, code, data, msg = _do_acquire(
            a.state_path, unity_path, a.resource, a.who.strip(), a.runtime,
            a.why, a.paths, True, a.html, demo_slug=(demo_slug if attempt == 1 else None),
        )
        if ok:
            print('WAIT ACQUIRED: (%s) %s 在第 %d 次轮询拿到 [%s] 锁' % (a.runtime, a.who, attempt, a.resource))
            emit(True, 0, a.resource, a.who, data, 'acquired after wait')
        if time.time() >= deadline:
            print('WAIT TIMEOUT (%ds): 仍在 [%s] 队列第 #%s 位' % (
                a.timeout, a.resource, data.get('queue_position')))
            emit(False, 2, a.resource, None, data, 'wait timeout')
        if attempt == 1 or attempt % 4 == 0:
            print('[%s] 等待 [%s] 队列 #%s，%ds 后复检...' % (
                iso()[11:19], a.resource, data.get('queue_position'), a.poll), flush=True)
        time.sleep(a.poll)


def cmd_heartbeat(a):
    unity_path = None if a.no_unity_sync else a.unity_json
    t = iso()
    updated = []
    with FileLock(a.state_path, a.who):
        state, raw_before = load_state(a.state_path)
        targets = list((state.get('active') or {}).keys()) if a.resource == 'all' else [a.resource]
        for res in targets:
            for h in (state.get('active') or {}).get(res) or []:
                if h.get('who') == a.who:
                    h['last_heartbeat'] = t
                    if a.note:
                        h['note'] = a.note
                    updated.append(('active', res))
            for q in (state.get('queues') or {}).get(res) or []:
                if q.get('who') == a.who:
                    q['last_heartbeat'] = t
                    updated.append(('queue', res))
        if updated:
            save_state(a.state_path, state, raw_before)
    if any(r == 'unity' for _, r in updated) and unity_path:
        sync_legacy_unity_heartbeat(unity_path, a.who)
    if not updated:
        emit(False, 1, a.resource, a.who, {}, '未找到 %s 在 [%s] 的活动锁或队列项' % (a.who, a.resource))
    print('HEARTBEAT OK: %s 已续期 %s' % (a.who, updated))
    emit(True, 0, a.resource, a.who, {'updated': updated})


def cmd_release(a):
    unity_path = None if a.no_unity_sync else a.unity_json
    t = iso()
    released = []
    next_waiters = {}
    with FileLock(a.state_path, a.who):
        state, raw_before = load_state(a.state_path)
        targets = list((state.get('active') or {}).keys()) if a.resource == 'all' else [a.resource]
        for res in targets:
            holders = (state.get('active') or {}).get(res) or []
            kept = []
            for h in holders:
                if h.get('who') == a.who:
                    released.append((res, h))
                    state.setdefault('history', []).append({
                        'at': t, 'resource': res, 'action': 'release',
                        'who': a.who, 'runtime': h.get('runtime', 'other'),
                        'paths': h.get('paths') or ['*'],
                        'why': a.note or 'release', 'receipt': a.receipt,
                    })
                else:
                    kept.append(h)
            if kept:
                state['active'][res] = kept
            elif res in state.get('active', {}):
                del state['active'][res]

        if released:
            save_state(a.state_path, state, raw_before)

        # 同步归还旧 Unity 登记表（即使只在旧表里登记过也允许本人 release）
        if (a.resource in ('unity', 'all')) and unity_path:
            leg = read_legacy_unity(unity_path)
            if leg and leg.get('ok') and leg.get('owner') == a.who:
                sync_legacy_unity_release(unity_path, a.who, force=False, reason=a.note or 'release', receipt=a.receipt)
                if not any(r == 'unity' for r, _ in released):
                    released.append(('unity', {'who': a.who, 'runtime': _guess_runtime(a.who), 'paths': ['*']}))

        # 查出释放后立刻被解阻的排队者
        for res, _ in released:
            ready = find_unblocked_waiters(state, res, unity_path)
            if ready:
                next_waiters[res] = ready

    if not released:
        emit(False, 1, a.resource, a.who, {}, '%s 当前未持有 [%s] 锁' % (a.who, a.resource))

    demo_slug = None if (a.no_demo_sync or a.no_unity_sync) else a.demo_slug
    if a.html or demo_slug:
        refresh_boards(a.state_path, unity_path, a.html, demo_slug, with_probes=False, do_demo=bool(demo_slug))

    print('RELEASE OK: %s 已释放 %s' % (a.who, [r for r, _ in released]))
    for res, waiters in next_waiters.items():
        names = ', '.join('(%s)%s' % (w['runtime'], w['who']) for w in waiters)
        print('  👉 下一棒可接手 [%s]: %s' % (res, names))
    emit(True, 0, a.resource, a.who, {
        'released': [r for r, _ in released],
        'next_in_queue': next_waiters,
    })


def cmd_dequeue(a):
    t = iso()
    removed = []
    with FileLock(a.state_path, a.who):
        state, raw_before = load_state(a.state_path)
        targets = list((state.get('queues') or {}).keys()) if a.resource == 'all' else [a.resource]
        for res in targets:
            q = (state.get('queues') or {}).get(res) or []
            kept = [x for x in q if x.get('who') != a.who]
            if len(kept) != len(q):
                removed.append(res)
                if kept:
                    state['queues'][res] = kept
                else:
                    del state['queues'][res]
                state.setdefault('history', []).append({
                    'at': t, 'resource': res, 'action': 'dequeue',
                    'who': a.who, 'runtime': _guess_runtime(a.who), 'why': 'cancelled',
                })
        if removed:
            save_state(a.state_path, state, raw_before)
    if not removed:
        emit(False, 1, a.resource, a.who, {}, '队列中未找到 %s' % a.who)
    unity_path = None if a.no_unity_sync else a.unity_json
    demo_slug = None if (a.no_demo_sync or a.no_unity_sync) else a.demo_slug
    if a.html or demo_slug:
        refresh_boards(a.state_path, unity_path, a.html, demo_slug, with_probes=False, do_demo=bool(demo_slug))
    print('DEQUEUE OK: %s 已退出队列 %s' % (a.who, removed))
    emit(True, 0, a.resource, a.who, {'removed': removed})


def cmd_reclaim(a):
    """三步挂死回收（仅 leader + --force + --reason）。"""
    if a.who != 'leader' or not a.force or not a.reason:
        emit(False, 1, a.resource, a.who, {}, 'reclaim 必须满足 --who leader --force --reason "..."')
    unity_path = None if a.no_unity_sync else a.unity_json
    t = iso()
    reclaimed = []
    with FileLock(a.state_path, 'leader'):
        state, raw_before = load_state(a.state_path)
        holders = (state.get('active') or {}).get(a.resource) or []
        kept = []
        for h in holders:
            if not a.target or h.get('who') == a.target:
                reclaimed.append(h)
                state.setdefault('history', []).append({
                    'at': t, 'resource': a.resource, 'action': 'reclaim',
                    'who': h.get('who'), 'runtime': h.get('runtime', 'other'),
                    'paths': h.get('paths') or ['*'],
                    'why': 'leader reclaim: ' + a.reason,
                    'claimed_at': h.get('claimed_at'),
                })
            else:
                kept.append(h)
        if kept:
            state['active'][a.resource] = kept
        elif a.resource in state.get('active', {}):
            del state['active'][a.resource]
        if reclaimed:
            save_state(a.state_path, state, raw_before)

        if a.resource == 'unity' and unity_path:
            leg = read_legacy_unity(unity_path)
            if leg and leg.get('ok') and not leg.get('free'):
                if not a.target or leg.get('owner') == a.target:
                    sync_legacy_unity_release(unity_path, 'leader', force=True, reason=a.reason)
                    if not any(h.get('who') == leg.get('owner') for h in reclaimed):
                        reclaimed.append({'who': leg.get('owner'), 'source': 'legacy_unity_lease'})

        ready = find_unblocked_waiters(state, a.resource, unity_path)

    if not reclaimed:
        emit(False, 1, a.resource, 'leader', {}, '未找到可回收的活动租约')
    demo_slug = None if (a.no_demo_sync or a.no_unity_sync) else a.demo_slug
    if a.html or demo_slug:
        refresh_boards(a.state_path, unity_path, a.html, demo_slug, with_probes=False, do_demo=bool(demo_slug))
    print('RECLAIM OK: 已回收 [%s] 租约 %s，原因=%s' % (
        a.resource, [h.get('who') for h in reclaimed], a.reason))
    emit(True, 0, a.resource, 'leader', {
        'reclaimed': [h.get('who') for h in reclaimed],
        'next_in_queue': ready,
    })


def cmd_watch(a):
    unity_path = None if a.no_unity_sync else a.unity_json
    demo_slug = None if (a.no_demo_sync or a.no_unity_sync) else a.demo_slug
    last_sig = None
    print('启动多 Agent 监控（每 %ds 刷新 HTML: %s%s），按 Ctrl+C 停止...' % (
        a.interval, a.html, (' + Demo: https://demo.tap4fun.com/%s/' % demo_slug) if demo_slug else ''), flush=True)
    while True:
        snap = build_snapshot(a.state_path, unity_path, a.repo, with_probes=not a.no_probes)
        maybe_write_html(a.html, snap)
        sig = json.dumps(
            [(r['resource'], r['who'], r['paths'], r['health']) for r in snap['active']]
            + [(q['resource'], q['position'], q['who'], q['ready']) for q in snap['queues']],
            ensure_ascii=False,
        )
        if sig != last_sig:
            if demo_slug:
                sync_to_demo(snap, slug=demo_slug)
            print_board(snap)
            sys.stdout.flush()
            last_sig = sig
        if a.once:
            emit(True, 0, 'all', None, {'html': a.html, 'demo': demo_slug, 'active': len(snap['active']), 'queues': len(snap['queues'])})
        time.sleep(a.interval)


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

    ap = argparse.ArgumentParser(description='Claude / Codex / Agy 多 Agent 排队、路径防撞锁与监控看板')
    ap.add_argument('--state-path', default=DEFAULT_STATE)
    ap.add_argument('--unity-json', default=LEGACY_UNITY_JSON)
    ap.add_argument('--no-unity-sync', action='store_true', help='仅测试用：不同步读写旧共享 Unity JSON')
    ap.add_argument('--repo', default=MAIN_REPO)
    ap.add_argument('--html', default=DEFAULT_HTML, help='HTML 看板输出路径（空字符串禁用）')
    ap.add_argument('--demo-slug', default=DEFAULT_DEMO_SLUG, help='内网 demo.tap4fun.com 同步目录名')
    ap.add_argument('--no-demo-sync', action='store_true', help='禁用自动推送到 demo.tap4fun.com')

    sp = ap.add_subparsers(dest='cmd', required=True)

    p_board = sp.add_parser('board', help='查看当前全部占用、排队与环境状态，并刷新 HTML 看板')
    p_board.add_argument('--no-probes', action='store_true', help='跳过 Unity/git/磁盘探测，秒出结果')

    p_check = sp.add_parser('check', help='只读检测指定资源+路径是否会撞车')
    p_check.add_argument('--resource', required=True)
    p_check.add_argument('--paths', default='')
    p_check.add_argument('--who', default='')

    p_acq = sp.add_parser('acquire', help='原子申请锁；冲突时可选 --auto-queue 自动排队')
    p_acq.add_argument('--who', required=True, help='唯一标识，如 claude_e7 / codex_s1_r3 / agy_art_1')
    p_acq.add_argument('--runtime', choices=VALID_RUNTIMES, required=True)
    p_acq.add_argument('--resource', required=True, help='unity / server3080 / main_repo / gdconfig:<branch> 等')
    p_acq.add_argument('--why', required=True, help='简述任务')
    p_acq.add_argument('--paths', default='', help='逗号分隔相对路径前缀（不重叠可并行；空=全量独占）')
    p_acq.add_argument('--auto-queue', action='store_true', help='冲突时自动进入 FIFO 排队')

    p_wait = sp.add_parser('wait', help='排队并轮询，轮到自己自动拿锁返回 0')
    p_wait.add_argument('--who', required=True)
    p_wait.add_argument('--runtime', choices=VALID_RUNTIMES, required=True)
    p_wait.add_argument('--resource', required=True)
    p_wait.add_argument('--why', required=True)
    p_wait.add_argument('--paths', default='')
    p_wait.add_argument('--timeout', type=int, default=1800)
    p_wait.add_argument('--poll', type=int, default=15)

    p_hb = sp.add_parser('heartbeat', help='长任务续期心跳（防 15m 静默报警）')
    p_hb.add_argument('--who', required=True)
    p_hb.add_argument('--resource', default='all')
    p_hb.add_argument('--note', default='')

    p_rel = sp.add_parser('release', help='收工释放锁，并提示下一棒排队者')
    p_rel.add_argument('--who', required=True)
    p_rel.add_argument('--resource', default='all')
    p_rel.add_argument('--note', default='')
    p_rel.add_argument('--receipt', default=None)

    p_deq = sp.add_parser('dequeue', help='取消自己的排队')
    p_deq.add_argument('--who', required=True)
    p_deq.add_argument('--resource', default='all')

    p_rec = sp.add_parser('reclaim', help='leader 强制三步回收挂死租约')
    p_rec.add_argument('--resource', required=True)
    p_rec.add_argument('--target', default='', help='指定回收哪个 owner（空=该资源全部）')
    p_rec.add_argument('--who', required=True)
    p_rec.add_argument('--force', action='store_true')
    p_rec.add_argument('--reason', required=True)

    p_watch = sp.add_parser('watch', help='持续监控并每 N 秒刷新 HTML 看板')
    p_watch.add_argument('--interval', type=int, default=15)
    p_watch.add_argument('--no-probes', action='store_true')
    p_watch.add_argument('--once', action='store_true')

    # 允许通用参数放在子命令后面
    for sub in sp.choices.values():
        sub.add_argument('--state-path', dest='state_path', default=argparse.SUPPRESS)
        sub.add_argument('--unity-json', dest='unity_json', default=argparse.SUPPRESS)
        sub.add_argument('--no-unity-sync', dest='no_unity_sync', action='store_true', default=argparse.SUPPRESS)
        sub.add_argument('--repo', dest='repo', default=argparse.SUPPRESS)
        sub.add_argument('--html', dest='html', default=argparse.SUPPRESS)
        sub.add_argument('--demo-slug', dest='demo_slug', default=argparse.SUPPRESS)
        sub.add_argument('--no-demo-sync', dest='no_demo_sync', action='store_true', default=argparse.SUPPRESS)

    a = ap.parse_args()
    {
        'board': cmd_board,
        'check': cmd_check,
        'acquire': cmd_acquire,
        'wait': cmd_wait,
        'heartbeat': cmd_heartbeat,
        'release': cmd_release,
        'dequeue': cmd_dequeue,
        'reclaim': cmd_reclaim,
        'watch': cmd_watch,
    }[a.cmd](a)


if __name__ == '__main__':
    main()
