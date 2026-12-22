# -*- coding: utf-8 -*-
r"""Claude Code Stop 钩子：窗口一轮做完，当场给用户发一条钉钉进度（哪个窗口、做完了什么、产物路径、是否等用户）。

为什么：原先 Claude 窗口「一轮做完」根本不报（只有结尾带问句才报，且要等计划任务 5 分钟一扫 + 空闲满 3 分钟，
       12-08~09 实测中位 4.9 分钟、最长 7.1 分钟），用户只能挨个窗口问「好了吗」。
       本钩子是现有监控 C:\ADHD_agent\KB\方法论\tools\window_idle_dingtalk_watch.py 的「事件入口」，不是另一套系统：
       判定函数、消息格式、配置（config.json）、发送通道（x3_dingtalk_report.py → dws 机器人单聊本人）全部复用它，
       发过的轮次写 <state>\hook_reported\<sessionId>.json，监控读到就不重发；钩子没生效/发失败时监控兜底。

只报正在跑的窗口：
  - 只认 ~/.claude/sessions/<pid>.json 里 kind=interactive 且进程活着的会话（无头任务、子代理不报）；
  - 钩子触发后先等 hook_settle_sec（默认 25 秒）再判：窗口又 busy 了（被收工拦门 pending_verify_gate 顶回去继续干、
    或用户已经接着说了）→ 不发，等它真停下那次；还在等后台子代理 → 不发；
  - 本轮用时 < min_turn_min（默认 3 分钟，人就在窗口前对话）→ 不发；用户这轮说了「钉钉/通知我」则不受此限。

用法:
  （钩子）settings.json 的 Stop 里：python C:/Users/linkang/.claude/hooks/window_turn_notify.py   ← stdin 进 JSON
  （自测）python window_turn_notify.py --worker <sessionId> --dry-run [--settle 0] [--no-min] [--out x.md]
          python window_turn_notify.py --worker <sessionId> --settle 0 --no-min --test    ← 真发一条，标题正文带 [通知机制测试]
任何异常都静默退出 0，绝不卡住窗口收工；钩子本身不向 stdout 写任何东西。
"""
import importlib.util, io, json, os, subprocess, sys, time

WATCH = r'C:\ADHD_agent\KB\方法论\tools\window_idle_dingtalk_watch.py'


def load_watch():
    spec = importlib.util.spec_from_file_location('window_idle_dingtalk_watch', WATCH)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def find_session(home, sid):
    import glob
    for sf in glob.glob(os.path.join(home, '.claude', 'sessions', '*.json')):
        try:
            s = json.load(io.open(sf, encoding='utf-8'))
        except Exception:
            continue
        if s.get('sessionId') == sid:
            return s
    return None


def hook_main():
    raw = sys.stdin.buffer.read().decode('utf-8', 'replace')
    try: p = json.loads(raw) if raw.strip() else {}
    except ValueError: return
    if not isinstance(p, dict): return
    if os.environ.get('X3_HEADLESS_LOOP') == '1': return
    if p.get('hook_event_name') not in (None, 'Stop'): return
    if p.get('agent_id'): return  # 子代理
    sid = p.get('session_id')
    if not sid: return
    s = find_session(os.path.expanduser('~'), sid)
    if not s or s.get('kind') != 'interactive': return
    w = load_watch()
    if w.is_auto_session(s): return  # 12-17：自动会话不进队列
    qdir = os.path.join(w.STATE_DIR, 'hook_queue')
    os.makedirs(qdir, exist_ok=True)
    fired = time.time()
    io.open(os.path.join(qdir, sid + '.json'), 'w', encoding='utf-8').write(json.dumps(
        dict(fired_at=fired, transcript_path=p.get('transcript_path'), cwd=p.get('cwd')), ensure_ascii=False))
    exe = sys.executable
    pw = os.path.join(os.path.dirname(exe), 'pythonw.exe')
    if os.path.exists(pw): exe = pw
    args = [exe, os.path.abspath(__file__), '--worker', sid, '--fired', repr(fired)]
    if os.environ.get('WINDOW_TURN_NOTIFY_DRYRUN') == '1':  # 自测：走完整条钩子→worker 链路但不发
        args += ['--dry-run', '--settle', '3']
    kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True,
              cwd=os.path.dirname(os.path.abspath(__file__)))
    DETACHED, NEWGRP, NOWIN, BREAKAWAY = 0x8, 0x200, 0x08000000, 0x01000000
    try:
        subprocess.Popen(args, creationflags=DETACHED | NEWGRP | BREAKAWAY, **kw)
    except OSError:  # 所在 Job 不许 breakaway
        subprocess.Popen(args, creationflags=NEWGRP | NOWIN, **kw)


