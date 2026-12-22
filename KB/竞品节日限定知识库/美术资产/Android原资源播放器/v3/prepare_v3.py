"""Generate the exact four source-root configs; no Unity or device invocation."""
import difflib
import hashlib
import json
import math
from pathlib import Path

KB = Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
HERE = Path(__file__).resolve().parent
SOURCE = KB / 'scripts/android_original_preview/v3/OriginalBundlePlayer.cs'
BASELINE = KB / 'scripts/android_original_preview/v2/OriginalBundlePlayer.cs'
assembly = json.loads((KB / '美术资产/LA_游戏展示资源链/LA_四款_游戏展示装配.json').read_text(encoding='utf-8-sig'))
manifest = json.loads(Path(r'D:\gamelab_cache\la_display_awm_20261117\manifest.json').read_text(encoding='utf-8-sig'))
timelines = {
    '1005': ('16guiyixiaowu', 13.333333333333334),
    '1002': ('08shuishanghuati', 10.666666666666666),
    '1013': ('17huanxiangzhicheng_Timeline', 10.0),
    '1017': ('18haidaochuan_skinTimeline', 17.26385436939698),
}
assert len(manifest['bundles']) == 22
assert len({b['bundle'] for b in manifest['bundles']}) == 22
roots, records, lines = [], [], []
for item in assembly['items']:
    skin = item['skin_id']
    if skin not in timelines:
        continue
    world = next(v for v in item['variants'] if v['context'] == 'world')
    src, counts = world['source'], world['single_selected_root_counts']
    original = next(p for p in manifest['prefabs'] if p['context'] == 'world_map' and p['assetPath'] == src['path'])
    assert str(original['pathId']) == src['pathId'] == world['native_root']['go_id']
    assert original['bundle'] == src['bundle']
    name, period = timelines[skin]
    spec = dict(skinId=skin, assetKey=item['assetPath'], bundle=src['bundle'], assetPath=src['path'], rootPathId=src['pathId'], timelineName=name, duration=period,
                particles=counts['ParticleSystem'], particleRenderers=counts['ParticleSystemRenderer'], animators=counts['Animator'], directors=counts['PlayableDirector'], skinnedMeshes=counts['SkinnedMeshRenderer'], meshes=counts['MeshRenderer'])
    roots.append(spec)
    args = [json.dumps(spec[k], ensure_ascii=False) for k in ('skinId','assetKey','bundle','assetPath','rootPathId','timelineName')]
    args += [repr(period)+'d'] + [str(spec[k]) for k in ('particles','particleRenderers','animators','directors','skinnedMeshes','meshes')]
    lines.append('            new RootSpec(' + ', '.join(args) + ')')
    config = dict(bundles=[{k:b[k] for k in ('bundle','relativePath','sha256')} for b in manifest['bundles']], rootBundle=src['bundle'], rootAssetPath=src['path'], prefabPath=src['path'], rootPathId=src['pathId'], skinId=skin, expectedRoot=spec,
                  captureRequested=True, captureMode='cycle', resolution=2048, fps=12, cameraDistance=100, expectedDuration=period)
    file = HERE / f'{skin}_{item["name"]}_cycle.json'
    file.write_text(json.dumps(config, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    reread = json.loads(file.read_text(encoding='utf-8'), parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))
    assert isinstance(reread['rootPathId'], str) and len(reread['bundles']) == 22
    samples = period*12
    count = max(1, round(samples) if abs(samples-round(samples)) <= 12e-6 else math.ceil(samples))
    records.append(dict(skin_id=skin, name=item['name'], config=file.name, expected_frames_12fps=count, duration_seconds=period, last_frame_time=(count-1)/12, last_hold=period-(count-1)/12, counts=counts, root_path_id=src['pathId']))
assert len(roots) == 4
text = SOURCE.read_text(encoding='utf-8-sig')
begin, end = '        // BEGIN_EXACT_WORLD_ROOTS', '        // END_EXACT_WORLD_ROOTS'
start, stop = text.index(begin), text.index(end)
table = begin + '\n        static readonly RootSpec[] ExactWorldRoots = new RootSpec[]\n        {\n' + ',\n'.join(lines) + '\n        };\n'
text = text[:start] + table + text[stop:]
SOURCE.write_text(text, encoding='utf-8', newline='')
baseline = BASELINE.read_text(encoding='utf-8-sig')
def marked(t, a, b):
    return t[t.index(a):t.index(b)+len(b)]
assert marked(text, '// BEGIN_PURE_FRAME_COUNT', '// END_PURE_FRAME_COUNT') == marked(baseline, '// BEGIN_PURE_FRAME_COUNT', '// END_PURE_FRAME_COUNT')
assert text.count('new RootSpec(') == 4
assert 'new RootSpec[0]' not in text
diff = ''.join(difflib.unified_diff(baseline.splitlines(keepends=True), text.splitlines(keepends=True), fromfile='v2/OriginalBundlePlayer.cs', tofile='v3/OriginalBundlePlayer.cs'))
(HERE/'OriginalBundlePlayer.patch').write_text(diff, encoding='utf-8', newline='')
(HERE/'exact_world_roots.json').write_text(json.dumps(roots, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
report = dict(result='PASS', scope='Exact source-root counts, 22-bundle override JSON reload, frame-count method unchanged, source diff; no v3 Unity compile or device execution', source=str(SOURCE), source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(), baseline_sha256=hashlib.sha256(BASELINE.read_bytes()).hexdigest(), source_root_count=len(roots), bundle_count=22, cases=records)
(HERE/'静态核验.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
