"""Isolated failure/recovery rehearsals for x3_restore_inflight.py; never uses live X3."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def h(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    root = Path(a.out).resolve()
    assert not root.exists()
    root.mkdir()
    tools = Path(__file__).parent
    env = os.environ.copy()
    env.update({'GIT_OPTIONAL_LOCKS': '0', 'GIT_AUTHOR_NAME': 'Rollback rehearsal',
                'GIT_COMMITTER_NAME': 'Rollback rehearsal', 'GIT_AUTHOR_EMAIL': 'fixture@local',
                'GIT_COMMITTER_EMAIL': 'fixture@local'})
    results = []
    cases = ('merge_uncommitted', 'merge_committed', 'generation_compile_abort',
             'start_failure', 'restore_interrupted', 'source_temp_interrupted',
             'index_temp_interrupted', 'unknown_later_write_rejected',
             'stop_hook_late_write_rejected', 'stop_hook_ref_change_rejected',
             'windows_git_path_rejected')
    for case in cases:
        work = root / case
        repo = work / 'repo'
        repo.mkdir(parents=True)

        def git(*args):
            return subprocess.check_output(['git', '-C', str(repo), *args], env=env, stderr=subprocess.PIPE)

        git('init')
        for name, data in {'.rollback-fixture': b'fixture', 'a.txt': b'base a\n',
                           'b.bin': b'base\0binary', 'c.txt': b'clean base\n'}.items():
            (repo / name).write_bytes(data)
        git('add', '.')
        git('commit', '-m', 'baseline')
        H = git('rev-parse', 'HEAD').decode().strip()
        branch = git('branch', '--show-current').decode().strip()
        (repo / 'a.txt').write_bytes(b'local a\r\n')
        (repo / 'b.bin').write_bytes(b'local\0binary')
        (repo / 'u.bin').write_bytes(b'untracked\xff\0')
        for tool, args in (
            ('x3_inflight_snapshot.py', ['--repo', str(repo), '--out', str(work / 'snapshot'), '--expect-count', '3', '--reserve-gib', '0']),
            ('x3_inflight_patch_bundle.py', ['--snapshot', str(work / 'snapshot'), '--out', str(work / 'bundle'), '--scratch', str(work / 'scratch')]),
        ):
            r = subprocess.run([sys.executable, '-X', 'utf8', str(tools / tool), *args], capture_output=True, env=env)
            (work / (tool + '.log')).write_bytes(r.stdout + r.stderr)
            assert r.returncode == 0, (case, tool, r.stderr.decode('utf-8', 'replace'))
        original = {n: (repo / n).read_bytes() for n in ('a.txt', 'b.bin', 'u.bin', 'c.txt')}
        owner = work / 'owner.json'
        owner.write_text('{"current_owner":"fixture-session"}', encoding='utf-8')
        for name, data in {'a.txt': b'target a\n', 'b.bin': b'target\0binary',
                           'c.txt': b'target c\n', 'u.bin': b'target untracked', 'new.txt': b'new target\n'}.items():
            (repo / name).write_bytes(data)
        git('add', 'a.txt', 'b.bin', 'c.txt', 'new.txt')
        target_tree = git('write-tree').decode().strip()
        target = git('commit-tree', target_tree, '-p', H, '-m', 'target side').decode().strip()
        # Use an actual Git merge transaction, not handwritten metadata or a
        # single-parent commit masquerading as the committed-merge scenario.
        git('read-tree', H)
        for name, data in {'a.txt': b'base a\n', 'b.bin': b'base\0binary', 'c.txt': b'clean base\n'}.items():
            (repo / name).write_bytes(data)
        (repo / 'new.txt').replace(work / 'new-before-merge.txt')
        git('merge', '--no-ff', '--no-commit', target)
        if case != 'merge_uncommitted':
            git('commit', '-m', 'true double-parent fixture merge')
            parents = git('show', '-s', '--format=%P', 'HEAD').decode().split()
            assert parents == [H, target]
        if case == 'generation_compile_abort':
            (repo / 'c.txt').write_bytes(b'partially generated source\n')
        gd = repo / '.git'
        (gd / 'ORIG_HEAD').write_text(H + '\n', encoding='ascii')
        paths = []
        for name in ('a.txt', 'b.bin', 'u.bin', 'c.txt', 'new.txt'):
            paths.append({'path': name, 'before_exists': name in original,
                          'before_sha256': hashlib.sha256(original[name]).hexdigest() if name in original else None,
                          'allowed_after_sha256': [h(repo / name)]})
        metadata = {}
        for name in ('MERGE_HEAD', 'MERGE_MSG', 'MERGE_MODE', 'AUTO_MERGE', 'ORIG_HEAD'):
            metadata[name] = {'before_exists': False, 'before_sha256': None,
                              'allowed_after_sha256': [h(gd / name)]}
        runtime = {}
        if case == 'start_failure':
            marker = work / 'start-once.marker'
            code = 'from pathlib import Path;import sys;p=Path(' + repr(str(marker)) + ');old=p.exists();p.touch();sys.exit(0 if old else 4)'
            runtime['start'] = [{'argv': [sys.executable, '-c', code], 'cwd': str(work)}]
        if case == 'stop_hook_late_write_rejected':
            code = 'from pathlib import Path;Path(' + repr(str(repo / 'c.txt')) + ').write_bytes(b"late writer during stop")'
            runtime['stop'] = [{'argv': [sys.executable, '-c', code], 'cwd': str(work)}]
        if case == 'stop_hook_ref_change_rejected':
            unknown = git('commit-tree', target_tree, '-p', target, '-m', 'foreign ref').decode().strip()
            runtime['stop'] = [{'argv': ['git', '-C', str(repo), 'update-ref', 'refs/heads/' + branch, unknown], 'cwd': str(work)}]
        journal = {'run_id': case, 'repo': str(repo), 'original_head': H, 'branch': branch,
                   'owner_file': str(owner), 'session': 'fixture-session',
                   'allowed_heads': [git('rev-parse', 'HEAD').decode().strip()],
                   'allowed_stage_sha256': [hashlib.sha256(git('ls-files', '--stage', '-z')).hexdigest()],
                   'paths': paths, 'scene_sha256': {}, 'transaction_metadata': metadata, 'runtime': runtime}
        jp = work / 'journal.json'
        if case == 'windows_git_path_rejected':
            journal['paths'][0]['path'] = '.git\\config'
        jp.write_text(json.dumps(journal, indent=2), encoding='utf-8')
        cmd = ['pwsh', '-NoProfile', '-File', str(tools / 'Restore-MainSnapshot.ps1'),
               '-PatchBundle', str(work / 'bundle'), '-Journal', str(jp), '-RunId', case, '-FixtureMode']
        if case in ('unknown_later_write_rejected', 'stop_hook_late_write_rejected', 'stop_hook_ref_change_rejected', 'windows_git_path_rejected'):
            if case == 'unknown_later_write_rejected':
                (repo / 'a.txt').write_bytes(b'foreign later writer')
            before = {n: h(repo / n) for n in ('a.txt', 'b.bin', 'u.bin', 'c.txt', 'new.txt')}
            r = subprocess.run(cmd, capture_output=True, env=env)
            (work / 'restore.log').write_bytes(r.stdout + r.stderr)
            assert r.returncode != 0
            after = {n: h(repo / n) for n in before}
            if case == 'stop_hook_late_write_rejected':
                assert all(before[n] == after[n] for n in before if n != 'c.txt')
                assert (repo / 'c.txt').read_bytes() == b'late writer during stop'
            else:
                assert before == after, 'rejected rollback wrote files'
            results.append({'case': case, 'passed': True, 'writes_before_rejection': 0})
            continue
        first = cmd + (['-FaultAfterFiles', '1'] if case == 'restore_interrupted' else [])
        if case == 'source_temp_interrupted':
            first += ['-FaultStage', 'source-temp-half']
        if case == 'index_temp_interrupted':
            first += ['-FaultStage', 'index-temp-half']
        r = subprocess.run(first, capture_output=True, env=env)
        (work / 'restore-first.log').write_bytes(r.stdout + r.stderr)
        if case in ('restore_interrupted', 'start_failure', 'source_temp_interrupted', 'index_temp_interrupted'):
            assert r.returncode != 0, case
            r = subprocess.run(cmd, capture_output=True, env=env)
            (work / 'restore-resume.log').write_bytes(r.stdout + r.stderr)
        assert r.returncode == 0, (case, r.stderr.decode('utf-8', 'replace'))
        assert git('rev-parse', 'HEAD').decode().strip() == H
        assert all((repo / n).read_bytes() == data for n, data in original.items())
        assert not (repo / 'new.txt').exists()
        assert (gd / 'index').read_bytes() == (work / 'bundle/git-state/index').read_bytes()
        assert git('status', '--porcelain=v1', '-z', '-uall') == (work / 'bundle/git-state/porcelain.nul').read_bytes()
        results.append({'case': case, 'passed': True, 'exact_source_index_status_restored': True,
                        'resume_tested': case in ('restore_interrupted', 'start_failure', 'source_temp_interrupted', 'index_temp_interrupted'),
                        'true_two_parent_merge': case != 'merge_uncommitted'})
    result = {'cases': results, 'passed': len(results), 'total': len(cases),
              'scope': 'source/ref/index/status rollback and synthetic runtime failure/resume; not a real server/Unity rebuild rehearsal'}
    (root / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
