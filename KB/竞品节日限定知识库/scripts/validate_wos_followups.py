"""Check raw-row reward identities, source-bundle boundaries and recorded limitations."""
import json
import re
import sys
from pathlib import Path
from wos_art_probe import BASE, rows

ROOT = Path(__file__).resolve().parent.parent


def main():
    item = {r['id']:r for r in rows('item_config.csv')}
    lang = {r['key']:r['text'] for r in rows('lang_zh_cn.csv')}
    rewards = {r['id']:r for r in rows('fes_battlepass_rewards.csv')}
    trunk = {r['groupID']:r for r in rows('fes_battlepass_trunk.csv')}
    checks = []
    for group, low_id, high_id, low_item, high_item, permanent in [
        ('1','5','15','302513','302512','302510'),
        ('4','164','174','302544','302543','302541'),
        ('6','308','318','302568','302567','302565')]:
        low, high = rewards[low_id], rewards[high_id]
        assert low['type']==high['type']=='1' and low['b_groupID']==high['b_groupID']==group
        assert (low['level'],low['integral_num'],high['level'],high['integral_num'])==('5','100','15','1150')
        assert json.loads(low['rewards01'])[:2]==[int(low_item),1]
        assert json.loads(high['rewards03'])[:2]==[int(high_item),1]
        assert '3天' in lang[item[low_item]['name']] and '14天' in lang[item[high_item]['name']]
        assert json.loads(trunk[group]['ranking_reward'])[:2]==[int(permanent),1]
        assert '永久' in lang[item[permanent]['name']]
        checks.append('group'+group+': stage duration vs permanent preview separated')
    topup = next(r for r in rows('top_up_conf.csv') if r['id']=='4')
    assert topup['actid']=='2502003' and json.loads(topup['range'])[4]==30000
    assert json.loads(topup['reward_5'])[:2]==[302709,1]
    checks.append('permanent march in actual topup reward_5; threshold unit not inferred')
    refs = json.loads((BASE.parent/'wos_skin_bundle_refs.json').read_text(encoding='utf-8'))
    for r in refs:
        assert r['manifest_entries']
        patterns = [re.compile(r'(?<![a-z0-9])'+re.escape(x.lower())+r'(?![a-z0-9])') for x in r['resource_keys']]
        for k,v in r['manifest_entries'].items():
            assert any(p.search(k.lower()) for p in patterns)
            assert re.fullmatch('[a-f0-9]{32}',v['md5']) and v['md5'] in v['path'] and v['size']>0
    checks.append('8 source bundle groups match exact key boundaries and index metadata')
    candidate = json.loads((BASE.parent/'wos_easter26_multiplier_evidence.json').read_text(encoding='utf-8'))
    assert '自购买起可领取双倍每日任务奖励' in candidate['language']['easter26_bp_ui_03']
    assert candidate['daily_config']['payment_id']=='0' and candidate['daily_config']['type']=='1'
    assert len(candidate['variant_groups'])==6
    checks.append('task multiplier supported by rule; special price branch unresolved')
    art = json.loads((ROOT/'美术资产/资产索引.json').read_text(encoding='utf-8'))
    assert len(art['records'])==18
    assert len({r['key'] for r in art['records']})==18
    for r in art['records']:
        assert (ROOT/'美术资产'/r['report']).resolve().is_file()
        if not r['source'].startswith('http'):
            assert Path(r['source']).is_file()
    checks.append('18 art rows have real source/report pointers')
    result = {'result':'PASS_SCOPED', 'checks':checks,
              'boundary':'Static source identity/joins only; no live purchase, server dispatch, probability or downloaded model verification.'}
    (ROOT/'WOS/followups_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
