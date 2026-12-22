# -*- coding: utf-8 -*-
r"""窗口空闲/待反馈 钉钉监控（Claude Code / Codex / Gemini agy 三类窗口）。

为什么：用户开着一堆功能窗口，窗口做完一轮停下、或在等用户拍板/权限确认时没人知道，
       要靠 leader 盯。之前常驻 Monitor 吃内存被杀 → 改成计划任务每 5 分钟跑一次 --once。

判定来源（不用文件 mtime，NTFS 不刷新）：
  Claude : ~/.claude/sessions/<pid>.json（name/sessionId/status=busy|idle|waiting/waitingFor）
           + projects/*/<sessionId>.jsonl 尾部（最后助手消息、AskUserQuestion 未答、turn_duration.pendingBackgroundAgentCount）
           进程活不活 = OpenProcess(pid)
  Codex  : ~/.codex/thread-writer-locks/<UUID>.lock 被占用=窗口开着（可读=死锁）
           + sessions/**/rollout-*-<UUID>.jsonl 尾部最后 "timestamp"、task_started/task_complete、last_agent_message
           子代理线程（session_meta.thread_source=subagent）不报
  Gemini : AgyDispatch/send_plain.py list 取 pid↔conversationId（它的 busy 不可信，只用来认窗口）
           + brain/<cid>/.system_generated/logs/transcript.jsonl 尾部 created_at / Completed At
           + annotations/<cid>.pbtxt 取标题

事件（每窗口每轮只报一次；新一轮出现才会再报）：
  需要反馈 = Claude status=waiting（权限/对话框）/ AskUserQuestion 未答 / 最后助手消息是提问或请示 / Codex 写了阻塞待确认
  停了     = 一轮做完后空闲 ≥ idle-min 且不是在等后台任务；或进程退出/锁消失；或在跑但 ≥ stuck-min 无任何写入（疑似卡住）
  安静时段（默认 22:00~09:00）只报「需要反馈」，「停了」当作已看过不补报。

2026-12-09 改（用户要「每轮进度通知 + 只通知正在跑的窗口，现在有通知延后」；依据=回溯 12-08~09 的 watch_log 与各窗口会话记录）：
  进度更新 = 三类窗口一轮做完都报（原先只有 Gemini）：Claude 由 Stop 钩子 C:\Users\linkang\.claude\hooks\window_turn_notify.py 当场发（约半分钟），
             本脚本兜底（钩子发过的轮次读 hook_reported/<sessionId>.json 不重发）；Codex 看 task_complete。
             本轮用时 < min_turn_min（默认 3 分钟）当作人在窗口前对话，不发。
  过时不发 = 一轮结束超过 done_fresh_max_min（默认 20 分钟）才轮到报的「进度更新」直接作废
             （原先后台任务挂满 bg_max_min 60 分钟后会把半小时前的中间话当「一轮已完成」补发）。
  退出     = 只报「干活中途进程没了」；做完一轮后被关掉的窗口、agy/leader 用 codex exec 派出去的子任务结束，都不再报
             （12-08~09 两天 58 条「停了」里 ≥18 条对得上 codex exec 子任务结束）。想恢复旧行为：config.json 里 report_exit_idle=true。
  消息里多一行「产物」（从最后回复里抓 URL / 文件路径）；回复里有【进度】块就优先用它。

用法:
  python window_idle_dingtalk_watch.py --once [--dry-run] [--idle-min 10] [--stuck-min 30]
  python window_idle_dingtalk_watch.py --once --test          # 发一条带全量判定表的测试消息
配置覆盖：<state 目录>/config.json（键同参数名，下划线），命令行显式参数优先。
通知走 x3_dingtalk_report.py（凭据沿用它自带的）。
"""
import argparse, ctypes, glob, io, json, os, re, subprocess, sys, time
from datetime import datetime, timezone

if sys.stdout is not None:
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass

HOME = os.path.expanduser('~')
TOOLS = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = r'C:\ADHD_agent\KB\_自动流水\window_idle_watch'
STATE_FILE = os.path.join(STATE_DIR, 'state.json')
CONFIG_FILE = os.path.join(STATE_DIR, 'config.json')
LOG_FILE = os.path.join(STATE_DIR, 'watch_log.txt')
DINGTALK = os.path.join(TOOLS, 'webhook_channel.py')  # 12-17 改走「AI通知」群 webhook（本人单聊无推送提醒）
SELF_START = 1797335607
AGY_LIST = r'C:\ADHD_agent\AgyDispatch\send_plain.py'
NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW

DEFAULTS = dict(idle_min=10.0, stuck_min=30.0, feedback_min=3.0, bg_max_min=60.0,
                quiet_start=22, quiet_end=9, quiet=True, exclude='linkang-e7',
                exclude_keys=[], report_agy_done=False, agy_done_min=1.0, quiet_skip_done=True,
                # 12-09 新增：每轮进度 + 只报在跑的窗口
                report_claude_done=True, claude_done_min=1.0, report_codex_done=True, codex_done_min=1.0,
                min_turn_min=3.0, done_fresh_max_min=20.0, report_exit_idle=False, codex_skip_exec=True,
                hook_settle_sec=25.0)
