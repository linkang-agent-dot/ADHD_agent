"""09:24 approved D raw cleanup, exact online versions in explicitly closed producer roots.

SSBack is excluded: its owner has a pending1387 approval. No active worktrees,
publisher roots, project sources, or hosts are eligible. Default scan only.
"""
from pathlib import Path
import stat
import disk_render_live_bound_cleanup as live

worker = live.worker
worker.AUTHORITY = '11-21 09:24已批D已上线原帧，限定已收口生产目录'
root = Path(r'D:\CompetitorRender')
closed_names = [
    'LWLight_01a1f6a7_20261120', 'SSHard15_01a1f6a7_20261120',
    'SSNightSound4_01a1f6a7_20261121', 'SSMesh_01a1f788_20261121',
    'SSFront_01a1f788_20261120',
]
roots = [root / n for n in closed_names if (root / n).is_dir() and not (root / n).lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT]
worker.DROOTS = roots
worker.EROOTS = roots  # live final-media verification selects the same physical D roots.
original_classify = worker.classify

def exact_version(p, root, known, bindings, drive):
    # Never inherit the legacy D-mode shortcut (ID-only old root approval).
    return original_classify(p, root, known, bindings, 'E')

worker.classify = exact_version

if __name__ == '__main__': worker.main()
