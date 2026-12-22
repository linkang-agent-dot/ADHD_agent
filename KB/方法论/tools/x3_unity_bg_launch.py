# -*- coding: utf-8 -*-
"""x3_unity_bg_launch.py —— 后台无焦点 + 脱离 Job Object 的共享 Unity 启动器。

解决两大痛点：
  1. 零弹窗、不抢桌面焦点：启动参数使用 Win32_ProcessStartup.ShowWindow = 7 (SW_SHOWMINNOACTIVE)，
     启动后轮询保持最小化一律用 ShowWindowAsync(hwnd, 7)，绝不调用 SetForegroundWindow。
  2. 脱离 agent 的 Job Object（如 agy run_command 的 KILL_ON_JOB_CLOSE）：通过 WMI
     Win32_Process.Create（由系统 WmiPrvSE.exe 托管拉起）创建进程，调用命令退出后
     Unity 依然稳定存活，不会被连坐杀掉。

子命令：
  status   只读状态检查：Unity 进程/父进程、窗口状态、21891/6401 端口监听、租约 owner（不修改任何状态）
  launch   租约门禁 → 防双开门禁 → WMI 无焦点脱离 Job 启动 → 轮询最小化 + 等待桥接就绪并二次探活
  minimize 把现存 Unity.exe 编辑器窗口以 SW_SHOWMINNOACTIVE(7) 静默最小化（不抢焦点）

最后一行统一输出 `RESULT: {json}`（含 ok/code/pid/bridge_21891/bridge_6401/detached_via/owner/at/evidence/msg）。
退出码：
  0  成功（launch 复用现存 Unity / dry-run 通过 / 新启动就绪；status / minimize 成功）
  1  参数错误 / 目标进程不存在 / 启动后进程提前退出
  2  租约拦截（非当前 owner，或空闲时非 leader 未先 claim）
  3  环境异常（找不到 Unity.exe、租约文件不可读、WMI 拉起失败、桥接等待超时）

约束：
  - 租约文件（共享Unity_20261102.json）严格只读，改归属一律走 x3_unity_lease.py。
  - 默认 status 与 --dry-run 仅做被动端口监听检测，不向 21891/6401 发任何写操作。
"""
import argparse
import ctypes
import ctypes.wintypes as wt
import datetime as _dt
import glob
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request

DEFAULT_JSON = (
    r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030'
    r'\共享Unity_20261102.json'
)
DEFAULT_PROJECT = r'C:\x3-project\client'
PREFERRED_UNITY_VERSION = '2022.3.61f1c1'
BRIDGE_PORT_DEBUGUTILS = 21891
BRIDGE_PORT_COPLAY = 6401
FREE_OWNERS = ('', 'leader')
SW_SHOWMINNOACTIVE = 7
TOOL = 'x3_unity_bg_launch.py'

WMI_RETURN_CODES = {
    0: 'Successful completion',
    2: 'Access denied',
    3: 'Insufficient privilege',
    8: 'Unknown failure',
    9: 'Path not found',
    21: 'Invalid parameter',
}


# ---------------------------------------------------------------- 基础工具
def now():
    return _dt.datetime.now().astimezone()


def iso(t=None):
    return (t or now()).isoformat()


def norm_path(p):
    return os.path.normcase(os.path.normpath(os.path.abspath(p)))


def emit(ok, code, pid=None, bridge_21891=False, bridge_6401=False,
         detached_via=None, owner=None, evidence=None, msg=None, cmd=None):
    res = {
        'ok': bool(ok),
        'code': int(code),
        'pid': pid,
        'bridge_21891': bool(bridge_21891),
        'bridge_6401': bool(bridge_6401),
        'detached_via': detached_via,
        'owner': owner,
        'at': iso(),
        'evidence': evidence or {},
    }
    if cmd:
        res['cmd'] = cmd
    if msg:
        res['msg'] = msg
    print('RESULT: ' + json.dumps(res, ensure_ascii=False, default=str))
    sys.exit(int(code))


def run_ps(script, timeout=60, env_extra=None):
    env = os.environ.copy()
    if env_extra:
        for k, v in env_extra.items():
            if v is None:
                env.pop(k, None)
            else:
                env[k] = str(v)
    p = subprocess.run(
        ['powershell', '-NoProfile', '-NonInteractive', '-Command', script],
        capture_output=True,
        timeout=timeout,
        env=env,
    )
    return (
        p.returncode,
        p.stdout.decode('utf-8', 'replace'),
        p.stderr.decode('utf-8', 'replace'),
    )


# ---------------------------------------------------------------- 租约只读检查
def owner_of(data):
    o = data.get('current_owner')
    return '' if o is None else str(o).strip()


def load_lease(json_path):
    t = iso()
    try:
        with open(json_path, 'rb') as f:
            raw = f.read()
        data = json.loads(raw.decode('utf-8-sig'))
        o = owner_of(data)
        return {
            'at': t,
            'ok': True,
            'json_path': json_path,
            'current_owner': o,
            'state': data.get('state'),
            'top_at': data.get('at'),
            'free': o in FREE_OWNERS,
            'lease': data.get('lease') if isinstance(data.get('lease'), dict) else None,
        }
    except Exception as e:
        return {
            'at': t,
            'ok': False,
            'json_path': json_path,
            'current_owner': None,
            'free': False,
            'error': repr(e)[:200],
        }