HOOK_DIR = os.path.join(STATE_DIR, 'hook_reported')
WORKING = ('running', 'stuck', 'waiting_bg')
ART_EXT = r'(?:mp4|mov|gif|html?|md|png|jpe?g|webp|xlsx?|csv|tsv|docx?|pptx?|pdf|json|txt|zip|prefab|py)'

ASK_KW = ['要不要', '你定', '选哪个', '请确认', '麻烦你贴', '需要你确认', '等你确认', '等你回复', '等你拍板',
          '你来定', '请拍板', '是否继续', '需不需要', '请回复', '请选择', '你看要', '要我继续', '你决定']
BLOCK_KW = ['阻塞', '待确认', '待你', '卡在', '需要你', 'blocked', 'BLOCKED', '等用户']


# ---------------- 小工具 ----------------
def now_ts():
    return time.time()


def parse_iso(s):
    if not s: return None
    try:
        s = s.strip().replace('Z', '+00:00')
        if '.' in s:  # 截掉 >6 位小数
            head, tail = s.split('.', 1)
            m = re.match(r'(\d+)(.*)', tail)
            s = head + '.' + m.group(1)[:6] + m.group(2)
        d = datetime.fromisoformat(s)
        if d.tzinfo is None: d = d.replace(tzinfo=timezone.utc)
        return d.timestamp()
    except Exception:
        return None


def tail_lines(path, size):
    """读文件末尾 size 字节，按行返回（丢掉第一行半截）。"""
    try:
        with open(path, 'rb') as f:
            f.seek(0, 2); end = f.tell()
            start = max(0, end - size); f.seek(start)
            data = f.read()
    except OSError:
        return [], False
    lines = data.split(b'\n')
    if start > 0: lines = lines[1:]
    return lines, start == 0


def jl(b):
    try: return json.loads(b)
    except Exception: return None


def pid_alive(pid):
    try:
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, int(pid))
        if not h: return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h)
        return bool(ok) and code.value == 259
    except Exception:
        return False