def worker(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--worker'); ap.add_argument('--fired', type=float, default=0)
    ap.add_argument('--settle', type=float); ap.add_argument('--no-min', action='store_true')
    ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--test', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_args(argv)
    w = load_watch()
    sid = a.worker; key = 'claude:' + sid
    cfg = dict(w.DEFAULTS)
    try: cfg.update(json.load(io.open(w.CONFIG_FILE, encoding='utf-8')))
    except Exception: pass
    qf = os.path.join(w.STATE_DIR, 'hook_queue', sid + '.json')
    try: q = json.load(io.open(qf, encoding='utf-8'))
    except Exception: q = {}

    def skip(why):
        if a.dry_run or a.test: print('SKIP: ' + why)
        else: w.log('钩子 %s 不发：%s' % (sid[:8], why))
        return 0

    time.sleep(cfg['hook_settle_sec'] if a.settle is None else a.settle)
    if a.fired:
        try: q2 = json.load(io.open(qf, encoding='utf-8'))
        except Exception: q2 = q
        if abs(float(q2.get('fired_at', a.fired)) - a.fired) > 0.001:
            return 0  # 等的这段时间里窗口又停了一次，交给后面那个 worker
    home = os.path.expanduser('~')
    s = find_session(home, sid)
    if not s or not w.pid_alive(s.get('pid')): return skip('窗口已关')
    name = s.get('name') or os.path.basename(s.get('cwd', '')) or sid[:8]
    excl = {x.strip() for x in str(cfg.get('exclude', '')).split(',') if x.strip()}
    ek = cfg.get('exclude_keys') or []
    if name in excl or key in (ek if isinstance(ek, list) else str(ek).split(',')): return skip('在排除名单里')
    status = s.get('status')
    if status == 'busy': return skip('窗口又在跑了（被收工拦门顶回去 / 用户已接着说）')
    tp = q.get('transcript_path')
    if not tp or not os.path.isfile(tp):
        import glob
        fs = glob.glob(os.path.join(home, '.claude', 'projects', '*', sid + '.jsonl'))
        if not fs: return skip('找不到会话记录')
        tp = fs[0]
    info = w.claude_tail(tp)
    waiting = status == 'waiting'
    if not info.get('ended') and not waiting: return skip('这一轮还没收尾')
    ask = '权限/对话框（%s）' % (s.get('waitingFor') or '?') if waiting else (
        'AskUserQuestion 未答' if info.get('ask_pending') else w.asks_user(info.get('text', '')))
    if info.get('pending_bg') and not ask: return skip('还在等 %d 个后台子代理' % info['pending_bg'])
    told = any(k in (info.get('prompt') or '') for k in ('钉钉', '通知我'))
    tm = info.get('turn_min')
    if not a.no_min and not told and tm is not None and tm < float(cfg.get('min_turn_min', 3.0)):
        return skip('本轮只用了 %.1f 分钟，当作人在窗口前' % tm)
    if w.hook_marker(key).get('turn') == info.get('turn') and not (a.dry_run or a.test):
        return skip('这一轮已发过')
    et = 'feedback' if ask else 'done'
    if et == 'done' and w.in_quiet(cfg) and cfg.get('quiet_skip_done', True) and not (a.dry_run or a.test):
        return skip('安静时段不报进度')
    win = w.W(key, name, 'Claude', turn=info.get('turn', ''), last_msg=info.get('text', ''),
              state='feedback' if ask else 'idle', idle=w.ago(info.get('last_ts')),
              basis=('Stop 钩子：' + (ask if ask else '本轮正常收尾')),
              turn_min=tm, task=info.get('prompt', ''), result=info.get('result', ''), title=info.get('title', ''))
    label = '需要你反馈' if ask else '一轮已完成，可继续'
    tag = '[通知机制测试] ' if a.test else ''
    title = '%s窗口进度：%s %s' % (tag, (info.get('title') or name)[:24], '等你回复' if ask else '一轮做完')
    md = '\n'.join(['# ' + title, ''] + ([tag.strip() + ' 这是一条测试消息，内容取自真实窗口的最近一轮。', ''] if a.test else [])
                   + w.fmt_event(win, et, label))
    if a.dry_run:
        io.open(a.out or os.path.join(w.STATE_DIR, 'hook_queue', sid + '.dryrun.md'), 'w', encoding='utf-8').write(md)
        print('DRY-RUN OK et=%s' % et); return 0
    mdp = os.path.join(w.STATE_DIR, 'hook_queue', sid + '.md')
    io.open(mdp, 'w', encoding='utf-8').write(md)
    cmd = [w.py_console(), w.DINGTALK, mdp, '--title', title]
    if a.test: cmd += ['--prefix', '[通知机制测试]']
    r = subprocess.run(cmd, capture_output=True, timeout=120, creationflags=w.NO_WINDOW)
    ok = r.returncode == 0
    w.log('钩子发送 [%s] %s（Claude）收尾后 %s | %s exit=%d' % (w.TAG_MAP[et], name, w.fmt_idle(win['idle']), win['basis'], r.returncode))
    if ok and not a.test:
        os.makedirs(w.HOOK_DIR, exist_ok=True)
        tmp = os.path.join(w.HOOK_DIR, sid + '.json.tmp')
        io.open(tmp, 'w', encoding='utf-8').write(json.dumps(
            dict(turn=info.get('turn'), events=[et], name=name, at=time.strftime('%Y-%m-%dT%H:%M:%S')), ensure_ascii=False))
        os.replace(tmp, os.path.join(w.HOOK_DIR, sid + '.json'))
    if a.test: print('SENT exit=%d' % r.returncode)
    return 0  # 发失败不留标记 → 监控下一轮扫描兜底


if __name__ == '__main__':
    try:
        if '--worker' in sys.argv:
            worker(sys.argv[1:])
        else:
            hook_main()
    except Exception:
        try:
            import traceback
            load_watch().log('钩子异常: ' + ' | '.join(traceback.format_exc().strip().splitlines()[-3:])[-400:])
        except Exception:
            pass
    sys.exit(0)
