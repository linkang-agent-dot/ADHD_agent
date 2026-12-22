"""Read-only nightly worktree evidence; never commits, restores, pushes or deletes.

Uses metadata only for age/size, disables Git optional index writes, and does not
follow reparse points. Candidate means needs review, never authorization to delete.
Run: python -X utf8 worktree_safety_inventory.py
"""
import collections
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ROOTS = [r'C:\x3-project', r'C:\X3\gdconfig', r'C:\ADHD_agent']
NOW = dt.datetime.now().astimezone()
CUTOFF = NOW.timestamp() - 86400
OUT = Path(r'C:\ADHD_agent\CodexMemory\logs\worktree-cleanup') / NOW.strftime('%Y%m%d-%H%M%S-inventory')
OUT.mkdir(parents=True, exist_ok=False)
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')

def run(args, timeout=300):
    p = subprocess.run(args, capture_output=True, env=ENV, timeout=timeout)
    return {'rc': p.returncode, 'out': p.stdout.decode('utf-8', 'replace'), 'err': p.stderr.decode('utf-8', 'replace')}

def git(path, *args):
    return run(['git', '-c', 'core.quotepath=false', '-C', str(path), *args])

def norm(p):
    return os.path.normcase(os.path.abspath(p))

def metadata(path, stop_on_recent=False):
    result = {'bytes': 0, 'files': 0, 'recent': None, 'errors': [], 'reparse': []}
    stack = [str(path)]
    while stack:
        current = stack.pop()
        try:
            st = os.stat(current, follow_symlinks=False)
            if st.st_file_attributes & 1024:
                result['reparse'].append(current)
                continue
            if st.st_mtime >= CUTOFF and result['recent'] is None:
                result['recent'] = {'path': current, 'mtime': dt.datetime.fromtimestamp(st.st_mtime).astimezone().isoformat()}
                if stop_on_recent:
                    return result
            if os.path.isdir(current):
                with os.scandir(current) as entries:
                    stack.extend(e.path for e in entries)
            else:
                result['bytes'] += st.st_size
                result['files'] += 1
        except OSError as e:
            result['errors'].append(str(e))
    return result