def clean_text(t):
    t = re.sub(r'```.*?```', ' ', t or '', flags=re.S)
    t = re.sub(r'https?://\S+', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def asks_user(text, extra=()):
    """最后一条助手消息是否在向用户提问/请示。只看末尾 400 字，减少正文里的引用误报。"""
    if not text: return None
    tail = clean_text(text)[-400:]
    for k in list(ASK_KW) + list(extra):
        if k in tail: return '关键词「%s」' % k
    # 末尾句子以问号结尾
    if re.search(r'[？?]\s*[)）*_`」"]*\s*$', tail): return '结尾是问句'
    for seg in re.split(r'(?<=[。！!\n])', tail)[-3:]:
        if seg.strip().endswith(('？', '?')): return '末段有问句'
    return None


def ago(ts):
    return (now_ts() - ts) / 60 if ts else None


def extract_artifacts(text, limit=6):
    """从回复里抓产物：URL、Windows 绝对路径（带常见产物后缀或目录）。保持出现顺序去重。"""
    if not text: return []
    t = re.sub(r'```.*?```', ' ', text, flags=re.S)
    found = []
    for m in re.finditer(r'https?://[^\s)>\]）】`"\'|，。；]+', t):
        found.append((m.start(), m.group(0).rstrip('.,;:*')))
    for m in re.finditer(r'(?<![A-Za-z])[A-Za-z]:[\\/](?![\\/])(?:[^\s`"\'<>|*?，。；：、｜）)】\]]+)', t):
        p = m.group(0).rstrip('.,;:*\\/')
        if re.search(r'\.' + ART_EXT + r'$', p, re.I) or len(p) > 12:
            found.append((m.start(), p))
    out = []
    for _, x in sorted(found):
        if x not in out: out.append(x)
    # 文件类产物（录屏/页面/报告）排前面
    key = lambda x: 0 if (x.startswith('http') or re.search(r'\.(mp4|mov|gif|html?)$', x, re.I)) else 1
    return sorted(out, key=key)[:limit]


def progress_block(text):
    """回复里若有【进度】块（规则文件里的约定），取它到结尾；没有返回空串。"""
    i = (text or '').rfind('【进度】')
    return clean_text(text[i:])[:500] if i >= 0 else ''


def hook_marker(key):
    """Claude Stop 钩子（window_turn_notify.py）发过的轮次：{turn, events}。"""
    try:
        return json.load(io.open(os.path.join(HOOK_DIR, key.split(':', 1)[1] + '.json'), encoding='utf-8'))
    except Exception:
        return {}


def W(key, name, typ, **kw):
    d = dict(key=key, name=name, type=typ, alive=True, state='', turn='', idle=None, last_msg='', basis='', events=[])
    d.update(kw); return d


# ---------------- Claude ----------------
def is_auto_session(s):
    """项目工作台 isolated 窗口、SDK 拉起的批量会话：不是用户开的窗口。"""
    cwd = str(s.get('cwd', '')).replace('/', '\\').lower()
    return s.get('entrypoint') == 'sdk-cli' or '\\isolated' in cwd or 'game-radar' in cwd


def claude_windows(cfg):
    out = []
    for sf in glob.glob(os.path.join(HOME, '.claude', 'sessions', '*.json')):
        try: s = json.load(io.open(sf, encoding='utf-8'))
        except Exception: continue
        if s.get('kind') != 'interactive': continue
        if is_auto_session(s): continue  # 12-17：看板 isolated / sdk 自动会话不报
        sid = s.get('sessionId'); name = s.get('name') or os.path.basename(s.get('cwd', '')) or sid[:8]
        key = 'claude:' + sid
        files = glob.glob(os.path.join(HOME, '.claude', 'projects', '*', sid + '.jsonl'))
        if not pid_alive(s.get('pid')):
            out.append(W(key, name, 'Claude', alive=False, state='exited', basis='pid %s 已退出' % s.get('pid'),
                         ended_ok=bool(files and claude_tail(files[0]).get('ended'))))
            continue
        info = claude_tail(files[0]) if files else {}
        # 后台子代理活动也算写入
        sub_ts = 0
        for f in sorted(glob.glob(os.path.join(HOME, '.claude', 'projects', '*', sid, 'subagents', '*.jsonl')),
                        key=lambda p: os.path.getmtime(p), reverse=True)[:3]:
            ls, _ = tail_lines(f, 65536)
            for b in reversed(ls):
                d = jl(b)
                if d and d.get('timestamp'): sub_ts = max(sub_ts, parse_iso(d['timestamp']) or 0); break
        last_ts = max(info.get('last_ts') or 0, sub_ts) or (s.get('statusUpdatedAt', 0) / 1000)
        status = s.get('status'); w = W(key, name, 'Claude', turn=info.get('turn', ''), last_msg=info.get('text', ''))
        w['idle'] = ago(last_ts)
        w.update(turn_min=info.get('turn_min'), task=info.get('prompt', ''), result=info.get('result', ''),
                 title=info.get('title', ''), cwd=s.get('cwd', ''))
        if status == 'waiting':
            w.update(state='feedback', basis='status=waiting（%s）' % (s.get('waitingFor') or '?'))
            w['turn'] += '|w:' + str(s.get('statusUpdatedAt'))
        elif info.get('ask_pending'):
            w.update(state='feedback', basis='AskUserQuestion 未答')
        elif status == 'busy':
            if w['idle'] is not None and w['idle'] >= cfg['stuck_min']:
                w.update(state='stuck', basis='status=busy 但 %.0f 分钟无写入' % w['idle'])
            else:
                w.update(state='running', basis='status=busy')
        else:
            pend = info.get('pending_bg', 0)
            q = asks_user(info.get('text', ''))
            if pend and (w['idle'] or 0) < cfg['bg_max_min']:
                w.update(state='waiting_bg', basis='等后台子代理 %d 个' % pend)
            elif q:
                w.update(state='feedback', basis='最后消息' + q)
            else:
                w.update(state='idle', basis='status=%s，最后写入 %s' % (status, fmt_ts(last_ts)))
        out.append(w)
    return out


def claude_tail(path):
    res = {}
    for size in (2 << 20, 8 << 20, 32 << 20):
        lines, whole = tail_lines(path, size)
        last_ts = 0; text = ''; turn = ''; pending = 0; ask_ids = {}; answered = set()
        # 12-09：本轮起点（最后一条真人输入）、收工自检前的正文、一轮是否正常收尾、会话标题
        prompt = ''; prompt_ts = 0; result = ''; gated = False; ended = False; end_ts = 0; title = ''
        for b in lines:
            if b'"timestamp"' not in b:
                if b'"ai-title"' in b:
                    d = jl(b)
                    if d and d.get('aiTitle'): title = d['aiTitle']
                continue
            d = jl(b)
            if not d or d.get('isSidechain'): continue
            t = d.get('type')
            ts = parse_iso(d.get('timestamp'))
            if t in ('assistant', 'user') and ts: last_ts = max(last_ts, ts); ended = False
            if t == 'assistant':
                turn = d.get('uuid', turn)
                for c in (d.get('message') or {}).get('content') or []:
                    if not isinstance(c, dict): continue
                    if c.get('type') == 'text' and c.get('text', '').strip():
                        text = c['text']
                        if not gated: result = text
                    if c.get('type') == 'tool_use' and c.get('name') == 'AskUserQuestion': ask_ids[c.get('id')] = 1
            elif t == 'user':
                c = (d.get('message') or {}).get('content')
                if isinstance(c, list):
                    for x in c:
                        if isinstance(x, dict) and x.get('type') == 'tool_result': answered.add(x.get('tool_use_id'))
                if isinstance(c, str):
                    if (d.get('origin') or {}).get('kind') == 'human':
                        prompt = c; prompt_ts = ts or 0; gated = False; result = ''
                    elif d.get('isMeta') and c.startswith('Stop hook feedback'):
                        gated = True  # 收工拦门之后的回复是自检话术，不是本轮正文
            elif t == 'system' and d.get('subtype') == 'turn_duration':
                pending = d.get('pendingBackgroundAgentCount') or 0
                ended = True; end_ts = ts or 0
        res = dict(last_ts=last_ts, text=text, turn=turn, pending_bg=pending,
                   ask_pending=any(i not in answered for i in ask_ids),
                   prompt=prompt, result=result or text, ended=ended, end_ts=end_ts, title=title,
                   # 尾部里找不到真人输入 = 这一轮很长（起点已滚出读取窗口）→ None 表示不设下限
                   turn_min=((last_ts - prompt_ts) / 60) if (prompt_ts and last_ts) else None)
        if text or whole: break
    return res


# ---------------- Codex ----------------
def lock_held(path):
    try:
        with open(path, 'rb') as f: f.read(1)
        return False
    except PermissionError:
        return True
    except OSError:
        return False


def codex_names():
    names = {}
    p = os.path.join(HOME, '.codex', 'session_index.jsonl')
    lines, _ = tail_lines(p, 1 << 20)
    for b in lines:
        d = jl(b)
        if d and d.get('id') and d.get('thread_name'): names[d['id']] = d['thread_name']
    return names


def codex_windows(cfg, known):
    out = []; names = None
    lockdir = os.path.join(HOME, '.codex', 'thread-writer-locks')
    seen = set()
    for lf in glob.glob(os.path.join(lockdir, '*.lock')):
        u = os.path.basename(lf)[:-5]; key = 'codex:' + u
        fs = glob.glob(os.path.join(HOME, '.codex', 'sessions', '*', '*', '*', 'rollout-*-%s.jsonl' % u))
        if not fs: continue
        f = fs[0]
        with open(f, 'rb') as fh: first = jl(fh.readline()) or {}
        meta = first.get('payload') or {}
        if meta.get('thread_source') == 'subagent' or 'subagent' in str(meta.get('source', '')): continue
        # codex exec = agy / leader 派出去的一次性子任务，不是用户的窗口；结果由派它的窗口汇报（12-09）
        if cfg.get('codex_skip_exec', True) and str(meta.get('originator', '')) == 'codex_exec': continue
        seen.add(key)
        if names is None: names = codex_names()
        name = names.get(u) or ('codex-' + u[-6:])
        info = codex_tail(f)
        if not lock_held(lf):
            out.append(W(key, name, 'Codex', alive=False, state='exited', basis='锁文件未被占用（窗口已关）',
                         ended_ok=not info.get('running')))
            continue
        w = W(key, name, 'Codex', turn=info.get('turn', ''), last_msg=info.get('text', ''))
        w['idle'] = ago(info.get('last_ts'))
        w.update(turn_min=info.get('turn_min'), cwd=str(meta.get('cwd', '')))
        if info.get('running'):
            if (w['idle'] or 0) >= cfg['stuck_min']:
                w.update(state='stuck', basis='task_started 后 %.0f 分钟无写入（可能卡在确认）' % w['idle'])
            else:
                w.update(state='running', basis='task_started 未完成')
        else:
            q = asks_user(info.get('text', ''), BLOCK_KW)
            if q: w.update(state='feedback', basis='最后回报' + q)
            else: w.update(state='idle', basis='task_complete 于 %s' % fmt_ts(info.get('end_ts')))
        out.append(w)
    # 之前认识、现在锁没了的窗口
    for key, st in known.items():
        if key.startswith('codex:') and key not in seen and st.get('alive'):
            fs = glob.glob(os.path.join(HOME, '.codex', 'sessions', '*', '*', '*', 'rollout-*-%s.jsonl' % key[6:]))
            out.append(W(key, st.get('name', key), 'Codex', alive=False, state='exited', basis='锁文件消失',
                         ended_ok=bool(fs) and not codex_tail(fs[0]).get('running')))
    return out


def codex_tail(path):
    res = {}
    for size in (1 << 20, 8 << 20, 32 << 20):
        lines, whole = tail_lines(path, size)
        last_ts = 0; st = None; text = ''; turn = ''; end_ts = 0; start_ts = 0
        for b in lines:
            d = jl(b)
            if not d: continue
            ts = parse_iso(d.get('timestamp'))
            if ts: last_ts = max(last_ts, ts)
            p = d.get('payload') if isinstance(d.get('payload'), dict) else {}
            pt = p.get('type')
            if d.get('type') == 'event_msg' and pt == 'task_started':
                st = 'run'; turn = p.get('turn_id', turn); start_ts = ts or 0
            elif d.get('type') == 'event_msg' and pt in ('task_complete', 'turn_aborted'):
                st = 'done'; turn = p.get('turn_id', turn); end_ts = ts or end_ts
                if p.get('last_agent_message'): text = p['last_agent_message']
                if pt == 'turn_aborted': text = text or '(本轮被中断 %s)' % p.get('reason', '')
            elif d.get('type') == 'response_item' and pt == 'message' and p.get('role') == 'assistant':
                t = ''.join(c.get('text', '') for c in p.get('content') or [] if isinstance(c, dict))
                if t.strip(): text = t
        res = dict(last_ts=last_ts, running=(st == 'run'), text=text, turn=turn, end_ts=end_ts,
                   turn_min=((end_ts - start_ts) / 60) if (start_ts and end_ts >= start_ts) else None)
        if st or whole: break
    return res


# ---------------- Gemini agy ----------------
def agy_list():
    try:
        r = subprocess.run([py_console(), AGY_LIST, 'list'], capture_output=True, timeout=90,
                           creationflags=NO_WINDOW, cwd=os.path.dirname(AGY_LIST))
        return json.loads(r.stdout.decode('utf-8', 'replace'))
    except Exception as e:
        log('agy list 失败: %r' % e)
        return None


def agy_windows(cfg, known):
    lst = agy_list()
    if lst is None: return [], False
    base = os.path.join(HOME, '.gemini', 'antigravity-cli')
    out = []; seen = set()
    for it in lst:
        cid = it.get('conversationId')
        if not cid: continue
        key = 'agy:' + cid; seen.add(key)
        title = ''
        try:
            m = re.search(r'title:"(.*?)"', io.open(os.path.join(base, 'annotations', cid + '.pbtxt'), encoding='utf-8').read())
            title = m.group(1) if m else ''
        except Exception: pass
        name = title or ('agy-' + cid[:8])
        info = agy_tail(os.path.join(base, 'brain', cid, '.system_generated', 'logs', 'transcript.jsonl'), cfg['bg_max_min'])
        w = W(key, name, 'Gemini', turn=info.get('turn', ''), last_msg=info.get('text', ''))
        w['idle'] = ago(info.get('last_ts'))
        w.update(turn_min=info.get('turn_min'), task=info.get('prompt', ''))
        note = '（send_plain 判 %s）' % it.get('transcript_state')
        if not info.get('final'):
            if (w['idle'] or 0) >= cfg['stuck_min']:
                w.update(state='stuck', basis='最后一步不是收尾回复且 %.0f 分钟无写入%s' % (w['idle'], note))
            else:
                w.update(state='running', basis='最后一步 %s%s' % (info.get('last_type'), note))
        else:
            q = asks_user(info.get('text', ''), BLOCK_KW)
            if q: w.update(state='feedback', basis='最后回复' + q)
            elif info.get('pending') and (w['idle'] or 0) < cfg['bg_max_min']:
                w.update(state='waiting_bg', basis='有 %d 个后台任务未回报%s' % (info['pending'], note))
            else:
                w.update(state='idle', basis='最后一步是收尾回复%s' % note)
        out.append(w)
    for key, st in known.items():
        if key.startswith('agy:') and key not in seen and st.get('alive'):
            out.append(W(key, st.get('name', key), 'Gemini', alive=False, state='exited', basis='进程不在 agy list 里'))
    return out, True


def agy_tail(path, bg_max_min=60.0):
    lines, _ = tail_lines(path, 4 << 20)
    rows = [d for d in (jl(b) for b in lines) if isinstance(d, dict)]
    last_ts = 0; pending = {}; text = ''; final = False; turn = ''; last_type = ''; user_ts = 0; user_text = ''
    for r in rows:
        c = str(r.get('content', ''))
        if r.get('type') == 'USER_INPUT':
            user_ts = parse_iso(r.get('created_at')) or user_ts
            user_text = c.split('</USER_REQUEST>')[0].replace('<USER_REQUEST>', '').strip()
        for s in [r.get('created_at')] + re.findall(r'Completed At: (\S+)', c[:400]):
            t = parse_iso(s)
            if t: last_ts = max(last_ts, t)
        if r.get('status') == 'RUNNING':
            for tid in re.findall(r'background task with task id:\s*(\S+)', c):
                pending[tid] = parse_iso(r.get('created_at')) or 0
        if r.get('type') == 'SYSTEM_MESSAGE':
            for tid in re.findall(r'Task id\s+"([^"]+)"\s+finished', c.replace('\\"', '"')): pending.pop(tid, None)
        if r.get('type') in ('PLANNER_RESPONSE', 'USER_INPUT', 'GENERIC', 'SYSTEM_MESSAGE'):
            last_type = r.get('type'); turn = str(r.get('step_index', turn))
            final = (r.get('type') == 'PLANNER_RESPONSE' and r.get('status') == 'DONE'
                     and not r.get('tool_calls') and bool(r.get('content')))
            if final: text = r.get('content', '')
    if not text:
        for r in reversed(rows):
            if r.get('type') == 'PLANNER_RESPONSE' and r.get('content'): text = r['content']; break
    recent = [t for t in pending.values() if now_ts() - t < bg_max_min * 60]  # 老的未回报任务多半已被杀，不算
    return dict(last_ts=last_ts, pending=len(recent), text=text, final=final, turn=turn, last_type=last_type,
                prompt=user_text, turn_min=((last_ts - user_ts) / 60) if (user_ts and last_ts >= user_ts) else None)


# ---------------- 主流程 ----------------
def fmt_ts(ts):
    return datetime.fromtimestamp(ts).strftime('%m-%d %H:%M') if ts else '?'


def fmt_idle(m):
    if m is None: return '?'
    return '%.0f 分钟' % m if m < 90 else '%.1f 小时' % (m / 60)


def py_console():
    exe = sys.executable
    if os.path.basename(exe).lower() == 'pythonw.exe':
        c = os.path.join(os.path.dirname(exe), 'python.exe')
        if os.path.exists(c): return c
    return exe


def log(msg):
    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        line = '%s %s\n' % (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), msg)
        old = io.open(LOG_FILE, encoding='utf-8').read().splitlines(True)[-800:] if os.path.exists(LOG_FILE) else []
        io.open(LOG_FILE, 'w', encoding='utf-8').write(''.join(old) + line)
    except Exception:
        pass