def check_lease_gate(json_path, who):
    who_clean = (who or '').strip()
    if not who_clean:
        return False, 1, None, '--who 不能为空'
    info = load_lease(json_path)
    if not info.get('ok'):
        return False, 3, info, '无法读取租约文件 %s: %s' % (json_path, info.get('error'))
    cur = info['current_owner']
    free = info['free']
    if cur == who_clean:
        return True, 0, info, 'lease matched (current_owner == %s)' % who_clean
    if who_clean == 'leader' and free:
        return True, 0, info, 'lease free and --who=leader allowed (current_owner=%s)' % (cur or '(空)')
    if free:
        return (
            False,
            2,
            info,
            '租约当前空闲(current_owner=%s)，拒绝直接启动；请先用 x3_unity_lease.py claim --who "%s" 登记'
            % (cur or '(空)', who_clean),
        )
    return (
        False,
        2,
        info,
        '租约被占用：current_owner=%s ≠ --who %s，拒绝启动共享 Unity'
        % (cur, who_clean),
    )


# ---------------------------------------------------------------- 进程与端口探测（只读被动）
def _extract_project_path(cmdline):
    if not cmdline:
        return None
    low = cmdline.lower()
    marker = '-projectpath'
    if marker not in low:
        return None
    rest = cmdline[low.index(marker) + len(marker):].strip()
    if not rest:
        return None
    if rest.startswith('"'):
        end = rest.find('"', 1)
        return rest[1:end] if end > 1 else rest[1:]
    return rest.split()[0]


def probe_unity_procs(target_project=None):
    t = iso()
    ps = (
        "$all = Get-CimInstance Win32_Process | Select-Object ProcessId,Name;"
        "$pmap = @{}; foreach ($x in $all) { $pmap[[int]$x.ProcessId] = $x.Name };"
        "$u = Get-CimInstance Win32_Process -Filter \"Name='Unity.exe'\" | ForEach-Object {"
        "  [PSCustomObject]@{"
        "    ProcessId = [int]$_.ProcessId;"
        "    ParentProcessId = [int]$_.ParentProcessId;"
        "    ParentName = $pmap[[int]$_.ParentProcessId];"
        "    SessionId = [int]$_.SessionId;"
        "    ExecutablePath = $_.ExecutablePath;"
        "    Start = if ($_.CreationDate) { $_.CreationDate.ToString('o') } else { $null };"
        "    CommandLine = $_.CommandLine"
        "  }"
        "};"
        "if ($u) { @($u) | ConvertTo-Json -Compress -Depth 3 } else { '[]' }"
    )
    try:
        rc, out, err = run_ps(ps, timeout=60)
        if rc != 0:
            return {'at': t, 'ok': False, 'error': (err or out).strip()[:200]}
        out = out.strip()
        items = json.loads(out) if out else []
        if isinstance(items, dict):
            items = [items]
        procs = []
        for it in items:
            cl = it.get('CommandLine') or ''
            low = cl.lower()
            proj = _extract_project_path(cl)
            worker = ('assetimportworker' in low) or ('-batchmode' in low)
            procs.append({
                'pid': it.get('ProcessId'),
                'parent_pid': it.get('ParentProcessId'),
                'parent_name': it.get('ParentName'),
                'session_id': it.get('SessionId'),
                'exe': it.get('ExecutablePath'),
                'start': it.get('Start'),
                'project': proj,
                'role': 'worker' if worker else 'editor',
                'cmdline': cl,
            })
        editors = [p for p in procs if p['role'] == 'editor']
        matching = []
        if target_project:
            want = norm_path(target_project)
            for p in editors:
                if p['project'] and norm_path(p['project']) == want:
                    matching.append(p)
        return {
            'at': t,
            'ok': True,
            'editors': editors,
            'workers': len(procs) - len(editors),
            'matching_editors': matching,
            'matching_pids': [p['pid'] for p in matching],
        }
    except Exception as e:
        return {'at': t, 'ok': False, 'error': repr(e)[:200]}


def probe_process_by_pid(pid):
    ps = (
        "$p = Get-CimInstance Win32_Process -Filter \"ProcessId=%d\";"
        "if (-not $p) { '{\"alive\":false}'; exit 0 };"
        "$par = Get-CimInstance Win32_Process -Filter \"ProcessId=$($p.ParentProcessId)\";"
        "[PSCustomObject]@{"
        "  alive = $true;"
        "  pid = [int]$p.ProcessId;"
        "  name = $p.Name;"
        "  session_id = [int]$p.SessionId;"
        "  parent_pid = [int]$p.ParentProcessId;"
        "  parent_name = if ($par) { $par.Name } else { $null };"
        "  exe = $p.ExecutablePath;"
        "  start = if ($p.CreationDate) { $p.CreationDate.ToString('o') } else { $null };"
        "  cmdline = $p.CommandLine"
        "} | ConvertTo-Json -Compress"
    ) % int(pid)
    try:
        rc, out, err = run_ps(ps, timeout=30)
        if rc != 0:
            return {'alive': False, 'error': (err or out).strip()[:160]}
        return json.loads(out.strip())
    except Exception as e:
        return {'alive': False, 'error': repr(e)[:160]}


