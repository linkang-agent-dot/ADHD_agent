"""Collect frozen-build/remote receipts without claiming Unity runtime validation."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
UI = 'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
targets = {}
receipts = []
logs = []
for tag, target in [('master', 'master'), ('df', 'dev_festival')]:
    wt = Path(f'D:/X3Worktrees/cardbook-handbook-click-{tag}-20261120')
    src = wt / UI
    sha = subprocess.check_output(['git', '-C', str(wt), 'rev-parse', 'HEAD']).decode().strip()
    tree = subprocess.check_output(['git', '-C', str(wt), 'rev-parse', 'HEAD^{tree}']).decode().strip()
    branch = subprocess.check_output(['git', '-C', str(wt), 'branch', '--show-current']).decode().strip()
    remote_line = subprocess.check_output(['git', '-C', str(wt), 'ls-remote', 'origin', f'refs/heads/{branch}']).decode().strip()
    assert remote_line.split()[0] == sha
    pending = subprocess.check_output(['git', '-C', str(wt), 'log', f'origin/{branch}..HEAD', '--oneline']).decode().strip()
    assert not pending
    build = Path(f'D:/HandbookClick_20261120/{tag}')
    result = json.loads((build / 'result.json').read_text(encoding='utf-8'))
    assert result['tree'] == tree and result['exit_code'] == 0 and result['errors'] == []
    frozen_src = build / 'src' / UI
    frozen_hash = result['sources'][str(Path(UI))]
    assert hashlib.sha256(frozen_src.read_bytes()).hexdigest() == frozen_hash
    assert frozen_src.read_text(encoding='utf-8') == src.read_text(encoding='utf-8')
    log = (build / 'compile.log').read_text(encoding='utf-8')
    shutil.copy2(build / 'compile.log', ROOT / f'compile-{tag}.log')
    logs.append(f'[{tag}] exit=0 errors=0\n' + log)
    targets[str(src)] = hashlib.sha256(src.read_bytes()).hexdigest()
    mr = json.loads((ROOT / f'mr-{tag}-readback.json').read_text(encoding='utf-8'))
    assert mr['sha'] == sha and mr['source_branch'] == branch and mr['target_branch'] == target
    assert mr['state'] == 'opened' and mr.get('merged_at') is None
    diff = json.loads((ROOT / f'mr-{tag}-diffs.json').read_text(encoding='utf-8'))
    assert len(diff) == 1 and diff[0]['new_path'] == UI
    effect = subprocess.run([sys.executable, '-X', 'utf8', 'C:/ADHD_agent/KB/方法论/tools/x3_mr_effect_check.py',
        '--base', sha + '~1', '--head', sha, '--target', target, '--no-jenkins'], capture_output=True)
    (ROOT / f'effect-{tag}.md').write_bytes(effect.stdout + effect.stderr)
    assert effect.returncode == 0
    receipts.append({'target': target, 'worktree': str(wt), 'branch': branch, 'commit': sha, 'tree': tree,
        'mr': mr['iid'], 'url': mr['web_url'], 'remote_verified': remote_line,
        'unpublished_commits': 0, 'sources': result['source_count'], 'build_exit': 0,
        'errors': 0, 'warnings': len(re.findall(r'\bwarning CS\d+', log)), 'build_log': str(build / 'compile.log'),
        'raw_source_sha256': targets[str(src)], 'frozen_source_sha256': frozen_hash,
        'mr_diff_files': 1, 'added_lines': 3, 'deleted_lines': 0, 'runtime_tested': False})
(ROOT / 'build-combined.log').write_text('\n'.join(logs), encoding='utf-8')
(ROOT / 'delivery_receipt.json').write_text(json.dumps({'at': datetime.now(timezone.utc).isoformat(),
    'receipts': receipts, 'runtime': 'not tested; no shared Unity access taken', 'merged': False, 'dlc_published': False}, ensure_ascii=False, indent=2), encoding='utf-8')
path = ROOT / 'gui-evidence.json'
manifest = json.loads(path.read_text(encoding='utf-8'))
manifest['targets'] = targets
manifest['build'] = {'status': 'pass', 'exit_code': 0, 'path': str(ROOT / 'build-combined.log')}
manifest['runtime_blocker'] = 'Task permits untested MR if shared Unity cannot be occupied; no separate device/editor with this revision is available in this task. Runtime remains unverified, not GUI-complete.'
path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(receipts, ensure_ascii=False))
