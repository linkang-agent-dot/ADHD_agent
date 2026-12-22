from pathlib import Path
import csv, hashlib, json, subprocess

ROOT = Path('E:/x3p-wt-fishing-web-restore-20261112')
OUT = Path(__file__).parent
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        data = list(csv.reader(stream, delimiter='\t'))
    index = next(i for i, row in enumerate(data) if row and row[0] == 'ID')
    return [dict(zip(data[index], row)) for row in data[index + 1:] if row and row[0]]
rules = [r for r in rows(ROOT / 'gdconfig/tsv/ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv') if r['RuleKind'] == 'PIGGY_TIER']
packs = {r['ID']: r for r in rows(ROOT / 'gdconfig/tsv/Pack__Pack.tsv')}
cfgs = rows(ROOT / 'gdconfig/tsv/ActvFishingGameCfg__ActvFishingGameCfg.tsv')
proof = []
for rule in sorted(rules, key=lambda r: int(r['OrderQuality'])):
    pack = packs[rule['RandomWeight']]
    proof.append({'rule': int(rule['ID']), 'tier': int(rule['OrderQuality']), 'threshold': int(rule['MatchCount']), 'pack': int(pack['ID']), 'pack_BuyCount': pack.get('BuyCount'), 'reward': pack.get('Content'), 'price': pack.get('Price'), 'server_daily_limit': 1})
assert [(r['rule'], r['threshold'], r['pack']) for r in proof] == [(59, 60, 4903120), (60, 120, 4903121), (61, 180, 4903122)]
assert all(r['pack_BuyCount'] == '' for r in proof)
sources = ['client/Assets/Scripts/UI/Actv/UIMonopolyPigBanck.cs', 'client/Assets/Scripts/UI/Actv/UIMonopolyPigBanck.FishingGame.cs', 'client/Assets/Scripts/UI/Actv/UIMonopolyPigBanck.FishingGame.cs.meta']
facts = {}
for rel in ['server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Catch.cs', 'server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Lifecycle.cs', 'server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Bindings.cs']:
    text = subprocess.run(['git', '-C', str(ROOT), 'show', 'HEAD:' + rel], check=True, stdout=subprocess.PIPE).stdout.decode('utf-8')
    facts[rel] = [{'line': i, 'text': line.strip()} for i, line in enumerate(text.splitlines(), 1) if any(s in line for s in ['storage.ReduceItem(cfg.BaitItemID', 'instance.piggyScore =', 'FishingPiggyBoughtBetween(', 'IsFishingDailyPack(int', 'FishingPackCounterKey(int'])]
result = {'kind': 'static-only', 'head': subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], stdout=subprocess.PIPE, check=True).stdout.decode().strip(), 'tiers': proof, 'progress_per_consumed_bait': [{'config': r['ID'], 'value': r['PiggyScorePerFish']} for r in cfgs], 'source_sha256': {rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() for rel in sources}, 'server_facts': facts, 'runtime_verified': False, 'compile_verified': False}
(OUT / 'static-proof.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'tier_chain_pass': True, 'tiers': proof, 'runtime_verified': False}, ensure_ascii=False))