def probe_listening_ports(ports=(BRIDGE_PORT_DEBUGUTILS, BRIDGE_PORT_COPLAY)):
    """被动查询本机 TCP LISTEN 端口及所属 PID，绝不向目标端口发包。"""
    t = iso()
    port_list = ','.join(str(int(p)) for p in ports)
    result = {
        int(p): {'listening': False, 'owning_pid': None, 'local_address': None}
        for p in ports
    }
    ps = (
        "$c = Get-NetTCPConnection -LocalPort %s -State Listen -ErrorAction SilentlyContinue | "
        "Select-Object LocalAddress,LocalPort,OwningProcess;"
        "if ($c) { @($c) | ConvertTo-Json -Compress } else { '[]' }"
    ) % port_list
    try:
        rc, out, _ = run_ps(ps, timeout=30)
        if rc == 0 and out.strip():
            items = json.loads(out.strip())
            if isinstance(items, dict):
                items = [items]
            for it in items:
                lp = int(it.get('LocalPort', 0))
                if lp in result:
                    result[lp] = {
                        'listening': True,
                        'owning_pid': int(it.get('OwningProcess', 0)) or None,
                        'local_address': it.get('LocalAddress'),
                    }
            return {'at': t, 'ok': True, 'method': 'Get-NetTCPConnection', 'ports': result}
    except Exception:
        pass

    # Fallback: netstat -ano -p TCP
    try:
        p = subprocess.run(['netstat', '-ano', '-p', 'TCP'], capture_output=True, timeout=20)
        text = p.stdout.decode('utf-8', 'replace')
        for line in text.splitlines():
            parts = line.split()
            if len(parts) >= 5 and parts[0].upper() == 'TCP' and parts[3].upper() == 'LISTENING':
                local = parts[1]
                if ':' in local:
                    addr, port_s = local.rsplit(':', 1)
                    if port_s.isdigit() and int(port_s) in result:
                        lp = int(port_s)
                        result[lp] = {
                            'listening': True,
                            'owning_pid': int(parts[4]) if parts[4].isdigit() else None,
                            'local_address': addr,
                        }
        return {'at': t, 'ok': True, 'method': 'netstat', 'ports': result}
    except Exception as e:
        return {'at': t, 'ok': False, 'error': repr(e)[:160], 'ports': result}


# ---------------------------------------------------------------- Win32 窗口查询与静默最小化
def _get_user32():
    u32 = ctypes.WinDLL('user32', use_last_error=True)
    wnd_enum_proc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    u32.EnumWindows.argtypes = [wnd_enum_proc, wt.LPARAM]
    u32.EnumWindows.restype = wt.BOOL
    u32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
    u32.GetWindowThreadProcessId.restype = wt.DWORD
    u32.GetWindowTextW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
    u32.GetWindowTextW.restype = ctypes.c_int
    u32.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
    u32.GetClassNameW.restype = ctypes.c_int
    u32.IsWindowVisible.argtypes = [wt.HWND]
    u32.IsWindowVisible.restype = wt.BOOL
    u32.IsIconic.argtypes = [wt.HWND]
    u32.IsIconic.restype = wt.BOOL
    u32.ShowWindowAsync.argtypes = [wt.HWND, ctypes.c_int]
    u32.ShowWindowAsync.restype = wt.BOOL
    u32.GetForegroundWindow.argtypes = []
    u32.GetForegroundWindow.restype = wt.HWND
    return u32, wnd_enum_proc


def probe_windows_for_pids(pids):
    """只读枚举指定 PID 的顶层窗口状态（不修改任何窗口）。"""
    t = iso()
    pid_set = {int(x) for x in (pids or []) if x}
    u32, wnd_enum_proc = _get_user32()
    fg = u32.GetForegroundWindow()
    total_desktop_windows = 0
    matched = []

    def _cb(hwnd, _lparam):
        nonlocal total_desktop_windows
        total_desktop_windows += 1
        wpid = wt.DWORD()
        u32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
        if wpid.value in pid_set:
            tbuf = ctypes.create_unicode_buffer(256)
            cbuf = ctypes.create_unicode_buffer(128)
            u32.GetWindowTextW(hwnd, tbuf, 256)
            u32.GetClassNameW(hwnd, cbuf, 128)
            vis = bool(u32.IsWindowVisible(hwnd))
            ico = bool(u32.IsIconic(hwnd))
            matched.append({
                'hwnd': int(hwnd),
                'pid': int(wpid.value),
                'class_name': cbuf.value,
                'title': tbuf.value,
                'visible': vis,
                'minimized': ico,
                'is_foreground': bool(fg and int(hwnd) == int(fg)),
            })
        return True

    cb = wnd_enum_proc(_cb)
    u32.EnumWindows(cb, 0)
    visible_wins = [w for w in matched if w['visible']]
    return {
        'at': t,
        'desktop_total_windows': total_desktop_windows,
        'window_station_restricted': total_desktop_windows == 0,
        'windows': visible_wins,
        'all_windows_count': len(matched),
    }


def minimize_pid_windows(pids):
    """对目标 PID 所有可见且未最小化的顶层窗口异步发送 SW_SHOWMINNOACTIVE(7)，绝不抢焦点。"""
    snap = probe_windows_for_pids(pids)
    u32, _ = _get_user32()
    minimized_now = []
    already_min = []
    for w in snap['windows']:
        if w['minimized']:
            already_min.append(w['hwnd'])
        else:
            ok = bool(u32.ShowWindowAsync(wt.HWND(w['hwnd']), SW_SHOWMINNOACTIVE))
            minimized_now.append({'hwnd': w['hwnd'], 'pid': w['pid'], 'title': w['title'], 'sent': ok})
    snap['minimized_now'] = minimized_now
    snap['already_minimized'] = already_min
    return snap


