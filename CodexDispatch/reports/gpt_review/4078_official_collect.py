import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent / '4078_official_master_evidence'
root.mkdir(exist_ok=True)
revisions = {
    'master': 'a5ebf674d3e', 'master_feature': 'dc596638c73',
    'dev': 'e0318289e65', 'dev_feature': 'cf79d9b637e',
    '4075_feature': '3f965794d72', '4075_master': '42b4b146e69',
}
paths = [
    'client/Assets/Scripts/Entity/Player/Gift/GiftMeta.GiftCoupon.cs',
    'client/Assets/Scripts/Entity/Player/Gift/GiftMeta.WebPay.cs',
    'client/Assets/Scripts/UI/Gift/UIGoldBrickShortageDialog.cs',
    'client/Assets/Scripts/UI/UITokenPayWebSelect.cs',
    'client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs',
    'client/Assets/Scripts/Sdk/TGS/TgsHelper.Pay.cs',
    'client/Assets/Scripts/CSSharedHotfix/Common/Utils/GiftCouponPackHotfixPolicy.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Receipts.cs',
    'server/GameServer/Model/GiftCouponPackReceiptPolicy.cs',
    'client/Assets/Scripts/CSShared/Game/DataModel/GiftData.CouponPack.cs',
]
def git(*args):
    return subprocess.run(['git', '-C', 'C:/x3-project', *args], capture_output=True, check=True).stdout
manifest = {'revisions': {}, 'files': []}
for name, ref in revisions.items():
    sha = git('rev-parse', ref).decode().strip()
    manifest['revisions'][name] = sha
    selected = paths if name in ('master', 'dev') else paths[:1]
    for path in selected:
        blob = git('show', f'{sha}:{path}')
        target = root / name / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
        manifest['files'].append({'revision': name, 'path': path, 'sha256': hashlib.sha256(blob).hexdigest()})
master_hashes = {f['path']: f['sha256'] for f in manifest['files'] if f['revision'] == 'master'}
manifest['master_dev_equal'] = {f['path']: master_hashes[f['path']] == f['sha256'] for f in manifest['files'] if f['revision'] == 'dev'}
ancestor = subprocess.run(['git', '-C', 'C:/x3-project', 'merge-base', '--is-ancestor', revisions['4075_master'], revisions['master']], capture_output=True)
assert ancestor.returncode in (0, 1)
manifest['4075_master_is_ancestor'] = ancestor.returncode == 0
(root / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'revisions': manifest['revisions'], 'master_dev_equal': manifest['master_dev_equal'], '4075_master_is_ancestor': manifest['4075_master_is_ancestor']}, ensure_ascii=False, indent=2))
