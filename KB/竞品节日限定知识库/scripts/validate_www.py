"""Check Chinese item-key joins for Spring sign and boss progress rewards."""
import csv
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/Wild_Water_World/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'WildWaterWorld'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def table(name, key='id'):
    return {r[key]: r for r in rows(name)}


sign, attack, items, skins = table('SpringDailySignCfg'), table('SpringAtkRewardCfg'), table('ItemCfg'), table('HeroSkinCfg', 'skinId')
assert len(sign) == 11 and len(attack) == 58
assert ['肯德基皮肤1', 1] in json.loads(sign['8']['rewards'])
assert skins['19001']['actId'] == '肯德基皮肤1' and '春节' in skins['19001']['desc']
assert '永久' in items['肯德基皮肤1']['desc']
assert attack['24']['atkTarget'] == '390000' and ['蜜雪皮肤1', 1] in json.loads(attack['24']['rewards'])
assert skins['66001']['actId'] == '蜜雪皮肤1' and '永久' in items['蜜雪皮肤1']['desc']
for key, target, item in [('5', '12000', '春节活动头像框'), ('28', '510000', '春节活动聊天框'), ('41', '900000', '春节活动称号')]:
    assert attack[key]['atkTarget'] == target and [item, 1] in json.loads(attack[key]['rewards'])
    assert '永久' in json.loads(items[item]['descParams'])
draws = rows('SpringFirecrackerRewardCfg')
words = {json.loads(r['reward'])[0] for r in draws[:10]}
assert len(words) == 10
for r in rows('SpringLightActCfg'):
    assert {x[0] for x in json.loads(r['demand'])}.issubset(words)
packs = table('SpringFestivalPackCfg')
assert sum(n for k, n in json.loads(packs['1001']['rewards']) if k == '活动26春节_鞭炮') == 10
assert sum(n for k, n in json.loads(packs['1002']['rewards']) if k == '活动26春节_鞭炮') == 15
assert set(rows('SpringFestivalShopCfg')[0]) == {'id', 'sortId'}
assert [r['rank'] for r in rows('SpringPlayerRankCfg')] == ['1', '2', '3', '10', '20', '50', '100']
assert [dict(json.loads(r['rewards']))['活动26春节_火药'] for r in rows('SpringDiamondPackCfg')] == [40, 50, 80, 120, 150]
boss_code=(ROOT/'code/SpringBossPanel.ts').read_text(encoding='utf-8')
assert 'this._atkCount=t>=100?50:t>=10?10:1' in boss_code
assert 'SpringBombRequest",{num:this._atkCount}' in boss_code
assert 'this._atkDamage=t.totalDamage-u.model.spring.springData.totalDamage' in boss_code
assert 'this._rewrdList=p.convertDisplayAssetPackage2ItemVOList(t.reward)' in boss_code
assert 'const d=200*Math.random()' in boss_code
spring_runtime={'code':str(ROOT/'code/SpringBossPanel.ts'),
                'batch_selection':'inventory>=100 ->50; inventory>=10 ->10; otherwise1',
                'request':'SpringBombRequest num',
                'response_fields':['totalDamage','reward'],
                'local_math_random':'drop flight position, not damage/reward algorithm',
                'limits':['no damage distribution, rwdStock/lotteryMax algorithm or target reset inferred']}
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['exit'] == 0 and r['http'] == 200 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.3.4 / 456', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'sign_skin': sign['8'], 'sign_skin_identity': skins['19001'], 'attack_skin': attack['24'], 'attack_skin_identity': skins['66001'], 'permanent_item_descriptions': {k: items[k]['desc'] for k in ['肯德基皮肤1', '蜜雪皮肤1']}, 'word_items': sorted(words), 'pack_duplicate_reward_rows': [packs['1001'], packs['1002']],'spring_runtime_static':spring_runtime}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('www_duanwu.py'))],check=True)
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('www_mermaid.py'))],check=True)
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('www_chunfen.py'))],check=True)
mermaid = json.loads((OUT/'mermaid_evidence.json').read_text(encoding='utf-8'))
duanwu = json.loads((OUT/'duanwu_evidence.json').read_text(encoding='utf-8'))
assert mermaid['result'] == 'PASS'
chunfen=json.loads((OUT/'chunfen_evidence.json').read_text(encoding='utf-8'))
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'sign_days': 11, 'attack_reward_steps': 58, 'permanent_hero_skin_chains': 2, 'word_types': 10, 'word_combinations': 6, 'additional_cases':['端午多款舰队外观同币兑换.md / duanwu_evidence.json','人鱼奇缘参与称号与随机大奖分工.md / mermaid_evidence.json','春分第三日付费目标与生产便利建筑皮肤.md / chunfen_evidence.json'], 'limitations': ['rwdStock algorithm unresolved', 'overseas store price unknown', 'attack target reset not verified', 'no server schedule proof']+duanwu['limits']+mermaid['limits']+chunfen['limits']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