def in_quiet(cfg):
    if not cfg['quiet']: return False
    h = datetime.now().hour; a, b = int(cfg['quiet_start']), int(cfg['quiet_end'])
    return (h >= a or h < b) if a > b else (a <= h < b)


def decide(w, st, cfg, quiet):
    """返回 (event_type, 文案) 或 None；event_type ∈ feedback / stopped / done。"""
    s = w['state']
    if s == 'exited':
        if cfg.get('report_exit_idle'): return ('stopped', '进程已退出 / 窗口已关')
        # 12-09：只报「干活中途没了」。上次看到它还在跑、且会话记录里这一轮没收尾，才算。
        if st.get('state') in WORKING and not w.get('ended_ok'):
            return ('stopped', '干活中途进程没了（这一轮没收尾）')
        return None
    if s == 'feedback':
        if w['idle'] is not None and w['idle'] < cfg['feedback_min'] and not w['basis'].startswith('status=waiting'):
            return None
        return ('feedback', '需要你反馈')
    if s == 'stuck': return ('stopped', '疑似卡住')
    if s == 'idle':
        if (w['type'] == 'Gemini' and cfg.get('report_agy_done')
                and w['idle'] is not None and w['idle'] >= float(cfg.get('agy_done_min', 1.0))
                # 12-09 晚：agy 也套「本轮太短不报」，否则你在窗口前一来一回每轮都推
                and (w.get('turn_min') is None or w['turn_min'] >= float(cfg.get('min_turn_min', 3.0))
                     or any(k in (w.get('task') or '') for k in ('钉钉', '通知我')))):
            return ('done', '一轮已完成，可继续')
        # 12-09：Claude / Codex 一轮做完也报进度；本轮太短（人就在窗口前对话）不报
        for typ, flag, mn in (('Claude', 'report_claude_done', 'claude_done_min'), ('Codex', 'report_codex_done', 'codex_done_min')):
            if (w['type'] == typ and cfg.get(flag) and w['idle'] is not None and w['idle'] >= float(cfg.get(mn, 1.0))
                    and (w.get('turn_min') is None or w['turn_min'] >= float(cfg.get('min_turn_min', 3.0))
                         or any(k in (w.get('task') or '') for k in ('钉钉', '通知我')))):
                return ('done', '一轮已完成，可继续')
        if cfg.get('report_idle') and w['idle'] is not None and w['idle'] >= cfg['idle_min']:
            return ('stopped', '一轮做完后空闲')  # 11-27 用户定默认不报空闲
    return None