# ---------------------------------------------------------------- Unity.exe 自动探测
def detect_unity_exe(project_path, explicit_exe=None):
    if explicit_exe:
        p = os.path.abspath(explicit_exe)
        if os.path.isfile(p):
            return p, 'explicit'
        return None, 'explicit_not_found: %s' % p

    versions = []
    pv_file = os.path.join(project_path, 'ProjectSettings', 'ProjectVersion.txt')
    if os.path.isfile(pv_file):
        try:
            with open(pv_file, 'r', encoding='utf-8', errors='replace') as f:
                m = re.search(r'm_EditorVersion:\s*(\S+)', f.read())
            if m:
                versions.append(m.group(1).strip())
        except OSError:
            pass
    if PREFERRED_UNITY_VERSION not in versions:
        versions.append(PREFERRED_UNITY_VERSION)

    hub_roots = [
        r'C:\Program Files\Unity\Hub\Editor',
        r'D:\Program Files\Unity\Hub\Editor',
        r'D:\Unity\Hub\Editor',
    ]
    local_app = os.environ.get('LOCALAPPDATA')
    if local_app:
        hub_roots.append(os.path.join(local_app, 'Programs', 'Unity', 'Hub', 'Editor'))

    for ver in versions:
        for root in hub_roots:
            for folder in (ver, ver + '-x86_64'):
                cand = os.path.join(root, folder, 'Editor', 'Unity.exe')
                if os.path.isfile(cand):
                    src = 'project_version' if ver == versions[0] and os.path.isfile(pv_file) else 'preferred_2022.3.61f1c1'
                    return cand, '%s (%s)' % (src, ver)

    for root in hub_roots:
        cands = sorted(glob.glob(os.path.join(root, '2022.3.*', 'Editor', 'Unity.exe')), reverse=True)
        if cands:
            return cands[0], 'hub_glob_2022.3'

    standalone = r'C:\Program Files\Unity\Editor\Unity.exe'
    if os.path.isfile(standalone):
        return standalone, 'standalone'
    return None, 'not_found (checked versions=%s)' % versions


# ---------------------------------------------------------------- WMI 脱离 Job Object 启动
def wmi_create_process(command_line, cwd=None, show_window=SW_SHOWMINNOACTIVE):
    """通过 WMI Win32_Process.Create + Win32_ProcessStartup(ShowWindow=7) 拉起独立进程。

    由 WmiPrvSE.exe 托管启动，天然完全脱离当前 shell/agent 的 Job Object (KILL_ON_JOB_CLOSE)。
    参数全部通过环境变量传入 PowerShell，避免引号/空格/中文转义坑。
    """
    env_extra = {
        'X3_WMI_CMDLINE': command_line,
        'X3_WMI_CWD': cwd if cwd else '',
        'X3_WMI_SHOWWINDOW': str(int(show_window)),
    }

    ps_cim = (
        "$ErrorActionPreference = 'Stop';"
        "$sw = [uint16]$env:X3_WMI_SHOWWINDOW;"
        "$startup = New-CimInstance -ClassName Win32_ProcessStartup -Property @{ ShowWindow = $sw } -ClientOnly;"
        "$argMap = @{ CommandLine = $env:X3_WMI_CMDLINE; ProcessStartupInformation = $startup };"
        "if ($env:X3_WMI_CWD) { $argMap['CurrentDirectory'] = $env:X3_WMI_CWD };"
        "$res = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments $argMap;"
        "[PSCustomObject]@{ method = 'wmi_cim_showwindow_7'; return_value = [int]$res.ReturnValue; pid = [int]$res.ProcessId } | ConvertTo-Json -Compress"
    )
    rc, out, err = run_ps(ps_cim, timeout=30, env_extra=env_extra)
    if rc == 0 and out.strip():
        try:
            res = json.loads(out.strip())
            rv = int(res.get('return_value', -1))
            pid = int(res.get('pid', 0))
            if rv == 0 and pid > 0:
                proc_info = probe_process_by_pid(pid)
                return {
                    'ok': True,
                    'pid': pid,
                    'return_value': rv,
                    'detached_via': res.get('method', 'wmi_cim_showwindow_7'),
                    'process': proc_info,
                }
            return {
                'ok': False,
                'pid': None,
                'return_value': rv,
                'detached_via': 'wmi_cim_showwindow_7',
                'error': 'WMI Create failed: code=%d (%s)' % (rv, WMI_RETURN_CODES.get(rv, 'Unknown')),
            }
        except Exception as e:
            cim_err = 'parse error: %r raw=%s' % (e, out.strip()[:120])
    else:
        cim_err = (err or out).strip()[:200]

    # Fallback: legacy [wmiclass]'Win32_Process'
    ps_legacy = (
        "$ErrorActionPreference = 'Stop';"
        "$startup = ([wmiclass]'Win32_ProcessStartup').CreateInstance();"
        "$startup.ShowWindow = [uint16]$env:X3_WMI_SHOWWINDOW;"
        "$cwd = if ($env:X3_WMI_CWD) { $env:X3_WMI_CWD } else { $null };"
        "$res = ([wmiclass]'Win32_Process').Create($env:X3_WMI_CMDLINE, $cwd, $startup);"
        "[PSCustomObject]@{ method = 'wmi_legacy_showwindow_7'; return_value = [int]$res.ReturnValue; pid = [int]$res.ProcessId } | ConvertTo-Json -Compress"
    )
    rc2, out2, err2 = run_ps(ps_legacy, timeout=30, env_extra=env_extra)
    if rc2 == 0 and out2.strip():
        try:
            res2 = json.loads(out2.strip())
            rv = int(res2.get('return_value', -1))
            pid = int(res2.get('pid', 0))
            if rv == 0 and pid > 0:
                proc_info = probe_process_by_pid(pid)
                return {
                    'ok': True,
                    'pid': pid,
                    'return_value': rv,
                    'detached_via': res2.get('method', 'wmi_legacy_showwindow_7'),
                    'process': proc_info,
                    'cim_fallback_reason': cim_err,
                }
            return {
                'ok': False,
                'pid': None,
                'return_value': rv,
                'detached_via': 'wmi_legacy_showwindow_7',
                'error': 'WMI Create failed: code=%d (%s)' % (rv, WMI_RETURN_CODES.get(rv, 'Unknown')),
                'cim_fallback_reason': cim_err,
            }
        except Exception as e:
            leg_err = 'parse error: %r raw=%s' % (e, out2.strip()[:120])
    else:
        leg_err = (err2 or out2).strip()[:200]

    return {
        'ok': False,
        'pid': None,
        'detached_via': None,
        'error': 'CIM failed (%s); legacy WMI failed (%s)' % (cim_err, leg_err),
    }


