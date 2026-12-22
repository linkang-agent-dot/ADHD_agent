import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue
root = Path(__file__).parent
paths = [
    'client/Assets/Scripts/UI/Gift/UIGoldBrickShortageDialog.cs',
    'client/Assets/Scripts/CSSharedHotfix/Common/Utils/GiftCouponPackHotfixPolicy.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Receipts.cs',
    'client/Assets/Scripts/Sdk/TGS/TgsHelper.Pay.cs',
    'client/Assets/Scripts/Entity/Player/PayMeta.cs',
    'client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs',
    'server/GameServer/Model/GiftCouponPackReceiptPolicy.cs',
    'client/Assets/TFWCore/Script/UIBase/UIBase.cs',
    'client/Assets/TFWCore/Script/Common/Updater.cs',
]
def git(*args):
    return subprocess.run(['git', '-C', 'C:/x3-project', *args], capture_output=True, check=True).stdout
result = {'mrs': {}, 'identical_change_lines': {}}
normalized = {}
for iid in (6108, 6109):
    snapshot = json.loads((root / f'{iid}_snapshot.json').read_text(encoding='utf-8'))
    head = snapshot['head']
    records = []
    for path in paths:
        blob = git('show', f'{head}:{path}')
        target = root / f'{iid}_source' / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
        records.append({'path': path, 'sha256': hashlib.sha256(blob).hexdigest()})
    result['mrs'][str(iid)] = {'head': head, 'base': snapshot['diff_refs']['base_sha'], 'context': records}
    sections = {}
    path = None
    for line in (root / f'{iid}_diff.txt').read_text(encoding='utf-8').splitlines():
        if line.startswith('+++ '):
            path = line[4:]
            sections[path] = []
        elif path and line.startswith(('+', '-')) and not line.startswith(('--- ', '+++ ')):
            sections[path].append(line)
    normalized[iid] = sections
for path in sorted(set(normalized[6108]) | set(normalized[6109])):
    result['identical_change_lines'][path] = normalized[6108].get(path) == normalized[6109].get(path)
mr6104 = queue.get(f'/projects/{queue.PROJ}/merge_requests/6104')
result['6104'] = {k: mr6104.get(k) for k in ('iid', 'title', 'state', 'sha', 'merge_commit_sha', 'target_branch')}
merge = mr6104.get('merge_commit_sha') or mr6104.get('sha')
if merge:
    ancestor = subprocess.run(['git', '-C', 'C:/x3-project', 'merge-base', '--is-ancestor', merge, result['mrs']['6108']['base']], capture_output=True)
    result['6104']['is_ancestor_of_6108_base'] = ancestor.returncode == 0
    result['6104']['ancestor_probe_exit'] = ancestor.returncode
gp_mrs = queue.get(f'/projects/{queue.PROJ}/merge_requests?state=merged&search=GP&per_page=20')
result['gp_search'] = [{k: mr.get(k) for k in ('iid', 'title', 'target_branch', 'sha', 'merge_commit_sha')} for mr in gp_mrs]
actual_gp = next((mr for mr in gp_mrs if mr['iid'] == 6102), None)
if actual_gp:
    ancestor = subprocess.run(['git', '-C', 'C:/x3-project', 'merge-base', '--is-ancestor', actual_gp['merge_commit_sha'], result['mrs']['6108']['base']], capture_output=True)
    result['gp_only_web_6102_is_ancestor_of_6108_base'] = ancestor.returncode == 0
(root / '6108_6109_context.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'identical_change_lines': result['identical_change_lines'], '6104': result['6104']}, ensure_ascii=False, indent=2))
