"""Repair only the four stock Git-LFS stubs created when this sparse worktree was initialized."""
from pathlib import Path
import subprocess

work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
for name in ['post-checkout', 'post-commit', 'post-merge', 'pre-push']:
    path = work / '.githooks' / name
    current = path.read_bytes()
    assert len(current) < 600 and b'command -v git-lfs' in current and ('git lfs ' + name).encode() in current, name
    baseline = subprocess.run(['git', '-C', str(work), 'show', 'HEAD:.githooks/' + name], check=True, capture_output=True).stdout
    path.write_bytes(baseline)
print('Restored tracked hooks from this branch; only verified initialization stubs were replaced.')
