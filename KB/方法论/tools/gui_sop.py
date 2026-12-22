"""GUI evidence ledger and scoped hooks. Pillow verifies image decoding; no UI/network writes."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

SOP = 'C:/ADHD_agent/KB/方法论/GUI开发与验收SOP.md'
STORE = Path(os.environ.get('GUI_SOP_STATE_ROOT', 'C:/ADHD_agent/CodexMemory/gui-sop'))
ENABLED = Path(__file__).with_name('gui_sop.enabled.json')
GUI = re.compile(r'(?<![A-Za-z])(?:GUI|UI|Unity|prefab|CSS|React|Vue|Tkinter|WPF|SwiftUI)(?![A-Za-z])|界面|页面|网页|网站|登录页|详情页|首页|弹窗|前端|底栏|页签|按钮|超框|选中态|压暗|布局', re.I)
META = re.compile(r'规范|SOP|工作流|复盘|流程怎么|怎么确保|怎么落地|记录.*教训', re.I)
CLAIM = re.compile(r'已(?:全部)?(?:完成|修复)|修好了|全部通过|验收通过|修复完成|\b(?:done|fixed|completed)\b', re.I)
NEGATIVE = re.compile(r'未|没|尚|待|不能|不算|不代表|not|pending', re.I)
RELEASE = re.compile(r'先别|暂停|停止|取消|别做|停下|\b(?:pause|stop|cancel)\b', re.I)
RESUME = re.compile(r'继续|恢复|\bresume\b', re.I)
MARK = '[GUI_SOP]'
TOOL = 'python C:/ADHD_agent/KB/方法论/tools/gui_sop.py'
ROLES = ('dispatcher', 'implementer')
GUI_EXT = r'prefab|uxml|uss|xaml|qml|css|scss|html|tsx|jsx|vue'
REPORT_DIR = re.compile(r'(?:^|[/=])KB/(?:产出-[^/]+|_自动流水)/', re.I)
REPORT_NAME = re.compile(r'报告|汇总|对比|审查|复盘|周报|日报|回归|(?<![a-z])(?:report|summary|comparison|review)s?(?![a-z])', re.I)
AUDIT = 'role_audit.jsonl'


def ledger_hint(sid):
    sid = sid or '<会话ID>'
    return ('本会话的GUI任务已激活但还没有验收记录(manifest)。'
        '若本会话要改界面：' + TOOL + ' begin --session-id ' + sid + ' --manifest <任务目录/gui-evidence.json> --name <任务> --view <页/状态>；'
        '若本会话确实只派单/验收/写报告、自己不改任何界面（须由用户或leader确认，改过界面的会话禁止声明，声明会写审计日志）：'
        + TOOL + ' role --session-id ' + sid + ' --role dispatcher --reason <谁确认的+原因>；'
        '用户也可以直接说「暂停GUI任务」。SOP=' + SOP)


def load_state(pointer):
    if not pointer.exists():
        return {}
    try:
        state = read(pointer)
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def explicit_ui_file_write(event):
    """A real UI file written through an edit/write tool (not a Bash content heuristic), excluding report HTML."""
    name = str(event.get('tool_name', '')).lower()
    if not any(t in name for t in ['apply_patch', 'edit', 'write']):
        return False
    return any(re.search(r'\.(?:' + GUI_EXT + r')$', p, re.I) and not report_html(p) for p in write_paths(event))


def report_html(path):
    """An .html under KB/产出-*, KB/_自动流水 or with a report-like file name is a report, not a GUI."""
    norm = str(path).replace('\\', '/')
    if not re.search(r'\.html?$', norm, re.I):
        return False
    return bool(REPORT_DIR.search(norm) or REPORT_NAME.search(norm.rsplit('/', 1)[-1]))


def report_only_write(event):
    """True when every GUI-looking file this tool call touches is a report HTML and no strong signal exists."""
    if layout_write(event, require_strong=True):
        return False
    name = str(event.get('tool_name', '')).lower()
    if any(t in name for t in ['apply_patch', 'edit', 'write']):
        paths = [p for p in write_paths(event) if re.search(r'\.(?:' + GUI_EXT + r')$', p, re.I)]
    else:
        inp = event.get('tool_input', {})
        raw = inp if isinstance(inp, str) else json.dumps(inp, ensure_ascii=False)
        raw = raw.replace('\\\\', '/').replace('\\', '/')
        paths = re.findall(r'[^\s\'"<>|;()]+\.(?:' + GUI_EXT + r')\b', raw, re.I)
    return bool(paths) and all(report_html(p) for p in paths)


def implementation_request(prompt):
    if META.search(prompt) or re.search(r'只读|不改|不要修改|不动代码|仅讨论|只讨论|先只聊|讨论.*方案|解释|文档模板', prompt):
        return False
    return bool(GUI.search(prompt) and re.search(r'修|改|做|搭|实现|创建|增加|添加|优化|调整|问题|BUG|超框|不对|不统一|build|fix|implement', prompt, re.I))


def pause_request(prompt):
    # Bind a pause to its own clause/object, never to a later "continue UI" clause.
    for clause in re.split(r'[，,;；。]', prompt):
        for match in RELEASE.finditer(clause):
            obj = clause[match.end():].strip()
            if re.match(r'录屏|录像|录制|截图|取证|服务器|服务|发布|提交', obj):
                continue
            if not obj or re.match(r'GUI|UI|界面|页面|布局|修改|实现|开发|修复|工作|任务|这个|本任务|这项|一切|全部|做|干|了|一下|片刻|一会儿?|会儿|稍等|暂时|[一二三四五六七八九十几\d]+\s*(?:秒|分钟|小时)', obj, re.I):
                return True
    return False


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(tmp, path)


def enforcement_enabled():
    if os.environ.get('GUI_SOP_ENFORCE') == '1':
        return True  # Explicit isolated-test override; not set in installed hooks.
    if ENABLED.is_file():
        try:
            marker = read(ENABLED)
            return marker.get('enabled') is True and marker.get('validated_script_sha256') == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        except (OSError, ValueError, AttributeError):
            pass
    return False


def session_path(sid):
    return STORE / (hashlib.sha256(sid.encode()).hexdigest() + '.json')


def file_path(value, base):
    p = Path(value)
    return p if p.is_absolute() else base / p


def check(manifest, phase='finish'):
    try:
        return _check(manifest, phase)
    except Exception as exc:
        # Validation errors must never turn into a successful completion.
        return ['evidence validation failed: ' + type(exc).__name__ + ': ' + str(exc)]


def _check(manifest, phase='finish'):
    """Return errors rather than turn missing files into a false success."""
    path = Path(manifest)
    try:
        m = read(path)
        if not isinstance(m, dict):
            return ['evidence manifest must be an object']
        started = datetime.fromisoformat(m['started_at']).timestamp()
    except (OSError, ValueError, TypeError, KeyError):
        return ['evidence manifest absent or invalid']
    base = path.parent
    errors = []
    types = {'targets': dict, 'views': list, 'runtime': list, 'build': dict}
    for key, typ in types.items():
        if not isinstance(m.get(key), typ):
            errors.append(key + ': invalid schema type')
    if errors:
        return errors
    if any(not isinstance(v, str) or not v for v in m['views']):
        return ['views: each view must be a nonempty string']
    if any(not isinstance(r, dict) for r in m['runtime']):
        return ['runtime: each result must be an object']
    if any(not isinstance(k, str) or not isinstance(v, str) for k, v in m['targets'].items()):
        return ['targets: paths and hashes must be strings']
    if m.get('recording') is not None and not isinstance(m['recording'], dict):
        return ['recording: invalid schema type']

    def artifact(value, label, fresh=True):
        if not isinstance(value, str) or not value:
            errors.append(label + ': missing path')
            return None
        p = file_path(value, base)
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(label + ': absent/empty ' + str(p))
            return None
        if fresh and p.stat().st_mtime + 1 < started:
            errors.append(label + ': stale evidence')
        return p

    inspection = artifact(m.get('inspection'), 'inspection')
    if inspection:
        try:
            data = read(inspection)
            if not isinstance(data, dict) or not isinstance(data.get('references'), list) or not isinstance(data.get('nodes'), list):
                return ['inspection: invalid schema type']
            planned = data.get('targets')
            if not isinstance(planned, list) or not planned or any(not isinstance(t, str) or not t for t in planned):
                errors.append('inspection: declare the exact target files inspected/planned')
            refs = data.get('references', [])
            if not refs:
                errors.append('inspection: no existing reference identified')
            for ref in refs:
                artifact(ref, 'reference', fresh=False)
            nodes = data.get('nodes', [])
            if not nodes:
                errors.append('inspection: no observed nodes')
            for node in nodes:
                if not isinstance(node, dict):
                    errors.append('inspection: node must be an object')
                    continue
                for key in ['path', 'parent_chain', 'layout_owner', 'layout', 'binding_review']:
                    if not node.get(key):
                        errors.append('inspection node missing ' + key)
                if not isinstance(node.get('parent_chain'), list) or not isinstance(node.get('layout'), dict):
                    errors.append('inspection: parent_chain must be a list and layout a property dictionary')
        except (ValueError, TypeError, AttributeError) as exc:
            errors.append('inspection: invalid data ' + str(exc))
    if phase == 'inspect':
        return errors

    targets = m.get('targets', {})
    source_time = 0
    if not targets:
        errors.append('targets: no source fingerprints')
    if inspection:
        planned = read(inspection).get('targets', [])
        normalized = {os.path.normcase(str(file_path(t, base).resolve())) for t in planned}
        for name in targets:
            if os.path.normcase(str(file_path(name, base).resolve())) not in normalized:
                errors.append('accepted source not covered by inspection: ' + name)
    for name, expected in targets.items():
        p = artifact(name, 'target', fresh=False)
        if p:
            source_time = max(source_time, p.stat().st_mtime)
        if p and hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            errors.append('target changed since acceptance: ' + name)
    build = m.get('build') or {}
    if build.get('status') == 'pass':
        artifact(build.get('path'), 'build log')
        if build.get('exit_code') != 0:
            errors.append('build: missing successful exit code')
    elif build.get('status') != 'not_applicable' or not build.get('reason'):
        errors.append('build: need passing log or explicit not-applicable reason')
    views = m.get('views', [])
    if not views or len(views) != len(set(views)):
        errors.append('coverage: views must be nonempty and unique')
    runtime = m.get('runtime', [])
    for view in views:
        matches = [r for r in runtime if isinstance(r, dict) and r.get('view') == view]
        if len(matches) != 1:
            errors.append('runtime: need one reviewed result for ' + view)
            continue
        row = matches[0]
        shot = artifact(row.get('screenshot'), 'screenshot ' + view)
        if shot:
            try:
                from PIL import Image
                with Image.open(shot) as im:
                    if im.format not in ['PNG', 'JPEG', 'WEBP']:
                        raise ValueError('unsupported image')
                    im.verify()
            except (ImportError, OSError, ValueError, SyntaxError):
                errors.append(view + ': screenshot is not a decodable PNG/JPEG/WebP image')
            if shot.stat().st_mtime + 0.001 < source_time:
                errors.append(view + ': capture predates latest source modification')
        if not isinstance(row.get('checks'), dict):
            errors.append(view + ': invalid checks schema')
            continue
        for key in ['bounds', 'text', 'resources', 'interaction_states']:
            if row.get('checks', {}).get(key) is not True:
                errors.append(view + ': unchecked/failed ' + key)
        if not targets or row.get('tested_targets') != targets:
            errors.append(view + ': tested source version mismatch')
    if m.get('recording_required'):
        rec = m.get('recording') or {}
        video = artifact(rec.get('path'), 'recording')
        if rec.get('capture_kind') != 'continuous' or rec.get('reviewed') is not True:
            errors.append('recording: continuous capture and visual review required')
        if video:
            try:
                r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                    '-show_entries', 'stream=codec_type:format=duration', '-of', 'json', str(video)],
                    capture_output=True, timeout=15)
                info = json.loads(r.stdout)
                if r.returncode or not info.get('streams') or float(info.get('format', {}).get('duration', 0)) <= 0:
                    errors.append('recording: no readable video stream')
            except (OSError, ValueError, subprocess.TimeoutExpired):
                errors.append('recording: ffprobe verification failed')
    return errors


def write_paths(event):
    inp = event.get('tool_input', {})
    if isinstance(inp, dict):
        patch = str(inp.get('command') or inp.get('patch') or inp.get('input') or '')
        paths = [str(inp[k]) for k in ['file_path', 'path'] if inp.get(k)]
    else:
        patch, paths = str(inp), []
    paths.extend(re.findall(r'^\*\*\* (?:Add|Update|Delete) File: ([^\r\n]+)', patch, re.M))
    return paths


def layout_write(event, require_strong=False):
    name = str(event.get('tool_name', '')).lower()
    inp = event.get('tool_input', {})
    raw = inp if isinstance(inp, str) else json.dumps(inp, ensure_ascii=False)
    # Never treat grep, git, a screenshot, or a bare path mention as a layout write.
    if any(t in name for t in ['apply_patch', 'edit', 'write']):
        paths = write_paths(event)
        extensions = 'prefab|uxml|uss|xaml|qml' if require_strong else GUI_EXT
        return any(re.search(r'\.(?:' + extensions + r')$|[/\\](?:UI|Views|Components)[/\\].*\.(?:cs|py|swift)$', p, re.I) for p in paths)
    if 'execute_code' in name or (not require_strong and any(t in name for t in ['bash', 'exec_command', 'shell_command'])):
        if re.search(r'(?:anchoredPosition|sizeDelta|\.style\.[A-Za-z]+|\.setGeometry|\.text(?:Content)?|\.innerHTML|\.fontSize|\.sprite|\.color)\s*(?:=|\()', raw):
            return True
        if not require_strong and re.search(r'Set-Content|WriteAllText|write_text|write_bytes', raw) and re.search(r'\.(?:prefab|uxml|uss|xaml|qml|css|scss|html|tsx|jsx|vue)', raw, re.I):
            return True
    return False


def completion_claim(text):
    # Negated progress statements are not completion. Check clauses independently.
    pattern = re.compile(r'已(?:经)?(?:全部)?(?:完成|修复|修好)|(?:完成|修复|修好)了|修复完成|全部通过|验收通过|\b(?:done|fixed|completed)\b', re.I)
    for s in re.split(r'[。！？!?\n；;,，、]', text):
        match = pattern.search(s)
        if not match:
            continue
        if re.search(r'(?:未|没|没有|不算|不能|不代表|not)\S{0,8}$', s[:match.start()], re.I):
            continue
        stage = r'(?:排查|定位|分析|诊断|代码(?:实现|开发)?|实现|开发|编译|导表|导出|提交|草稿|验收记录文档|build|compile|commit|draft)'
        stage_done = bool(re.search(stage + r'.{0,8}(?:已(?:经)?(?:全部)?完成|完成了|通过|done|completed)', s, re.I) or
                          re.search(r'已(?:经)?(?:全部)?完成(?:GUI|UI|界面|页面|本页|这个页面)?(?:的)?' + stage, s, re.I))
        if stage_done and (not re.search(r'验收|整体|修复完成', s) or '验收记录文档' in s):
            continue  # A compilation/commit milestone is not a GUI completion claim.
        return True
    return False


def response_context(event_name, text):
    return {'hookSpecificOutput': {'hookEventName': event_name, 'additionalContext': text}}


def hook(event):
    sid = str(event.get('session_id') or '')
    if not sid:
        return {}
    pointer = session_path(sid)
    state = load_state(pointer)
    kind = event.get('hook_event_name')
    if kind == 'UserPromptSubmit':
        prompt = str(event.get('prompt') or '')
        if state.get('active') and pause_request(prompt):
            state.update(paused=True)
            write(pointer, state)
            return {}
        if state.get('active') and RESUME.search(prompt) and not re.search(r'讨论|方案|只读|审查|评审|解释', prompt):
            state.update(paused=False)
            write(pointer, state)
        if implementation_request(prompt) and state.get('role') != 'dispatcher':
            if not state.get('active'):
                state = {}  # A new GUI task cannot reuse a completed task's acceptance.
            state.update(active=True, paused=False)
            write(pointer, state)
        if not state.get('active') or state.get('paused'):
            return {}
    elif kind == 'SessionStart':
        if not state.get('active') or state.get('paused'):
            return {}
    elif kind == 'PreToolUse':
        if not layout_write(event):
            return {}
        if not state.get('manifest') and not state.get('paused') and report_only_write(event):
            return {}  # Report HTML (KB/产出-*, KB/_自动流水, 报告/汇总/对比...) without a strong GUI signal.
        dispatcher = state.get('role') == 'dispatcher'
        if not state.get('active'):
            strong = layout_write(event, require_strong=True)
            if not strong and not (dispatcher and explicit_ui_file_write(event)):
                return {}  # HTML can be a report; Bash content heuristics alone never arm or revoke.
            # A declared dispatcher that really writes UI files falls back to the normal rules.
            what = ', '.join(write_paths(event)) or str(event.get('tool_name', ''))
            revoked = {'role_revoked': ('GUI write: ' + what)[:300]} if dispatcher else {}
            state = {}
            state.update(active=True, paused=False, **revoked)
            write(pointer, state)
        if state.get('paused'):
            return {'hookSpecificOutput': {'hookEventName': kind, 'permissionDecision': 'deny',
                'permissionDecisionReason': MARK + ' 用户已暂停GUI任务，不能继续写入布局。'}}
        errors = ['GUI task has no evidence ledger. ' + ledger_hint(sid)] if not state.get('manifest') else check(state['manifest'], 'inspect')
        if not errors and write_paths(event):
            manifest = Path(state['manifest'])
            data = read(manifest)
            inspected = read(file_path(data['inspection'], manifest.parent))
            base = Path(event.get('cwd') or manifest.parent)
            normalize = lambda p: os.path.normcase(str(p.resolve()))
            planned = {normalize(file_path(t, manifest.parent)) for t in inspected['targets']}
            for path in write_paths(event):
                if normalize(file_path(path, base)) not in planned:
                    errors.append('target not covered by inspection: ' + path)
        if errors:
            return {'hookSpecificOutput': {'hookEventName': kind, 'permissionDecision': 'deny',
                'permissionDecisionReason': MARK + ' 先导出布局/绑定并检查inspection，再修改。' + '; '.join(errors[:5]) + ' SOP=' + SOP}}
        return {}
    elif kind == 'Stop':
        if not state.get('active') or state.get('paused'):
            return {}
        text = str(event.get('last_assistant_message') or '')
        if not text and event.get('transcript_path'):
            p = Path(event['transcript_path'])
            if p.is_file():
                with p.open('rb') as f:
                    f.seek(max(0, p.stat().st_size - 100000))
                    tail = f.read().decode('utf-8', 'replace').splitlines()
                for line in reversed(tail):
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
                    d = row.get('payload', row)
                    if d.get('role') == 'assistant' and d.get('type') == 'message' and d.get('channel') == 'final':
                        text = '\n'.join(c.get('text', '') for c in d.get('content', []))
                        break
                    if row.get('type') == 'assistant':
                        text = '\n'.join(c.get('text', '') for c in row.get('message', {}).get('content', []) if c.get('type') == 'text')
                        break
        if completion_claim(text):
            errors = ['no evidence ledger. ' + ledger_hint(sid)] if not state.get('manifest') else check(state['manifest'])
            if errors:
                return {'decision': 'block', 'reason': MARK + ' 缺验收证据，不能报GUI完成：' + '; '.join(errors[:6])}
        return {}
    else:
        return {}
    return response_context(kind, MARK + ' 本会话GUI任务必须读 ' + SOP +
        '\n先查案例/布局/绑定→批量修改→全部受影响页实机自验；不要截图试坐标、逐步起bridge。'
        '\n若未建记录：python C:/ADHD_agent/KB/方法论/tools/gui_sop.py begin --session-id ' + sid +
        ' --manifest <任务目录/gui-evidence.json> --name <任务> --view <页/状态>；完成前check/complete。进度不等于完成。')


def declare_role(sid, role, reason):
    reason = reason.strip()
    if not reason:
        raise SystemExit('--reason must not be empty')
    pointer = session_path(sid)
    state = load_state(pointer)
    now = datetime.now(timezone.utc).isoformat()
    if role == 'dispatcher':
        refusal = None
        if state.get('active') and state.get('manifest'):
            # A task with a real ledger is real GUI work: finish or pause it, never declare it away.
            refusal = ('本会话有带验收记录的GUI任务进行中(' + state['manifest'] +
                ')，请先complete，或由用户说「暂停GUI任务」，不能用role声明绕过。')
        elif state.get('active') and state.get('role_revoked'):
            # This session already wrote UI files after a declaration: it is implementing, not dispatching.
            refusal = ('本会话在声明dispatcher后写过界面文件(' + state['role_revoked'] +
                ')，不能再次声明；请begin建验收记录，或由用户说「暂停GUI任务」。')
        if refusal:
            print(json.dumps({'ok': False, 'error': refusal}, ensure_ascii=False))
            return 1
        cleared = bool(state.get('active'))
        state.update(active=False, paused=False, role='dispatcher', role_reason=reason, role_at=now)
        state.pop('manifest', None)
        state.pop('role_revoked', None)
        if cleared:
            state['cleared_activation_at'] = now
    else:
        cleared = False
        state.pop('role', None)
        state.update(role_reason=reason, role_at=now)
    write(pointer, state)
    try:  # Append-only audit trail for weekly review of who declared what.
        STORE.mkdir(parents=True, exist_ok=True)
        with (STORE / AUDIT).open('a', encoding='utf-8') as f:
            f.write(json.dumps({'at': now, 'session_id': sid, 'role': role, 'reason': reason,
                'cleared_activation': cleared}, ensure_ascii=False) + '\n')
    except OSError:
        pass
    print(json.dumps({'ok': True, 'session_state': state}, ensure_ascii=False))
    return 0


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='command', required=True)
    sub.add_parser('hook')
    begin = sub.add_parser('begin')
    begin.add_argument('--session-id', required=True)
    begin.add_argument('--manifest', type=Path, required=True)
    begin.add_argument('--name', required=True)
    begin.add_argument('--view', action='append', required=True)
    chk = sub.add_parser('check')
    chk.add_argument('--manifest', type=Path, required=True)
    chk.add_argument('--phase', choices=['inspect', 'finish'], default='finish')
    done = sub.add_parser('complete')
    done.add_argument('--session-id', required=True)
    role = sub.add_parser('role', help='declare a non-implementation (dispatcher) session, or revert to implementer')
    role.add_argument('--session-id', required=True)
    role.add_argument('--role', choices=ROLES, required=True)
    role.add_argument('--reason', required=True)
    args = ap.parse_args()
    if args.command == 'hook':
        try:
            result = hook(json.loads(sys.stdin.buffer.read().decode('utf-8')))
        except Exception as exc:
            # Never deadlock unrelated work on a broken hook; surface the failure.
            print(MARK + ' hook error: ' + str(exc), file=sys.stderr)
            result = {}
        enforced = enforcement_enabled()
        blocking = result.get('decision') == 'block' or result.get('hookSpecificOutput', {}).get('permissionDecision') == 'deny'
        if blocking and not enforced:
            print(MARK + ' observation mode: would block; enforcement not enabled', file=sys.stderr)
            result = {}
        if result:
            print(json.dumps(result, ensure_ascii=True))
        return 0
    if args.command == 'begin':
        if args.manifest.exists():
            raise SystemExit('Manifest already exists; inspect/resume it instead of overwriting evidence')
        write(args.manifest, {'schema_version': 1, 'name': args.name,
            'started_at': datetime.now(timezone.utc).isoformat(), 'views': args.view,
            'inspection': '', 'targets': {}, 'build': {}, 'runtime': [], 'recording_required': False})
        write(session_path(args.session_id), {'active': True, 'paused': False,
            'manifest': str(args.manifest.resolve())})
        print(args.manifest)
        return 0
    if args.command == 'role':
        return declare_role(args.session_id, args.role, args.reason)
    if args.command == 'complete':
        pointer = session_path(args.session_id)
        state = load_state(pointer)
        if not state.get('manifest'):
            msg = ledger_hint(args.session_id) if state.get('active') else '本会话没有进行中的GUI任务，不需要complete。'
            print(json.dumps({'passed': False, 'errors': [msg]}, ensure_ascii=False))
            return 1
        errors = check(state['manifest'])
        if not errors:
            state.update(active=False, completed_at=datetime.now(timezone.utc).isoformat())
            write(session_path(args.session_id), state)
    else:
        errors = check(args.manifest, args.phase)
    print(json.dumps({'passed': not errors, 'errors': errors}, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