# ---------------------------------------------------------------- 桥接只读二次探活（仅启动等待或显式请求）
def _bridge_21891_get(typ, member, timeout=6):
    req = urllib.request.Request(
        'http://127.0.0.1:%d/invoke' % BRIDGE_PORT_DEBUGUTILS,
        data=json.dumps({'type': typ, 'member': member, 'kind': 'get'}).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode('utf-8', 'replace'))
    except Exception as e:
        return {'ok': False, 'error': repr(e)[:160]}


def probe_21891_readonly_twice():
    """DebugUtils 21891 两次只读探活（防后台 Listener 在听但 Unity 主线程卡死）。"""
    t0 = time.time()
    r1 = _bridge_21891_get('UnityEngine.Application', 'unityVersion', timeout=6)
    if not r1.get('ok'):
        return {'ok': False, 'probe1_ok': False, 'probe2_ok': False, 'error': r1.get('error')}
    time.sleep(0.5)
    r2 = _bridge_21891_get('UnityEditor.EditorApplication', 'timeSinceStartup', timeout=6)
    if not r2.get('ok'):
        return {
            'ok': False,
            'probe1_ok': True,
            'probe2_ok': False,
            'unity_version': r1.get('result'),
            'error': r2.get('error'),
        }
    r_comp = _bridge_21891_get('UnityEditor.EditorApplication', 'isCompiling', timeout=4)
    r_upd = _bridge_21891_get('UnityEditor.EditorApplication', 'isUpdating', timeout=4)
    r_play = _bridge_21891_get('UnityEditor.EditorApplication', 'isPlaying', timeout=4)
    return {
        'ok': True,
        'probe1_ok': True,
        'probe2_ok': True,
        'latency_ms': int((time.time() - t0) * 1000),
        'unity_version': r1.get('result'),
        'time_since_startup': r2.get('result'),
        'isCompiling': r_comp.get('result') if r_comp.get('ok') else 'unknown',
        'isUpdating': r_upd.get('result') if r_upd.get('ok') else 'unknown',
        'isPlaying': r_play.get('result') if r_play.get('ok') else 'unknown',
        'at': iso(),
    }


def probe_6401_tcp_twice():
    """Coplay MCP 6401 两次轻量 TCP 握手探活（不发任何写入 RPC）。"""
    def _once():
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3.0)
        try:
            s.connect(('127.0.0.1', BRIDGE_PORT_COPLAY))
            return True, None
        except OSError as e:
            return False, repr(e)[:120]
        finally:
            try:
                s.close()
            except OSError:
                pass

    ok1, err1 = _once()
    if not ok1:
        return {'ok': False, 'probe1_ok': False, 'probe2_ok': False, 'error': err1}
    time.sleep(0.5)
    ok2, err2 = _once()
    return {
        'ok': ok1 and ok2,
        'probe1_ok': ok1,
        'probe2_ok': ok2,
        'error': err2,
        'at': iso(),
    }


def _build_command_line(unity_exe, project_path, log_file=None, extra_args=None):
    parts = ['"%s"' % unity_exe, '-projectPath', '"%s"' % project_path]
    if log_file:
        parts.extend(['-logFile', '"%s"' % log_file])
    if extra_args:
        parts.append(extra_args.strip())
    return ' '.join(parts)


