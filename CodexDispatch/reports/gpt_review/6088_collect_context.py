import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
head = 'b39479945ec5d01f6a980260688377832074dae6'
paths = [
    'client/Assets/Scripts/CSSharedHotfix/Common/Utils/GiftCouponPackHotfixPolicy.cs',
    'client/Assets/Scripts/Entity/Player/PayMeta.cs',
    'client/Assets/Scripts/Entity/Player/PayMeta.GiftCoupon.cs',
    'client/Assets/Scripts/Entity/Player/Gift/GiftMeta.cs',
    'client/Assets/Scripts/Sdk/TGS/TgsHelper.Pay.cs',
    'client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs',
    'server/GameServer.Hotfix/PlayerMeta/PayMeta.cs',
    'server/GameServer.Hotfix/PlayerMeta/PayMeta.GoldBrick.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Activity.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Receipts.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Outbox.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Refund.cs',
    'client/Assets/Scripts/CSShared/Game/DataModel/GiftData.CouponPack.cs',
    'server/GameServer/Entity/ServerPlayer.GiftCoupon.cs',
    'server/GameServer/Entity/ServerPlayer.FishingGame.cs',
    'server/GameServer/Entity/FishingMutationJournal.cs',
]
manifest = {'head': head, 'ancestors': {}, 'files': []}
for ancestor in ('137bf9f9732', '0b6e718251b'):
    result = subprocess.run(['git', '-C', 'C:/x3-project', 'merge-base', '--is-ancestor', ancestor, head], capture_output=True)
    assert result.returncode in (0, 1)
    manifest['ancestors'][ancestor] = result.returncode == 0
for path in paths:
    blob = subprocess.run(['git', '-C', 'C:/x3-project', 'show', f'{head}:{path}'], capture_output=True, check=True).stdout
    target = root / '6088_context' / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(blob)
    manifest['files'].append({'path': path, 'sha256': hashlib.sha256(blob).hexdigest()})
    if path.endswith('GiftCouponPackHotfixPolicy.cs'):
        fixture_target = root / '6088_source' / path
        fixture_target.parent.mkdir(parents=True, exist_ok=True)
        fixture_target.write_bytes(blob)
(root / '6088_context.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'ancestors': manifest['ancestors'], 'files': len(paths)}, ensure_ascii=False))
