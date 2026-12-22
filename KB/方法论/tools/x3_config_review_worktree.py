"""Run official review builder/precheck on an isolated x3-project worktree.

Adapts repository addressing only: official precheck assumes .git is a directory;
worktrees have a .git file. Checklist sources and rule functions stay unchanged.
Generated prompt repository paths point to the same isolated worktree.
"""
import argparse
import importlib.util
from pathlib import Path
import subprocess
import sys


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('--repo', required=True)
    ap.add_argument('--ref', required=True)
    ap.add_argument('--ao', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    repo = str(Path(a.repo).resolve())
    out = Path(a.out).resolve()
    if out.is_relative_to(Path(repo)):
        raise ValueError('Output must be outside the worktree')
    out.mkdir(parents=True, exist_ok=True)
    skill = Path.home() / '.claude/skills'
    builder_path = skill / 'x3-config-review/scripts/build_review.py'
    precheck_path = skill / 'x3-festival-precheck/scripts/precheck.py'
    builder = load_module('official_review_builder', builder_path)
    builder.REPO = repo
    picked, cols = builder.scope(set(), set(a.ao.split(',')), a.ref)
    groups = sorted({row[cols['GroupId']] for row in picked if row[cols['GroupId']]})
    precheck = load_module('official_festival_precheck', precheck_path)
    original_run = subprocess.run

    def read_frozen(_repo, rel, ref):
        rel = rel.replace('\\', '/')
        r = original_run(['git', '-C', repo, 'show', ref + ':gdconfig/' + rel],
                         capture_output=True, check=True)
        return r.stdout.decode('utf-8')

    precheck._read_tsv_text = read_frozen
    sys.argv = [str(precheck_path), '--repo', repo + '/gdconfig',
                '--group', ','.join(groups), '--scope', a.ao,
                '--ref', a.ref, '--out', str(out / 'precheck.md')]
    exit_code = precheck.main()
    (out / 'precheck_execution.txt').write_bytes(
        ('Official precheck; only frozen Git path reader adapted for worktree.\n'
         'exit=' + str(exit_code) + '\n').encode('utf-8'))

    def run_adapter(cmd, *args, **kwargs):
        if isinstance(cmd, list) and len(cmd) > 1 and Path(cmd[1]) == precheck_path:
            return subprocess.CompletedProcess(cmd, exit_code, b'Precheck already executed', b'')
        return original_run(cmd, *args, **kwargs)

    original_rd = builder.rd

    def rd_adapter(path):
        text = original_rd(path)
        if Path(path).name == 'subagent_prompt.md':
            text = text.replace(r'C:\x3-project', repo)
        return text

    builder.rd = rd_adapter
    subprocess.run = run_adapter
    try:
        sys.argv = [str(builder_path), '--ao', a.ao, '--ref', a.ref,
                    '--out', str(out), '--parts', '4']
        builder.main()
    finally:
        subprocess.run = original_run


if __name__ == '__main__':
    main()