# ---------------------------------------------------------------- 子命令实现
def cmd_status(a):
    lease = load_lease(a.json_path)
    procs = probe_unity_procs(a.project)
    ports = probe_listening_ports((BRIDGE_PORT_DEBUGUTILS, BRIDGE_PORT_COPLAY))

    matching = procs.get('matching_editors') or []
    all_editors = procs.get('editors') or []
    target_pids = [p['pid'] for p in matching] if matching else [p['pid'] for p in all_editors]
    win_info = probe_windows_for_pids(target_pids) if target_pids else {
        'at': iso(),
        'desktop_total_windows': None,
        'window_station_restricted': False,
        'windows': [],
        'all_windows_count': 0,
    }

    p21891 = ports['ports'][BRIDGE_PORT_DEBUGUTILS]
    p6401 = ports['ports'][BRIDGE_PORT_COPLAY]
    b21891 = bool(p21891['listening'])
    b6401 = bool(p6401['listening'])

    active_probe = None
    if a.active_probe and b21891:
        active_probe = probe_21891_readonly_twice()

    primary_pid = matching[0]['pid'] if matching else (all_editors[0]['pid'] if all_editors else None)
    detached_via = None
    if matching:
        pn = (matching[0].get('parent_name') or '').lower()
        detached_via = 'wmi_wmiprvse' if 'wmiprvse' in pn else ('parent:' + (matching[0].get('parent_name') or 'exited'))

    print('== X3 后台 Unity 状态  %s' % iso())
    if lease.get('ok'):
        print('[租约] owner=%s  state=%s  free=%s  at=%s' % (
            lease['current_owner'] or '(空)', lease.get('state'), lease['free'], lease.get('top_at')))
    else:
        print('[租约] 读取失败: %s' % lease.get('error'))

    if procs.get('ok'):
        print('[进程] 目标工程(%s) Editor=%d 个, 全部 Editor=%d 个, Worker=%d 个' % (
            a.project, len(matching), len(all_editors), procs.get('workers', 0)))
        for p in all_editors:
            print('       PID=%s  Parent=%s(%s)  Session=%s  Start=%s  Project=%s' % (
                p['pid'], p['parent_pid'], p['parent_name'] or 'exited', p['session_id'], p['start'], p['project']))
    else:
        print('[进程] 探测失败: %s' % procs.get('error'))

    print('[端口] 21891(DebugUtils)=%s(PID=%s)  6401(Coplay)=%s(PID=%s)  [%s]' % (
        'LISTEN' if b21891 else 'DOWN', p21891.get('owning_pid'),
        'LISTEN' if b6401 else 'DOWN', p6401.get('owning_pid'),
        ports.get('method', 'unknown')))

    if target_pids:
        if win_info.get('window_station_restricted'):
            print('[窗口] 当前 shell 无交互桌面窗口可见性(EnumWindows=0，如受限沙箱/无桌面会话)；进程 PID=%s' % target_pids)
        elif not win_info['windows']:
            print('[窗口] PID=%s 无可见顶层窗口(可能后台隐藏或初始化中)' % target_pids)
        else:
            for w in win_info['windows']:
                state = '最小化' if w['minimized'] else ('前台聚焦!' if w['is_foreground'] else '可见(非前台)')
                print('[窗口] PID=%s HWND=%s [%s] class=%s title=%s' % (
                    w['pid'], w['hwnd'], state, w['class_name'], w['title'][:80]))
    if active_probe:
        print('[探活] 21891 二次只读探活=%s  latency=%sms  Unity=%s  isPlaying=%s  isCompiling=%s' % (
            active_probe.get('ok'), active_probe.get('latency_ms'), active_probe.get('unity_version'),
            active_probe.get('isPlaying'), active_probe.get('isCompiling')))

    ev = {
        'project': a.project,
        'lease': lease,
        'unity': {
            'ok': procs.get('ok'),
            'matching_pids': procs.get('matching_pids'),
            'editors': [
                {k: p[k] for k in ('pid', 'parent_pid', 'parent_name', 'session_id', 'start', 'project')}
                for p in all_editors
            ],
            'workers': procs.get('workers'),
        },
        'ports': ports,
        'windows': win_info,
    }
    if active_probe:
        ev['active_probe_21891'] = active_probe

    ok = bool(lease.get('ok') and procs.get('ok') and ports.get('ok'))
    code = 0 if ok else 3
    msg = 'running' if primary_pid else 'not_running'
    if not ok:
        msg = 'probe anomaly'
    emit(
        ok=ok,
        code=code,
        pid=primary_pid,
        bridge_21891=b21891,
        bridge_6401=b6401,
        detached_via=detached_via,
        owner=lease.get('current_owner'),
        evidence=ev,
        msg=msg,
        cmd='status',
    )


