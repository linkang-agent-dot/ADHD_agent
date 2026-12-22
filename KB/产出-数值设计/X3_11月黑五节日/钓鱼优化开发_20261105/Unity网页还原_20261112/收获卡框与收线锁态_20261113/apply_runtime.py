"""Apply this user-approved review batch; keep the original dev recovery point."""
from pathlib import Path
import sys, json, time, hashlib, shutil, re

sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
import x3_branch_trial as trial
sys.path.insert(0, 'C:/x3-project/.agents/skills/DebugUtils/scripts')
from client import http_post

case = Path(__file__).parent
wt = Path('E:/x3p-wt-fishing-review-fixes-20261113')
repo = Path('C:/x3-project')
run = Path('E:/X3FishingReopen_20261113_100206')
export = json.loads((case / 'export-ascii-command.json').read_text(encoding='utf-8'))
assert export['exit'] == 0, 'Official config export must pass first'
assert json.loads((case / 'build/command.json').read_text(encoding='utf-8'))['exit'] == 0
assert trial.git(repo, 'branch', '--show-current').decode().strip() == 'local/fishing-review-20261113_100206'
inspection = json.loads((case / 'inspection.json').read_text(encoding='utf-8'))
files = [(Path(p), repo / Path(p).relative_to(wt)) for p in inspection['targets']]
for row in json.loads((case / 'media-registration.json').read_text(encoding='utf-8')):
    p = wt / 'client' / row['path']
    files.append((Path(str(p) + '.meta'), repo / Path(str(p) + '.meta').relative_to(wt)))
snapshot_path = run / 'baseline/snapshot.json'
snapshot = trial.read(snapshot_path)
reward = Path(export['output']) / 'ProtoGen/Reward.bytes'
assert reward.is_file()
runtime_roots = [x for x in snapshot['runtime_roots'] if x.endswith('ProtoGen')]
assert len(runtime_roots) == 4, runtime_roots
for rel in runtime_roots:
    files.append((reward, repo / rel / 'Reward.bytes'))

# Preserve original-dev bytes if a newly affected path was not in the original
# branch diff. New media paths are recorded as absent and restored as absent.
targets = {dst.relative_to(repo).as_posix() for _, dst in files}
targets.update(rel + '/AllTableDataMd5.txt' for rel in runtime_roots)
added = []
for rel in sorted(targets):
    if rel in snapshot['files']:
        continue
    p = trial.safe(repo, rel)
    sha = trial.digest(p)
    snapshot['files'][rel] = sha
    if sha is not None:
        original = run / 'baseline/original' / rel
        original.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, original)
        assert trial.digest(original) == sha
    added.append({'path': rel, 'original_sha256': sha})
trial.save(snapshot_path, snapshot)
(case / 'recovery-scope-added.json').write_text(json.dumps(added, ensure_ascii=False, indent=2), encoding='utf-8')

b = Bridge(port=6401, timeout=40)
def cs(code):
    r = b.send({'type': 'execute_code', 'params': {'action': 'execute', 'safety_checks': False, 'code': code}})
    assert r.get('result', {}).get('success'), r
    return r['result']['data'].get('result')

held = False
def editor(kind, member, args=None, typ='UnityEditor.EditorApplication'):
    payload = {'type': typ, 'member': member, 'kind': kind}
    if args is not None:
        payload['args'] = args
    result = http_post('http://127.0.0.1:21891/invoke', payload, timeout=20)
    assert result.get('ok'), result
    return result.get('result')

try:
    if editor('get', 'isPlaying'):
        assert cs('return Logic.G.PlayerID.ToString();') == '32660'
        editor('set', 'isPlaying', [False])
        print('Exit Play requested', flush=True)
    for _ in range(40):
        if not editor('get', 'isPlaying'):
            break
        time.sleep(1)
    else:
        raise RuntimeError('Cannot leave Play')
    # The first acknowledged Play exit was followed by an unacknowledged owned
    # LockReloadAssemblies request. Do not acquire another recursive lock. Use
    # static HTTP calls so the C# execute tool need not load an assembly while held.
    if editor('call', 'CanReloadAssemblies'):
        editor('call', 'DisallowAutoRefresh', typ='UnityEditor.AssetDatabase')
        editor('call', 'LockReloadAssemblies')
        print('New owned refresh hold', flush=True)
    else:
        print('Adopted this batch\'s unacknowledged owned refresh hold', flush=True)
    held = True
    receipt = []
    for source, dest in files:
        assert source.is_file(), source
        rel = dest.relative_to(repo)
        before = case / 'overlay-before' / rel
        assert not before.exists(), before
        if dest.is_file():
            before.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, before)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
        sha = trial.digest(source)
        assert trial.digest(dest) == sha
        receipt.append({'source': str(source), 'path': rel.as_posix(), 'sha256': sha})
    reward_md5 = hashlib.md5(reward.read_bytes()).hexdigest()
    for rel in runtime_roots:
        p = repo / rel / 'AllTableDataMd5.txt'
        before = case / 'overlay-before' / p.relative_to(repo)
        before.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, before)
        value, count = re.subn(r'(?m)^Reward\.bytes\s*:\s*[0-9a-fA-F]+', 'Reward.bytes : ' + reward_md5, p.read_text(encoding='utf-8'))
        assert count == 1, p
        p.write_text(value, encoding='utf-8')
    (case / 'overlay-receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    editor('call', 'UnlockReloadAssemblies')
    editor('call', 'AllowAutoRefresh', typ='UnityEditor.AssetDatabase')
    print('Owned hold released', flush=True)
    held = False
    try:
        editor('call', 'Refresh', typ='UnityEditor.AssetDatabase')
        print('Native refresh requested', flush=True)
    except (OSError, AssertionError):
        print('Refresh acknowledgement interrupted by expected reload; verify native log', flush=True)
finally:
    if held:
        try:
            editor('call', 'UnlockReloadAssemblies')
            editor('call', 'AllowAutoRefresh', typ='UnityEditor.AssetDatabase')
        except Exception:
            pass
    b.close()

print('BATCH APPLIED; verify native compilation, server reload and QA login next', flush=True)