TAG_MAP = {'feedback': '需要反馈', 'done': '进度更新', 'stopped': '停了'}


def _plain(t):
    """去掉 markdown 记号，压成一行纯文字。"""
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', clean_text(t))
    return re.sub(r'\s+', ' ', re.sub(r'[#*`>|]+', ' ', t)).strip(' -：:')


def _first_sentence(t, limit=70):
    t = _plain(t)
    m = re.search(r'[。！？!?；;]', t)
    if m and 8 <= m.start() <= limit: return t[:m.start()]
    return t[:limit] + ('…' if len(t) > limit else '')


def _last_ask(t, limit=110):
    """结尾那段要用户回的话：从最后一个问句往前，尽量从句子开头起。"""
    t = _plain(t)
    if len(t) <= limit: return t
    cut = t[-limit:]
    m = re.search(r'[。！？!?；;]\s*', cut[:limit // 2])
    return (cut[m.end():] if m else '…' + cut)


def _pb_field(pb, name):
    m = re.search(name + r'[：:]\s*([^｜|]*)', pb or '')
    return m.group(1).strip() if m else ''


def fmt_event(w, et, elabel):
    """一条事件的钉钉正文（本脚本和 Claude Stop 钩子 window_turn_notify.py 共用）。
    12-09 晚用户定：只要两行——进度一句话 + 你要做什么。其他信息（状态依据、空闲、用时、产物路径）都不发。"""
    body = w.get('result') or w.get('last_msg') or ''
    pb = progress_block(body) or progress_block(w.get('last_msg') or '')
    who = (w.get('title') or w['name'])[:24]
    if et == 'stopped':
        prog = elabel
        todo = '去这个窗口看一眼'
    else:
        prog = _pb_field(pb, '完成') or _first_sentence(body)
        wait = _pb_field(pb, '等你')
        if wait and wait not in ('无', '否', '没有', '-'):
            todo = wait[:110]
        elif et == 'feedback':
            todo = _last_ask(w.get('last_msg') or body)
        else:
            todo = '无'
    return ['**%s**：%s' % (who, prog or '（无）'), '你要做：%s' % todo, '']


def main():
    ap = argparse.ArgumentParser(description='Claude/Codex/Gemini 窗口空闲与待反馈钉钉监控')
    ap.add_argument('--once', action='store_true', help='扫一次后退出（计划任务用）')
    ap.add_argument('--dry-run', action='store_true', help='只打印判定和消息，不发钉钉、不写状态')
    ap.add_argument('--test', action='store_true', help='发测试消息（附全量判定表），并记入已报')
    ap.add_argument('--idle-min', type=float); ap.add_argument('--stuck-min', type=float)
    ap.add_argument('--feedback-min', type=float); ap.add_argument('--bg-max-min', type=float)
    ap.add_argument('--no-quiet', action='store_true', help='关掉 22~9 点安静时段')
    ap.add_argument('--exclude', help='逗号分隔不报的窗口名（默认 linkang-e7）')
    ap.add_argument('--title', help='覆盖钉钉标题')
    a = ap.parse_args()
    if not a.once:
        ap.error('只支持 --once（常驻循环会吃内存，用计划任务每 5 分钟调一次）')

    cfg = dict(DEFAULTS)
    try: cfg.update(json.load(io.open(CONFIG_FILE, encoding='utf-8')))
    except Exception: pass
    for k in ('idle_min', 'stuck_min', 'feedback_min', 'bg_max_min', 'exclude'):
        v = getattr(a, k)
        if v is not None: cfg[k] = v
    if a.no_quiet: cfg['quiet'] = False
    excl = {x.strip() for x in str(cfg['exclude']).split(',') if x.strip()}
    raw_ek = cfg.get('exclude_keys') or []
    if isinstance(raw_ek, str):
        excl_keys = {x.strip() for x in raw_ek.split(',') if x.strip()}
    else:
        excl_keys = {str(x).strip() for x in raw_ek if str(x).strip()}

    try: state = json.load(io.open(STATE_FILE, encoding='utf-8'))
    except Exception: state = {}
    known = state.get('windows', {})

    wins = claude_windows(cfg) + codex_windows(cfg, known)
    agy, agy_ok = agy_windows(cfg, known)
    wins += agy
    # Claude 的 session 文件随退出删除：之前认识、这次没出现 → 退出
    present = {w['key'] for w in wins}
    for key, st in known.items():
        if key.startswith('claude:') and key not in present and st.get('alive'):
            fs = glob.glob(os.path.join(HOME, '.claude', 'projects', '*', key[7:] + '.jsonl'))
            wins.append(W(key, st.get('name', key), 'Claude', alive=False, state='exited', basis='session 文件消失',
                          ended_ok=bool(fs and claude_tail(fs[0]).get('ended'))))
        if key.startswith('agy:') and not agy_ok and key not in present:
            present.add(key)  # agy list 挂了，保留旧状态
    wins = [w for w in wins if w['name'] not in excl and w['key'] not in excl_keys]

    quiet = in_quiet(cfg)
    events = []; new_known = {}
    # Claude/Codex 的「进度更新」是 12-09 新加的：上线那一刻之前就结束的轮次不补报
    enabled_at = state.get('done_enabled_at') or now_ts()
    fresh_max = float(cfg.get('done_fresh_max_min', 20.0))
    for w in wins:
        st = known.get(w['key'], {})
        if w['state'] == 'exited' and not st:
            continue  # 从没见过活着的，不报
        reported = list(st.get('reported', [])) if st.get('turn') == w['turn'] else []
        if w['type'] == 'Claude':
            hm = hook_marker(w['key'])  # Stop 钩子当场发过的轮次不重发
            if hm.get('turn') and hm.get('turn') == w['turn']:
                reported += [e for e in hm.get('events', []) if e not in reported]
        ev = decide(w, st, cfg, quiet)
        w['verdict'] = '-'
        if ev:
            et, label = ev
            if ((w.get('idle') is not None and now_ts()-w['idle']*60 < SELF_START)
                    or (w['state']=='exited' and (st.get('seen') or '') < datetime.fromtimestamp(SELF_START).isoformat())):
                w['verdict'] = label + '（本人单聊启用前，不补报）'
                if et not in reported: reported.append(et)
            elif et in reported or (et in ('stopped', 'done') and 'feedback' in reported):
                w['verdict'] = label + '（本轮已报）'
            elif et == 'stopped' and quiet and w['state'] != 'exited':
                w['verdict'] = label + '（安静时段不报）'; reported.append(et)
            elif et == 'done' and quiet and cfg.get('quiet_skip_done', True):
                w['verdict'] = label + '（安静时段不报）'; reported.append(et)
            elif et == 'done' and w['idle'] is not None and w['idle'] > fresh_max:
                # 轮到报时这一轮已结束很久（多半是后台任务挂满 bg_max_min 才放行）→ 消息已过时，作废
                w['verdict'] = label + '（已过 %g 分钟，过时不报）' % fresh_max; reported.append(et)
            elif (et == 'done' and w['type'] in ('Claude', 'Codex') and w['idle'] is not None
                  and now_ts() - w['idle'] * 60 < enabled_at):
                w['verdict'] = label + '（上线前结束的轮次，不补报）'; reported.append(et)
            else:
                w['verdict'] = '→ 报：' + label; w['event'] = (et, label); events.append(w)
        if w['state'] != 'exited':
            new_known[w['key']] = dict(name=w['name'], type=w['type'], turn=w['turn'], reported=reported,
                                       alive=True, state=w['state'], seen=datetime.now().isoformat(timespec='seconds'))
    if not agy_ok:
        for k, v in known.items():
            if k.startswith('agy:') and k not in new_known: new_known[k] = v

    # 打印判定表
    print('%-34s %-7s %-10s %-9s %s' % ('窗口', '类型', '状态', '空闲', '判定 | 依据'))
    for w in sorted(wins, key=lambda x: (x['type'], x['name'])):
        print('%-34s %-7s %-10s %-9s %s | %s' % (w['name'][:34], w['type'], w['state'], fmt_idle(w['idle']),
                                                 w.get('verdict', '-'), w['basis']))
        if w.get('last_msg'): print('    最后消息: ' + clean_text(w['last_msg'])[:150])

    fb = [w for w in events if w['event'][0] == 'feedback']
    dn = [w for w in events if w['event'][0] == 'done']
    sp = [w for w in events if w['event'][0] == 'stopped']
    md = None
    if events or a.test:
        title = a.title or ('窗口监控已上线（测试）' if a.test else
                            '窗口监控：' + ' / '.join(x for x in [('%d 个需要反馈' % len(fb)) if fb else '',
                                                                 ('%d 个进度更新' % len(dn)) if dn else '',
                                                                 ('%d 个停了' % len(sp)) if sp else ''] if x))
        parts = ['# ' + title, '']
        for w in fb + dn + sp:
            et, elabel = w['event']
            parts += fmt_event(w, et, elabel)
        if a.test:
            parts += ['---', '**当前全部窗口判定**（空闲≥%g 分钟报停了；%s）' % (
                cfg['idle_min'], '安静时段 %d:00~%d:00 只报需要反馈' % (cfg['quiet_start'], cfg['quiet_end']) if cfg['quiet'] else '无安静时段'), '']
            for w in sorted(wins, key=lambda x: (x['type'], x['name'])):
                parts.append('- %s（%s）：%s，空闲 %s' % (w['name'], w['type'], w['state'], fmt_idle(w['idle'])))
        md = '\n'.join(parts)
        print('\n==== 钉钉消息 ====\n' + md)

    if a.dry_run:
        print('\n[dry-run] 未发送、未写状态'); return 0

    sent_ok = True
    if md:
        os.makedirs(STATE_DIR, exist_ok=True)
        mdp = os.path.join(STATE_DIR, 'last_message.md')
        io.open(mdp, 'w', encoding='utf-8').write(md)
        r = subprocess.run([py_console(), DINGTALK, mdp, '--title', md.splitlines()[0][2:]],
                           capture_output=True, timeout=120, creationflags=NO_WINDOW)
        out = r.stdout.decode('utf-8', 'replace') + r.stderr.decode('utf-8', 'replace')
        print('\n==== self_channel.py 返回 (exit %d) ====\n%s' % (r.returncode, out.strip()[-600:]))
        sent_ok = r.returncode == 0
        log('发送 %s：%d 反馈 / %d 进度 / %d 停了 exit=%d' % (md.splitlines()[0], len(fb), len(dn), len(sp), r.returncode))
        for w in events:  # 12-09：逐条记是哪个窗口、凭什么报、隔了多久，方便以后查「为什么晚 / 为什么报」
            log('  事件 [%s] %s（%s）空闲 %s | %s' % (TAG_MAP.get(w['event'][0]), w['name'], w['type'], fmt_idle(w['idle']), w['basis']))
    if sent_ok:
        for w in events:
            if w['key'] in new_known: new_known[w['key']]['reported'].append(w['event'][0])
    # 发送失败 → 不记已报，下次重试
    state = dict(windows=new_known, last_run=datetime.now().isoformat(timespec='seconds'), done_enabled_at=enabled_at)
    os.makedirs(STATE_DIR, exist_ok=True)
    tmp = STATE_FILE + '.tmp'
    io.open(tmp, 'w', encoding='utf-8').write(json.dumps(state, ensure_ascii=False, indent=1))
    os.replace(tmp, STATE_FILE)
    if not md: log('扫描 %d 个窗口，无新事件' % len(wins))
    return 0 if sent_ok else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        import traceback
        log('异常: ' + traceback.format_exc())
        raise
