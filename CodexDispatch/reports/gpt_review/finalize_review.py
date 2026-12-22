import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue

root = Path(__file__).parent
session = '01a20761-b1d6-7790-ab41-bec62e9f2d17'
for iid, suggestions in ((5908, 0), (5948, 0), (5957, 2)):
    manifest = json.loads((root / f'{iid}_snapshot.json').read_text(encoding='utf-8'))
    current = queue.get(f'/projects/{queue.PROJ}/merge_requests/{iid}')
    if current.get('sha') != manifest['head']:
        raise RuntimeError(f'!{iid} head changed; do not mark reviewed')
    sys.argv = ['x3_gpt_review_queue.py', 'done', str(iid), '通过']
    queue.main()
    recorded = queue.load()[str(iid)]
    if recorded.get('sha') != manifest['head']:
        raise RuntimeError(f'!{iid} review ledger head mismatch; requires correction')
    subprocess.run([
        sys.executable, '-X', 'utf8', 'C:/ADHD_agent/CodexDispatch/dispatch.py', 'report',
        '--session', session, '--status', 'done', '--msg',
        f"!{iid} 阻断0/建议{suggestions}，head={manifest['head']}；静态代码审查，未构建或实机。详见 reports/gpt_review/{iid}.md",
    ], check=True)
    print(f'VERIFIED !{iid} {manifest["head"]}')