def cmd_launch(a):
    ev = {
        'who': a.who,
        'project': a.project,
        'dry_run': bool(a.dry_run),
        'skip_lease_check': bool(a.skip_lease_check),
    }

    # 1. 租约前置防抢门禁
    owner = None
    if not a.skip_lease_check:
        allowed, code, lease_info, lease_msg = check_lease_gate(a.json_path, a.who)
        ev['lease'] = lease_info
        owner = (lease_info or {}).get('current_owner')
        if not allowed:
            print('[门禁拦截] %s' % lease_msg)
            ports = probe_listening_ports((BRIDGE_PORT_DEBUGUTILS, BRIDGE_PORT_COPLAY))
            ev['ports'] = ports
            emit(
                ok=False,
                code=code,
                pid=None,
                bridge_21891=ports['ports'][BRIDGE_PORT_DEBUGUTILS]['listening'],
                bridge_6401=ports['ports'][BRIDGE_PORT_COPLAY]['listening'],
                detached_via='blocked_by_lease',
                owner=owner,
                evidence=ev,
                msg=lease_msg,
                cmd='launch',
            )
    else:
        lease_info = load_lease(a.json_path)
        ev['lease'] = lease_info
        owner = lease_info.get('current_owner')

    # 2. 防重复启动门禁
    procs = probe_unity_procs(a.project)
    ev['unity_before'] = {
        'ok': procs.get('ok'),
        'matching_pids': procs.get('matching_pids'),
        'workers': procs.get('workers'),
    }
    if not procs.get('ok'):
        emit(
            ok=False,
            code=3,
            pid=None,
            detached_via=None,
            owner=owner,
            evidence=ev,
            msg='无法查询现有 Unity 进程: %s' % procs.get('error'),
            cmd='launch',
        )

    matching = procs.get('matching_editors') or []
    if matching:
        existing = matching[0]
        pid = existing['pid']
        ports = probe_listening_ports((BRIDGE_PORT_DEBUGUTILS, BRIDGE_PORT_COPLAY))
        b21891 = bool(ports['ports'][BRIDGE_PORT_DEBUGUTILS]['listening'])
        b6401 = bool(ports['ports'][BRIDGE_PORT_COPLAY]['listening'])
        win_info = probe_windows_for_pids([pid])
        ev['reused_process'] = existing
        ev['ports'] = ports
        ev['windows'] = win_info
        print('[复用现存] 目标工程 %s 已有 Unity.exe 运行中（PID=%s，Parent=%s/%s），绝不双开！21891=%s 6401=%s' % (
            a.project, pid, existing.get('parent_pid'), existing.get('parent_name') or 'exited', b21891, b6401))
        emit(
            ok=True,
            code=0,
            pid=pid,
            bridge_21891=b21891,
            bridge_6401=b6401,
            detached_via='reused_existing',
            owner=owner,
            evidence=ev,
            msg='reused existing Unity editor for %s (no duplicate launch)' % a.project,
            cmd='launch',
        )

    # 3. 定位 Unity.exe 与构造命令行
    if not os.path.isdir(a.project):
        emit(
            ok=False,
            code=3,
            owner=owner,
            evidence=ev,
            msg='工程目录不存在: %s' % a.project,
            cmd='launch',
        )

    unity_exe, detect_src = detect_unity_exe(a.project, a.unity_exe)
    ev['unity_exe'] = unity_exe
    ev['unity_exe_source'] = detect_src
    if not unity_exe:
        emit(
            ok=False,
            code=3,
            owner=owner,
            evidence=ev,
            msg='未找到 Unity.exe: %s' % detect_src,
            cmd='launch',
        )

    cmd_line = _build_command_line(unity_exe, a.project, a.log_file, a.extra_args)
    ev['command_line'] = cmd_line
    ev['show_window'] = SW_SHOWMINNOACTIVE

    if a.dry_run:
        ports = probe_listening_ports((BRIDGE_PORT_DEBUGUTILS, BRIDGE_PORT_COPLAY))
        ev['ports'] = ports
        print('[DRY-RUN] 租约通过，无同工程现存 Unity，计划通过 WMI Win32_Process.Create (ShowWindow=7) 启动：')
        print('          %s' % cmd_line)
        emit(
            ok=True,
            code=0,
            pid=None,
            bridge_21891=ports['ports'][BRIDGE_PORT_DEBUGUTILS]['listening'],
            bridge_6401=ports['ports'][BRIDGE_PORT_COPLAY]['listening'],
            detached_via='dry_run',
            owner=owner,
            evidence=ev,
            msg='dry-run passed (lease ok, no duplicate Unity, ready to launch via WMI ShowWindow=7)',
            cmd='launch',
        )

    # 4. 真实启动（脱离 Job Object + 无焦点最小化）
    if a.log_file:
        log_dir = os.path.dirname(os.path.abspath(a.log_file))
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)

    spawn = wmi_create_process(cmd_line, cwd=a.project, show_window=SW_SHOWMINNOACTIVE)
    ev['spawn'] = spawn
    if not spawn.get('ok'):
        emit(
            ok=False,
            code=3,
            pid=None,
            detached_via=spawn.get('detached_via'),
            owner=owner,
            evidence=ev,
            msg='WMI 拉起 Unity 失败: %s' % spawn.get('error'),
            cmd='launch',
        )

    pid = spawn['pid']
    detached_via = spawn['detached_via']
    pinfo = spawn.get('process') or {}
    print('[已拉起] PID=%s  Parent=%s(%s)  Session=%s  via=%s' % (
        pid, pinfo.get('parent_pid'), pinfo.get('parent_name'), pinfo.get('session_id'), detached_via))

    # 5. 等待桥接就绪（轮询保持最小化 + 二次只读探活）
    wait_s = max(0, int(a.wait_bridge))
    deadline = time.time() + wait_s
    first_6401_at = None
    ready_via = None
    probe_detail = None
    minimize_hits = 0

    while True:
        alive_info = probe_process_by_pid(pid)
        if not alive_info.get('alive'):
            ev['died_at'] = iso()
            ev['process_last'] = alive_info
            emit(
                ok=False,
                code=1,
                pid=pid,
                detached_via=detached_via,
                owner=owner,
                evidence=ev,
                msg='Unity 进程 PID=%s 在桥接就绪前已退出' % pid,
                cmd='launch',
            )

        if not a.no_keep_minimized:
            mres = minimize_pid_windows([pid])
            minimize_hits += len(mres.get('minimized_now') or [])

        ports = probe_listening_ports((BRIDGE_PORT_DEBUGUTILS, BRIDGE_PORT_COPLAY))
        p21891 = ports['ports'][BRIDGE_PORT_DEBUGUTILS]
        p6401 = ports['ports'][BRIDGE_PORT_COPLAY]
        b21891 = bool(p21891['listening'])
        b6401 = bool(p6401['listening'])

        if wait_s == 0:
            ev['ports'] = ports
            ev['minimize_hits'] = minimize_hits
            emit(
                ok=True,
                code=0,
                pid=pid,
                bridge_21891=b21891,
                bridge_6401=b6401,
                detached_via=detached_via,
                owner=owner,
                evidence=ev,
                msg='launched via WMI (wait-bridge=0, skipped bridge wait)',
                cmd='launch',
            )

        if b21891:
            p_res = probe_21891_readonly_twice()
            if p_res.get('ok'):
                ready_via = 'bridge_21891_twice'
                probe_detail = p_res
                break

        if b6401:
            if first_6401_at is None:
                first_6401_at = time.time()
            # 给 21891 留 15s 窗口一起就绪；超过 15s 或临近超时则以 6401 二次探活放行
            if (time.time() - first_6401_at) >= 15 or (deadline - time.time()) <= 6:
                p6 = probe_6401_tcp_twice()
                if p6.get('ok'):
                    ready_via = 'bridge_6401_twice'
                    probe_detail = p6
                    break

        if time.time() >= deadline:
            ev['ports'] = ports
            ev['minimize_hits'] = minimize_hits
            ev['timeout_s'] = wait_s
            emit(
                ok=False,
                code=3,
                pid=pid,
                bridge_21891=b21891,
                bridge_6401=b6401,
                detached_via=detached_via,
                owner=owner,
                evidence=ev,
                msg='Unity PID=%s 已存活但等待桥接超时(%ds)；进程保持后台运行未终止' % (pid, wait_s),
                cmd='launch',
            )
        time.sleep(2.0)

    if not a.no_keep_minimized:
        mres = minimize_pid_windows([pid])
        minimize_hits += len(mres.get('minimized_now') or [])
        ev['windows_final'] = mres

    ports_final = probe_listening_ports((BRIDGE_PORT_DEBUGUTILS, BRIDGE_PORT_COPLAY))
    b21891 = bool(ports_final['ports'][BRIDGE_PORT_DEBUGUTILS]['listening'])
    b6401 = bool(ports_final['ports'][BRIDGE_PORT_COPLAY]['listening'])
    ev['ports'] = ports_final
    ev['ready_via'] = ready_via
    ev['probe_detail'] = probe_detail
    ev['minimize_hits'] = minimize_hits

    print('[就绪] PID=%s  ready_via=%s  21891=%s  6401=%s  minimize_hits=%d' % (
        pid, ready_via, b21891, b6401, minimize_hits))
    emit(
        ok=True,
        code=0,
        pid=pid,
        bridge_21891=b21891,
        bridge_6401=b6401,
        detached_via=detached_via,
        owner=owner,
        evidence=ev,
        msg='launched and verified (%s)' % ready_via,
        cmd='launch',
    )