data = {'time': NOW.isoformat(), 'free_before': shutil.disk_usage('C:/').free, 'roots': {}, 'worktrees': [], 'unregistered': []}
proc = run(['pwsh', '-NoProfile', '-Command', 'Get-CimInstance Win32_Process | Select-Object ProcessId,Name,CommandLine,ExecutablePath | ConvertTo-Json -Depth 3'])
processes = json.loads(proc['out']) if proc['rc'] == 0 else []
data['process_query_rc'] = proc['rc']
for root in ROOTS:
    if not Path(root).is_dir():
        data['roots'][root] = {'rc': None, 'out': '', 'err': '路径不存在；已检查，跳过旧主仓'}
        continue
    listing = git(root, 'worktree', 'list', '--porcelain')
    data['roots'][root] = listing
    if listing['rc']:
        continue
    for block in listing['out'].strip().split('\n\n'):
        fields = dict(line.strip().split(' ', 1) if ' ' in line.strip() else (line.strip(), True) for line in block.splitlines())
        if 'worktree' not in fields:
            continue
        path = fields['worktree']
        rec = {'root': root, 'path': path, 'head': fields.get('HEAD'), 'branch': str(fields.get('branch', '(detached)')).removeprefix('refs/heads/'), 'reasons': [], 'registration': fields}
        is_main = norm(path) in [norm(r) for r in ROOTS]
        if is_main:
            rec['reasons'].append('主仓，永久保留')
        if not norm(path).startswith('c:'):
            rec['reasons'].append('非C盘，不属于本轮清理范围；仅登记，不扫描')
            data['worktrees'].append(rec)
            continue
        if not Path(path).exists():
            rec['reasons'].append('注册路径不存在，不能确认文件状态')
            data['worktrees'].append(rec)
            continue
        if not is_main:
            rec['metadata'] = metadata(path, stop_on_recent=True)
            if rec['metadata']['recent']:
                rec['reasons'].append('最近24小时内有写入')
            if rec['metadata']['errors'] or rec['metadata']['reparse']:
                rec['reasons'].append('元数据检查不完整或存在重解析点，保留')
        matches = []
        needle = path.lower().replace('\\', '/').rstrip('/')
        for p in processes:
            hay = ((p.get('CommandLine') or '') + ' ' + (p.get('ExecutablePath') or '')).lower().replace('\\', '/')
            if needle in hay:
                matches.append({'pid': p['ProcessId'], 'name': p['Name']})
        rec['processes'] = matches
        if matches:
            rec['reasons'].append('运行中进程引用路径')
        if proc['rc']:
            rec['reasons'].append('进程查询失败')
        if 'locked' in fields:
            rec['reasons'].append('注册项已锁定: ' + str(fields['locked']))
        # An incomplete nested worktree can silently inherit its parent's Git
        # status. A successful Git exit code does not establish worktree identity.
        top = git(path, 'rev-parse', '--show-toplevel')
        rec['identity'] = top
        if top['rc'] or norm(top['out'].strip()) != norm(path):
            rec['reasons'].append('Git真实顶层与注册路径不一致，禁止使用父仓状态')
            data['worktrees'].append(rec)
            print(json.dumps({'path': path, 'reasons': rec['reasons']}, ensure_ascii=False), flush=True)
            continue
        gd = git(path, 'rev-parse', '--absolute-git-dir')
        rec['midstate'] = []
        if gd['rc'] == 0:
            for marker in ['MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'REBASE_HEAD', 'rebase-merge', 'rebase-apply', 'sequencer', 'BISECT_LOG', 'index.lock']:
                if (Path(gd['out'].strip()) / marker).exists():
                    rec['midstate'].append(marker)
        else:
            rec['reasons'].append('无法解析git目录')
        if rec['midstate']:
            rec['reasons'].append('存在Git中间态或锁')
        status = git(path, 'status', '--porcelain=v1', '-uall')
        prefix = f'{len(data["worktrees"]):02d}'
        (OUT / f'{prefix}-status.txt').write_text(status['out'] + status['err'], encoding='utf-8')
        rec['status_rc'] = status['rc']
        lines = status['out'].splitlines()
        rec['status_count'] = len(lines)
        rec['status_codes'] = dict(collections.Counter(line[:2] for line in lines))
        rec['status_sample'] = lines[:12]
        if status['rc']:
            rec['reasons'].append('git status失败')
        elif len(lines) > 50:
            rec['reasons'].append('改动超过50项，未证明全部属于获准噪音，需人工处理')
        elif lines:
            rec['reasons'].append('有未提交改动；若无其它保留条件，需逐项语义审查')
        rec['conflicts'] = sum(1 for line in lines if line[:2] in ['DD', 'AU', 'UD', 'UA', 'DU', 'AA', 'UU'])
        if rec['conflicts']:
            rec['reasons'].append('存在未解决冲突')
        if not is_main and not rec.get('metadata', {}).get('recent'):
            for label, args in [('full-status', ['status', '-uall']), ('diff', ['diff', '--stat']), ('staged-diff', ['diff', '--cached', '--stat']), ('log', ['log', '-5', '--format=%H %s'])]:
                result = git(path, *args)
                (OUT / f'{prefix}-{label}.txt').write_text(result['out'] + result['err'], encoding='utf-8')
        data['worktrees'].append(rec)
        print(json.dumps({k: rec.get(k) for k in ['path', 'status_count', 'status_codes', 'midstate', 'reasons']}, ensure_ascii=False), flush=True)
registered = {norm(w['path']) for w in data['worktrees']}
for parent in [Path('C:/'), Path(r'C:\ADHD_agent\worktrees')]:
    if not parent.is_dir():
        continue
    for p in parent.iterdir():
        if not p.is_dir() or norm(p) in registered:
            continue
        if parent == Path('C:/') and not (p.name.startswith(('x3-', 'x3p-wt-')) or (p / '.git').exists() or p.name == 'temp_dev'):
            continue
        if p.name.lower() == 'x3':
            continue
        rec = {'path': str(p), 'git_marker': 'file' if (p / '.git').is_file() else 'directory' if (p / '.git').is_dir() else 'none', 'metadata': metadata(p), 'reason': '未在三主仓注册；仅统计体积，禁止递归删除'}
        data['unregistered'].append(rec)
(OUT / 'inventory.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
print('EVIDENCE=' + str(OUT), flush=True)
