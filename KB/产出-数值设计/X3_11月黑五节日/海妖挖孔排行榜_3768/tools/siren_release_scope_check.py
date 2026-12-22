"""Verify the retained siren assets, 45-key i18n and official binary exports.

Does not mutate configuration or decide production stage thresholds.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--export-root', type=Path, required=True)
    ap.add_argument('--evidence', type=Path, required=True)
    ap.add_argument('--stage-scores', type=int, nargs=2, help='Explicit WIP stage scores; absent requires an empty group')
    ap.add_argument('--rank-min', type=int, help='Expected WIP qualification score; required with --stage-scores')
    ap.add_argument('--media-receipt', type=Path, help='Explicit ordinary independent / advanced v5 source receipt')
    a = ap.parse_args()
    case = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(case / '_tools'))
    from verify_siren_i18n_export import selected_map
    sys.path.insert(0, str(a.export_root / 'python_pb'))
    import MechaSkin_pb2
    import Item_pb2
    import ActvScore_pb2
    wanted = json.loads((case / '_多语言补齐_20261030/全链45键/完整45键目标.json').read_text(encoding='utf-8'))
    if a.rank_min is not None:
        # Preserve the historical 45-key target; only the newly derived rank
        # condition changes this existing rule key in the current WIP contract.
        key = 'TXT_RuleTips_Content_16088'
        assert wanted[key].count('1500') == 1
        wanted[key] = wanted[key].replace('1500', str(a.rank_min))
    assert len(wanted) == 45
    expected = {}
    with (a.repo / 'gdconfig/tsv/i18n/Text__Text.tsv').open(encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f, delimiter='\t')
        header = next(rows)
        # Existing Text metadata is retained; columns are fixed by official gen_i18n.
        for row in rows:
            if not row:
                continue
            for key in set(row[0].split('|')) & set(wanted):
                assert key not in expected, ('duplicate', key)
                assert len(row) == 19 and all(row[3:19]), ('width/empty', key, len(row))
                assert row[3] == wanted[key], ('CN source drift', key)
                expected[key] = row[3:19]
    assert set(expected) == set(wanted)
    # Language ordering comes from the verified source manifest.
    languages = json.loads((case / '_多语言补齐_20261030/海妖多语言覆盖验证_20261030.json').read_text(encoding='utf-8'))['languages']
    i18n = []
    for i, lang in enumerate(languages):
        values, count = selected_map(a.export_root / 'ProtoGen/i18n' / (lang + '.bytes'), set(wanted))
        assert all(values[key] == expected[key][i] for key in wanted), lang
        i18n.append({'language': lang, 'matching_values': 45, 'total_entries': count})

    def table(module, name):
        t = getattr(module, 'C' + name)()
        t.ParseFromString((a.export_root / 'ProtoGen' / (name + '.bytes')).read_bytes())
        return t.Configs

    skins, items, scores = table(MechaSkin_pb2, 'MechaSkin'), table(Item_pb2, 'Item'), table(ActvScore_pb2, 'ActvScore')
    full, ordinary = skins[40020203], skins[40020204]
    assert full.Quality == 4 and ordinary.Quality == 3
    assert full.DKModel == 'DK_Mecha_SeaDragon3' and not ordinary.DKModel
    assert list(full.DKBeastVideo) == ['DK_video_siren_gold_tiamat_coronation_0', 'DK_video_siren_gold_tiamat_coronation_3']
    assert list(full.DKSirenVideo) == ['DK_video_siren_gold_tiamat_coronation_1', 'DK_video_siren_gold_tiamat_coronation_4']
    media = json.loads(a.media_receipt.read_text(encoding='utf-8')) if a.media_receipt else None
    ordinary_dk = media['ordinary']['key'] if media else 'DK_video_siren_gold_tiamat_coronation_1'
    assert list(ordinary.DKSirenVideo) == [ordinary_dk]
    assert not ordinary.DKBeastVideo and not ordinary.DKSirenActivateVideo
    for key, seconds in [(54007, -1), (54008, 604800)]:
        assert items[key].UseEffect == 40
        assert list(items[key].UseParameter) == [40020204, seconds]
    stage_result = {'group_empty': not scores[6031].ScoreGroup}
    if a.stage_scores is None:
        assert not scores[6031].ScoreGroup, 'Stage scores unexpectedly applied'
    else:
        assert a.rank_min is not None and 0 < a.stage_scores[0] < a.stage_scores[1] <= a.rank_min
        import ActvScoreGroup_pb2, Reward_pb2, RankCfg_pb2
        groups = table(ActvScoreGroup_pb2, 'ActvScoreGroup')
        rewards = table(Reward_pb2, 'Reward')
        rank = table(RankCfg_pb2, 'RankCfg')
        assert scores[6031].ScoreGroup == 6031
        for stage_id, amount, reward_id, item_id in [(603101, a.stage_scores[0], 85355, 54008), (603102, a.stage_scores[1], 85356, 54007)]:
            row = groups[stage_id]
            assert row.ScoreGroup == 6031 and row.AimScore == amount and row.Reward == reward_id
            entries = [r for r in rewards.values() if r.RewardID == reward_id]
            assert len(entries) == 1 and entries[0].ItemID == item_id and list(entries[0].NumList) == [1]
        assert rank[2099].RankCondition == a.rank_min
        stage_result = {'group_empty': False, 'group': 6031, 'scores': a.stage_scores, 'rank_min': a.rank_min, 'status': 'WIP_NOT_RELEASED'}
    inventory = json.loads((a.evidence / 'gifts_before_inventory.json').read_text(encoding='utf-8'))
    asset_results = []
    replacement = 'client/Assets/Res/Video/VideoRes/video_siren_gold_tiamat_coronation_1.mp4'
    for row in inventory['files']:
        if not row['path'].endswith(('.png', '.mp4', '.png.meta', '.mp4.meta')):
            continue
        file = a.repo / row['path']
        actual = hashlib.sha256(file.read_bytes()).hexdigest()
        expected_sha = media['advanced']['sha256'] if media and row['path'] == replacement else row['sha256']
        assert actual == expected_sha, ('asset changed', row['path'])
        asset_results.append({'path': row['path'], 'sha256': actual, 'unchanged_since_handoff': actual == row['sha256']})
    if media:
        ordinary_path = 'client/Assets/Res/Video/VideoRes/video_siren_tiamat_ordinary_epic_idle.mp4'
        file = a.repo / ordinary_path
        assert hashlib.sha256(file.read_bytes()).hexdigest() == media['ordinary']['sha256']
        meta = Path(str(file) + '.meta')
        assert re.search(r'^guid: ' + re.escape(media['ordinary']['guid']) + r'$', meta.read_text(encoding='utf-8'), re.M)
        for path in [file, meta]:
            asset_results.append({'path': str(path.relative_to(a.repo)), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'new_ordinary_source': True})
    client_manifest = (a.repo / 'client/Assets/Editor/Config/tableResInfo.txt').read_text(encoding='utf-8-sig').splitlines()
    export_manifest = (a.export_root.parent / 'tableResInfo.txt').read_text(encoding='utf-8-sig').splitlines()
    for dk in ['DK_Img_C_H_40020203', 'DK_Mecha_SeaDragon3'] + ['DK_video_siren_gold_tiamat_coronation_' + str(i) for i in range(5)]:
        assert client_manifest.count(dk) == 1 and export_manifest.count(dk) == 1, dk
    if media:
        assert client_manifest.count(ordinary_dk) == 1 and export_manifest.count(ordinary_dk) == 1
    report = {'pass': True, 'i18n': i18n, 'values_checked': 720, 'assets': asset_results,
              'skins': {'ordinary': 40020204, 'quality': 3, 'full': 40020203, 'full_quality': 4},
              'production_stage_group_empty': stage_result['group_empty'], 'stage_binary': stage_result,
              'not_covered': ['Production rollout approval', 'Runtime of current WIP thresholds', 'Avatar visual approval', 'Skin buff balance']}
    (a.evidence / 'siren_scoped_binary_asset_audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('PASS: 45 keys x 16 languages;', len(asset_results), 'media/meta files; skin and explicit stage binary contracts. Stage:', stage_result)


if __name__ == '__main__':
    main()