def cmd_minimize(a):
    lease = load_lease(a.json_path)
    ports = probe_listening_ports((BRIDGE_PORT_DEBUGUTILS, BRIDGE_PORT_COPLAY))
    b21891 = bool(ports['ports'][BRIDGE_PORT_DEBUGUTILS]['listening'])
    b6401 = bool(ports['ports'][BRIDGE_PORT_COPLAY]['listening'])

    if a.pid:
        pinfo = probe_process_by_pid(a.pid)
        if not pinfo.get('alive'):
            emit(
                ok=False,
                code=1,
                pid=a.pid,
                bridge_21891=b21891,
                bridge_6401=b6401,
                owner=lease.get('current_owner'),
                evidence={'pid': a.pid, 'process': pinfo},
                msg='指定 PID=%s 不存在' % a.pid,
                cmd='minimize',
            )
        target_pids = [int(a.pid)]
    else:
        procs = probe_unity_procs(a.project)
        matching = procs.get('matching_pids') or []
        all_ed = [p['pid'] for p in (procs.get('editors') or [])]
        target_pids = matching if matching else all_ed
        if not target_pids:
            emit(
                ok=False,
                code=1,
                pid=None,
                bridge_21891=b21891,
                bridge_6401=b6401,
                owner=lease.get('current_owner'),
                evidence={'project': a.project, 'unity': procs},
                msg='未发现运行中的 Unity.exe 编辑器进程',
                cmd='minimize',
            )

    mres = minimize_pid_windows(target_pids)
    ev = {'target_pids': target_pids, 'minimize': mres, 'ports': ports}
    if mres.get('window_station_restricted'):
        msg = '当前 shell 无交互桌面窗口可见性(EnumWindows=0)，无法从本会话发送 ShowWindowAsync'
        print('[minimize] ' + msg)
    else:
        msg = 'minimized=%d already_minimized=%d (SW_SHOWMINNOACTIVE=7)' % (
            len(mres.get('minimized_now') or []),
            len(mres.get('already_minimized') or []),
        )
        print('[minimize] PIDs=%s  %s' % (target_pids, msg))

    emit(
        ok=True,
        code=0,
        pid=target_pids[0],
        bridge_21891=b21891,
        bridge_6401=b6401,
        detached_via='showwindow_async_7',
        owner=lease.get('current_owner'),
        evidence=ev,
        msg=msg,
        cmd='minimize',
    )


# ---------------------------------------------------------------- CLI 入口
def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

    ap = argparse.ArgumentParser(
        description='后台无焦点 + 脱离 Job Object 的共享 Unity 启动器 (WMI Win32_Process.Create + ShowWindow=7)'
    )
    ap.add_argument('--json-path', default=DEFAULT_JSON, help='共享 Unity 租约登记 json 路径（只读）')
    ap.add_argument('--project', default=DEFAULT_PROJECT, help='Unity 工程路径（默认 C:\\x3-project\\client）')
    sp = ap.add_subparsers(dest='cmd', required=True)

    p_st = sp.add_parser('status', help='只读检查 Unity 进程、窗口状态、21891/6401 监听与租约 owner')
    p_st.add_argument('--active-probe', action='store_true', help='可选：额外向 21891 发两次只读探活（默认仅被动检查监听）')

    p_la = sp.add_parser('launch', help='租约防抢 + 防双开 + WMI 无焦点脱离 Job 启动 Unity')
    p_la.add_argument('--who', required=True, help='调用方身份，须与租约 current_owner 一致（或 leader 且空闲）')
    p_la.add_argument('--unity-exe', default=None, help='Unity.exe 路径（默认自动探测 2022.3.61f1c1）')
    p_la.add_argument('--log-file', default=None, help='可选：传给 Unity 的 -logFile 路径')
    p_la.add_argument('--wait-bridge', type=int, default=240, help='等待 21891/6401 就绪超时秒数（默认 240，0=不等待）')
    p_la.add_argument('--dry-run', action='store_true', help='仅演练门禁与启动命令，不实际启动进程')
    p_la.add_argument('--skip-lease-check', action='store_true', help='跳过租约门禁（仅紧急排障）')
    p_la.add_argument('--no-keep-minimized', action='store_true', help='等待期间不轮询发送 ShowWindowAsync(7)')
    p_la.add_argument('--extra-args', default=None, help='可选：追加给 Unity.exe 的额外命令行参数')

    p_min = sp.add_parser('minimize', help='静默最小化现存 Unity.exe 窗口 (SW_SHOWMINNOACTIVE=7，不抢焦点)')
    p_min.add_argument('--pid', type=int, default=None, help='指定 Unity PID（默认按 --project 自动匹配）')

    # 允许通用参数写在子命令后面
    for sub in (p_st, p_la, p_min):
        sub.add_argument('--json-path', dest='json_path', default=argparse.SUPPRESS)
        sub.add_argument('--project', dest='project', default=argparse.SUPPRESS)

    a = ap.parse_args()
    {'status': cmd_status, 'launch': cmd_launch, 'minimize': cmd_minimize}[a.cmd](a)


if __name__ == '__main__':
    main()
