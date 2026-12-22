import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue

parser = argparse.ArgumentParser()
parser.add_argument('iid', type=int)
parser.add_argument('--suggestions', type=int, required=True)
parser.add_argument('--session', required=True)
parser.add_argument('--message', required=True)
parser.add_argument('--blocking', type=int, default=0)
args = parser.parse_args()
root = Path(__file__).parent
snapshot = json.loads((root / f'{args.iid}_snapshot.json').read_text(encoding='utf-8'))
assert (root / f'{args.iid}.md').is_file(), 'report missing'
current = queue.get(f'/projects/{queue.PROJ}/merge_requests/{args.iid}')
assert current['sha'] == snapshot['head'], 'head changed: do not mark reviewed'
assert current.get('merge_commit_sha') == snapshot.get('merge_commit_sha'), 'merge changed'
verdict = '阻断' if args.blocking > 0 else '通过'
sys.argv = ['x3_gpt_review_queue.py', 'done', str(args.iid), verdict]
queue.main()
recorded = queue.load()[str(args.iid)]
assert recorded['sha'] == snapshot['head'], 'ledger head mismatch'
message = args.message
status = 'blocked' if args.blocking > 0 else '完成'
subprocess.run([sys.executable, '-X', 'utf8', 'C:/ADHD_agent/CodexDispatch/dispatch.py', 'report', '--session', args.session, '--status', status, '--msg', message], check=True)
receipt = {'iid': args.iid, 'head': current['sha'], 'state': current['state'], 'merge_commit': current.get('merge_commit_sha'), 'blocking': args.blocking, 'suggestions': args.suggestions, 'ledger': recorded, 'reported': True}
(root / f'{args.iid}_completion.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(receipt, ensure_ascii=False, indent=2))
