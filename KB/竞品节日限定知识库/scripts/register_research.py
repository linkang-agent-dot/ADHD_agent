"""Register a validated game report and refresh live/hourly handover state."""
import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(__doc__)
ap.add_argument('--project', required=True)
ap.add_argument('--folder', required=True)
ap.add_argument('--summary', required=True)
ap.add_argument('--next', required=True)
args = ap.parse_args()
folder = (root / args.folder).resolve()
assert folder.is_relative_to(root.resolve())
assert (folder / '节日限定拆解.md').is_file()
validation = json.loads((folder / 'validation.json').read_text(encoding='utf-8'))
assert validation['result'] in ('PASS', 'PASS_WITH_GAPS')
status_path = root / 'research_status.json'
status = json.loads(status_path.read_text(encoding='utf-8'))
status[args.project] = {'report': f'{args.folder}/节日限定拆解.md', 'summary': args.summary}
status_path.write_text(json.dumps(status, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
availability_path = root / 'availability_status.json'
availability = json.loads(availability_path.read_text(encoding='utf-8'))
if args.project in availability:
    # This index counts projects without a report; retain remaining gaps in the report itself.
    availability.pop(args.project)
    availability_path.write_text(json.dumps(availability, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
now = datetime.now().astimezone()
live = {'updated_at': now.isoformat(timespec='seconds'), 'status': '进行中', 'last_done': f'{len(status)}款静态报告；{args.summary}', 'next': args.next, 'artifact': str(folder / '节日限定拆解.md')}
(root / 'hourly_state.json').write_text(json.dumps(live, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
with (root / '进度.md').open('a', encoding='utf-8') as h:
    h.write(f'\n- {now:%Y-%m-%d %H:%M}：{args.folder}完成静态关联自检{validation["result"]}，{args.summary}；累计{len(status)}款。下一步：{args.next}。\n')
subprocess.run([sys.executable, '-X', 'utf8', str(root / 'scripts/build_priority.py')], check=True)
print(json.dumps(live, ensure_ascii=False))
