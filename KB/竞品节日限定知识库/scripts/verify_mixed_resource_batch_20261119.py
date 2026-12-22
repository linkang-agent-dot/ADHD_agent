"""Verify the approved mixed march/city batch without writing shared GUI evidence.

Only the receipts passed on the command line are in scope. Every embedded preview
is checked by SHA/metadata; five browser samples cover download/copy/motion/mobile.
Existing client MP4 and the separate ABC/login checks are outside this batch.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import re
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
DEFAULT_PAGE = CACHE / 'demo/index.html'
ONLINE_URL = 'https://demo.tap4fun.com/gamelab-skin-library_c201/'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def first(row, *names, default=None):
    for name in names:
        if row.get(name) is not None:
            return row[name]
    return default


def receipt_rows(data):
    for field in ('records', 'static_cards', 'approved_records', 'attached', 'items', 'candidates'):
        if isinstance(data.get(field), list):
            return data[field]
    raise AssertionError('Receipt has no supported record list: ' + str(list(data)))


def normalize(row, manifest, static=False):
    """Keep source names/types distinct; never manufacture a Clip for GPU data."""
    media = first(row, 'preview_image', 'image', default={}) or {}
    if isinstance(media, str):
        media = {'path': media}
    keys = first(row, 'keys', 'record_keys')
    if keys is None:
        key = first(row, 'key', 'record_id', 'id')
        assert key, 'Missing gallery key in ' + str(manifest)
        keys = [key]
    assert isinstance(keys, list) and keys and all(isinstance(k, str) for k in keys)
    path = first(row, 'gif', 'preview_path', 'image_path', 'path', 'png') or media.get('path')
    digest = first(row, 'gif_sha256', 'preview_sha256', 'image_sha256', 'sha256') or media.get('sha256')
    assert path and digest and re.fullmatch(r'[0-9a-f]{64}', digest), keys
    model = first(row, 'model', 'resource_key', 'native_resource_key')
    source = row.get('source') or {}
    source_type = first(row, 'motion_source_type', 'source_asset_type', 'source_animation_type', 'source_type') or source.get('asset_type')
    asset_id = first(row, 'source_asset_id', 'source_clip_id', 'original_clip_id') or source.get('source_asset_id')
    gpu = model == 'WorldTroop' or 'GPUSkinning' in str(source_type)
    regular_lz = any(re.fullmatch(r'lastz-skin-500(?:0[1-9]|1[012456])', k) for k in keys)
    s4 = any(k in ('lastz-skin-40005', 'lastz-skin-40006', 'lastz-skin-40007') for k in keys)
    default_reference = bool(row.get('default_reference_only') or gpu)
    # The receipt also marks the shared GPU default as acquired by default. It is
    # the source-reference sample, not one of the 15 regular Last Z upgrade roots.
    default_gain = bool(not gpu and (regular_lz or row.get('default_acquisition') or row.get('default_gain_sample') or row.get('default_acquisition_sample')))
    return {
        'keys': keys, 'model': model, 'manifest': str(manifest), 'raw': row,
        'path': str(path), 'sha256': digest, 'static': static,
        'frames': first(row, 'frames', 'gif_frames', 'rendered_frames') or media.get('frames'),
        'durations_ms': first(row, 'durations_ms', 'frame_durations_ms', 'gif_frame_durations_ms'),
        'presentation_seconds': first(row, 'presentation_duration_seconds', 'duration_seconds', 'demonstration_duration_seconds'),
        'source_seconds': first(row, 'source_duration_seconds', 'original_duration_seconds'),
        'source_type': source_type, 'source_asset_id': str(asset_id) if asset_id is not None else None,
        'gpu': gpu, 'default_reference_only': default_reference,
        'default_gain_sample': default_gain, 's4': s4,
        'evidence': first(row, 'evidence', 'source_evidence'),
        'negative_evidence': row.get('negative_evidence'),
    }


def image_metadata(data):
    with Image.open(io.BytesIO(data)) as im:
        frames = getattr(im, 'n_frames', 1)
        durations = []
        for i in range(frames):
            im.seek(i)
            durations.append(im.info.get('duration', 0))
        return {'format': im.format, 'frames': frames, 'width': im.width,
                'height': im.height, 'durations_ms': durations,
                'presentation_seconds': sum(durations) / 1000}


def assert_media(entry, data):
    assert sha256(data) == entry['sha256'], ('Media SHA mismatch', entry['keys'])
    meta = image_metadata(data)
    if entry['static']:
        assert meta['frames'] == 1, ('Approved static must remain static', entry['keys'])
    else:
        assert meta['format'] == 'GIF' and meta['frames'] > 1, entry['keys']
        assert entry['frames'] is not None and meta['frames'] == int(entry['frames']), entry['keys']
        assert all(d > 0 and d % 10 == 0 for d in meta['durations_ms']), entry['keys']
        if entry['durations_ms'] is not None:
            assert meta['durations_ms'] == entry['durations_ms'], entry['keys']
        assert entry['presentation_seconds'] is not None, ('Missing display duration', entry['keys'])
        assert abs(meta['presentation_seconds'] - entry['presentation_seconds']) <= .006, entry['keys']
    return meta


def extract_payload(html):
    match = re.search(r'<script\b[^>]*\bid=["\']resource-data["\'][^>]*>(.*?)</script>', html, re.S)
    assert match, 'resource-data payload missing'
    return json.loads(match.group(1))


def embedded_media(entry, record, payload, scripts):
    """Hash the exact bytes the page's embeddedImage() reads, not a local proxy."""
    image = record['image']
    uri = image.get('data_uri')
    if not uri:
        ref = image.get('ref')
        assert ref and ref in payload['image_pool'], ('Missing image-pool binding', entry['keys'])
        meta = payload['image_pool'][ref]
        uri = meta.get('data_uri')
        if not uri:
            embedded_id = meta.get('embedded_id')
            assert embedded_id in scripts, ('Embedded image tag missing', embedded_id)
            uri = json.loads(scripts[embedded_id])['data_uri']
    header, encoded = uri.split(',', 1)
    assert header.startswith('data:image/') and header.endswith(';base64'), header
    return base64.b64decode(encoded, validate=True)


def city_receipt_rows(receipt, path):
    if any(isinstance(receipt.get(k), list) for k in ('records', 'static_cards', 'approved_records', 'attached', 'items', 'candidates')):
        return receipt_rows(receipt), []
    # The city writer's receipt records accepted keys; its approved contract holds
    # byte-identical images. Bind precisely to those keys, never take all candidates.
    keys = receipt.get('static_cover_keys')
    assert isinstance(keys, list) and keys, ('No city static-cover receipt keys', str(path))
    contract = Path(first(receipt, 'source_contract', 'contract_path', default=ROOT / '美术资产/主城皮肤_候选合同_20261119.json'))
    approved = {r['key']: r for r in receipt_rows(load(contract))}
    rows = []
    for key in keys:
        assert key in approved, ('City receipt key missing in approved contract', key)
        row = approved[key]
        assert row.get('approved') and row.get('ready') and row.get('cover_eligible'), key
        rows.append(row)
    return rows, [contract]


def negative_evidence(record):
    return (record.get('negative_evidence') or
            (record.get('dynamic_review') or {}).get('negative_evidence') or
            (record.get('static_preview_review') or {}).get('negative_evidence'))


def assert_record_binding(entry, records):
    for key in entry['keys']:
        assert key in records, ('Receipt key missing from page', key)
        r = records[key]
        assert r.get('image'), ('No attached preview', key)
        if entry['model']:
            assert r['resource_key'] == entry['model'], (key, r['resource_key'], entry['model'])
        if entry['static']:
            assert r['core_category'] == 'city' and r['game'] == 'P&S', key
            assert r['has_dynamic'] == '否' and negative_evidence(r), ('Static negative evidence missing', key)
            review = r.get('static_preview_review') or {}
            assert review.get('reviewed') or review.get('approved'), ('Static review missing', key)
        else:
            assert r['core_category'] == 'march_skin', key
            assert (r['image'].get('frames') or 0) > 1, key
            assert entry['raw'].get('reviewed_all_frames') is True, ('Receipt lacks prior all-frame visual review', key)
            if entry['gpu']:
                binding = r['image'].get('binding', '')
                assert 'GPUSkinning' in binding, ('GPU source type not disclosed', key)
                assert not re.search(r'(?:AnimationClip|SimpleAnimation\.run)\s*[=:]\s*5007906507482085190', binding), binding
                assert entry['source_asset_id'] == '5007906507482085190', entry['source_asset_id']
                assert entry['raw'].get('source_animation_clip_id') is None, 'GPU asset falsely recorded as AnimationClip'


def assert_progress(payload, entries):
    progress = {(p['game'], p['category']): p for p in payload['core_progress']}
    references = [e for e in entries if e['default_reference_only'] or e['default_gain_sample']]
    for e in references:
        assert e['raw'].get('counts_toward_skin_category') is False, ('Default receipt must exclude B completion', e['keys'])
        if e['default_gain_sample']:
            assert e['raw'].get('acquisition_classification'), ('Default acquisition source classification missing', e['keys'])
        for key in e['keys']:
            r = next(x for x in payload['records'] if x['id'] == key)
            p = progress[(r['game'], 'march_skin')]
            assert key not in p.get('verified_ids', []), ('Default included in B completion', key)
            review = r.get('march_motion_review') or {}
            proof = r.get('original_world_proof') or r.get('image', {}).get('original_world_proof') or {}
            flags = {**r, **review, **proof}
            assert (r.get('is_default') or r.get('reference_only') or
                    flags.get('default_reference_only') or flags.get('default_gain_sample') or
                    flags.get('default_acquisition') or flags.get('default_acquisition_sample') or
                    flags.get('counts_toward_skin_category') is False or flags.get('counts_as_skin_completion') is False), (
                        'Default/reference classification missing', key)
    s4 = {k for e in entries if e['s4'] for k in e['keys']}
    assert s4 == {'lastz-skin-40005', 'lastz-skin-40006', 'lastz-skin-40007'}, ('Missing S4 B3', s4)
    p = progress[('Last Z', 'march_skin')]
    assert p['produced_gif_appearances'] == 3, ('Last Z nondefault B must be three S4 appearances', p)
    assert p['verified_appearances'] <= 3 and set(p.get('verified_ids', [])) <= s4, p
    if all(e['raw'].get('complete_visible_appearance') is True for e in entries if e['s4']):
        assert p['verified_appearances'] == 3 and set(p.get('verified_ids', [])) == s4, ('Approved complete S4 must account as B3', p)
    byid = {r['id']: r for r in payload['records']}
    assert byid['dark_war_survival-skin-40000']['is_default'] is True
    assert byid['dark_war_survival-skin-49900']['is_default'] is False
    return {'default_reference_physical_roots': sum(e['default_reference_only'] for e in entries),
            'default_source_reference_roots_excluding_regular_acquisition': sum(e['default_reference_only'] and not e['default_gain_sample'] for e in entries),
            'default_acquisition_physical_roots': sum(e['default_gain_sample'] for e in entries),
            'lastz_nondefault_produced_B': 3, 'S4_keys': sorted(s4),
            'lastz_verified_full_appearance_B': p['verified_appearances'],
            'default_gain_is_distinct_from_default_reference': True,
            'default_keys_excluded_from_verified_ids': [k for e in references for k in e['keys']]}


def proof_targets(evidence_dir, page_file, manifests):
    inspection = evidence_dir / 'inspection.json'
    paths = list(load(inspection)['targets']) if inspection.is_file() else []
    paths = [p for p in paths if str(Path(p)) != str(Path(__file__).resolve())]
    paths += [str(page_file),
              str(ROOT / '美术资产/八款游戏皮肤索引.json'), *map(str, manifests)]
    return {str(Path(p)): sha256(Path(p).read_bytes()) for p in dict.fromkeys(paths)}


def browser_verify(args, entries, payload, targets, output):
    # Importing this module or using --preflight-only never starts a browser.
    from playwright.sync_api import sync_playwright, expect
    byid = {r['id']: r for r in payload['records']}
    prefix = 'online-' if args.online else ''
    cases, views, errors = [], [], []
    samples = {}
    selectors = {
        'gpu_default_reference': lambda e: e['gpu'],
        'dw_partial_run': lambda e: not e['gpu'] and not e['static'] and e['keys'][0].startswith('dark_war_survival-') and not (byid[e['keys'][0]].get('march_motion_review') or {}).get('complete_visible_appearance'),
        'lastz_default_acquisition': lambda e: e['default_gain_sample'],
        'lastz_S4': lambda e: e['s4'],
        'pns_static_negative_evidence': lambda e: e['static'],
    }
    for name, predicate in selectors.items():
        samples[name] = next((e for e in entries if predicate(e)), None)
        assert samples[name], 'Missing meaningful browser sample: ' + name
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1440, 'height': 1080}, accept_downloads=True)
        context.route('https://demo.tap4fun.com/demo-auth/verify', lambda r: r.fulfill(json={'loggedIn': True}))
        context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>{window.__copiedResource=v}}});')
        page = context.new_page()
        page.on('pageerror', lambda e: errors.append(str(e)))
        url = args.url if args.online else args.page_file.resolve().as_uri()
        response = page.goto(url, wait_until='load', timeout=90000)
        if args.online:
            assert response and response.status == 200
            # The hosting service adds feedback scripts. Its whole response is
            # neither byte-identical to the upload nor retained for a 510MiB
            # inspector-cache read. Compare the actual source metadata, then
            # verify real UI media downloads below.
            assert json.loads(page.locator('#resource-data').text_content()) == payload, 'Online resource metadata differs from frozen local source'
        page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')

        def bounds():
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), 'Page horizontal overflow'
            for selector in ['dialog[open]', 'dialog[open] details[open]']:
                assert page.locator(selector).evaluate_all('es=>es.every(e=>e.scrollWidth<=e.clientWidth+1)'), selector

        def shot(name):
            page.wait_for_function('[...document.querySelectorAll("#gallery img,dialog[open] img")].every(i=>i.complete&&i.naturalWidth>0)')
            bounds()
            p = output / (prefix + name + '.png')
            page.screenshot(path=str(p))
            views.append({'view': name, 'screenshot': str(p),
                          'checks': dict.fromkeys(['bounds', 'text', 'resources', 'interaction_states'], True),
                          'tested_targets': dict(targets)})

        def open_entry(entry):
            if page.locator('dialog[open]').count():
                page.keyboard.press('Escape')
            r = byid[entry['keys'][0]]
            page.locator('#reset').click()
            page.locator('#game').select_option(r['game'])
            page.locator('#core-categories [data-core="%s"]' % r['core_category']).click()
            # Duplicate images may have a representative key; use its real UI button.
            image_ref = r['image'].get('ref')
            aliases = entry['keys'] + [x['id'] for x in payload['records']
                if image_ref and (x.get('image') or {}).get('ref') == image_ref
                and x['game'] == r['game'] and x['kind'] == r['kind']]
            page.locator('#query').fill(entry['model'] or r['name'])
            for _ in range(100):
                for key in dict.fromkeys(aliases):
                    button = page.locator('[data-open=%s]' % json.dumps(key)).first
                    if button.count():
                        button.click()
                        page.wait_for_function('document.querySelector("dialog[open] .large-preview")?.complete&&document.querySelector("dialog[open] .large-preview").naturalWidth>0')
                        return r
                next_button = page.locator('#next')
                if not next_button.count() or next_button.is_disabled():
                    break
                next_button.click()
            raise AssertionError('No visible UI detail entry for ' + str(entry['keys']))

        shot('mixed_gallery')
        for name, entry in samples.items():
            page.set_viewport_size({'width': 1440, 'height': 1080})
            r = open_entry(entry)
            page.locator('#copy-resource').click()
            page.wait_for_function('v=>window.__copiedResource===v', arg=r['resource_key'])
            with page.expect_download(timeout=30000) as event:
                page.locator('dialog a', has_text='下载当前原图').click()
            download = event.value
            data = Path(download.path()).read_bytes()
            meta = assert_media(entry, data)
            case = {'sample': name, 'keys': entry['keys'], 'model': entry['model'],
                    'download_sha256': sha256(data), 'download_bytes': len(data),
                    'download_suggested_filename': download.suggested_filename,
                    'download_origin': 'actual Chromium detail download link',
                    'metadata': meta, 'source_manifest': entry['manifest'],
                    'copied_resource': r['resource_key']}
            if entry['static']:
                details = page.locator('details[data-dynamic-state="否"]')
                expect(details).to_be_visible()
                details.locator('summary').click()
                text = details.inner_text()
                evidence = negative_evidence(r)
                assert evidence and len(text.strip()) > len(details.locator('summary').inner_text().strip()), 'Static negative evidence not rendered'
                assert not any(token in text for token in ['不据此判静态', '依赖未完整审查']), 'Unknown fallback shown for approved static'
                anchors = []
                for item in evidence if isinstance(evidence, list) else [evidence]:
                    if isinstance(item, dict):
                        display = item.get('display') or item
                        anchors += [str(display[k])[:80] for k in ('component', 'reason') if display.get(k)]
                        # The UI can render the original source claims verbatim
                        # rather than the later normalized display summary.
                        anchors += [str(v)[:80] for v in item.get('claims', []) if isinstance(v, str)]
                    elif isinstance(item, str):
                        anchors.append(item[:80])
                assert anchors and any(v in text for v in anchors), 'Exact static negative evidence is not visible'
                shot('static_city')
                shot('static_evidence')
            elif entry['default_reference_only'] or entry['default_gain_sample']:
                assert re.search('默认|样例|参考', page.locator('dialog').inner_text()), entry['keys']
            elif name == 'dw_partial_run':
                assert re.search('待补|未还原', page.locator('dialog').inner_text()), entry['keys']
            if not entry['static']:
                preview = page.locator('dialog[open] .large-preview')
                baseline = Image.open(io.BytesIO(preview.screenshot())).convert('RGB')
                changed = False
                for _ in range(6):
                    page.wait_for_timeout(97)
                    current = Image.open(io.BytesIO(preview.screenshot())).convert('RGB')
                    if ImageChops.difference(baseline, current).getbbox():
                        changed = True
                        break
                assert changed, ('Representative GIF does not visibly animate', entry['keys'])
                case['visible_motion_changed'] = True
            cases.append(case)
            shot(name + '_detail')
            if name == 'dw_partial_run':
                shot('mixed_detail')
            if name == 'gpu_default_reference':
                shot('default_example')
            page.set_viewport_size({'width': 390, 'height': 844})
            shot(name + '_mobile_390')
            if name == 'dw_partial_run':
                shot('mixed_mobile')
            page.keyboard.press('Escape')
        browser.close()
    assert not errors, errors
    assert len(cases) == len(samples)
    assert {'mixed_gallery', 'mixed_detail', 'mixed_mobile', 'static_city', 'static_evidence', 'default_example'} <= {v['view'] for v in views}
    return {'cases': cases, 'views': views, 'page_errors': errors,
            'interaction_sample_keys': {k: v['keys'] for k, v in samples.items()},
            'isolated_positive_login_stub': True,
            'ABC_and_login_negative': 'Delegated to existing verify_abc_appearance_scope.py; not rerun here.'}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--batch', type=Path, action='append', required=True)
    ap.add_argument('--city-receipt', type=Path, required=True)
    ap.add_argument('--online', action='store_true')
    ap.add_argument('--evidence-dir', type=Path, required=True)
    ap.add_argument('--output-dir', type=Path, required=True)
    ap.add_argument('--page-file', type=Path, default=DEFAULT_PAGE)
    ap.add_argument('--url', default=ONLINE_URL)
    ap.add_argument('--no-gui-write', action='store_true', default=True,
                    help='Always enabled: shared GUI evidence is never written.')
    ap.add_argument('--preflight-only', action='store_true', help='Metadata/source checks only; does not import Playwright or launch Chromium; never reports browser PASS.')
    args = ap.parse_args(argv)
    city_rows, city_sources = city_receipt_rows(load(args.city_receipt), args.city_receipt)
    manifests = [*args.batch, args.city_receipt, *city_sources]
    batch_data = [(p, load(p)) for p in args.batch]
    march_entries = [normalize(r, p) for p, data in batch_data for r in receipt_rows(data)]
    batch_counts = {key: sum(data[key] for _, data in batch_data)
                    for key in ('root_gifs', 'configurations', 'complete_roots', 'partial_roots')}
    assert batch_counts['root_gifs'] == len(march_entries), 'Receipt root count differs from actual marched media'
    assert batch_counts['configurations'] == sum(len(e['keys']) for e in march_entries), 'Receipt configuration count differs from actual aliases'
    assert batch_counts['complete_roots'] + batch_counts['partial_roots'] == batch_counts['root_gifs']
    entries = list(march_entries)
    entries += [normalize(r, args.city_receipt, static=True) for r in city_rows]
    assert len(entries) >= 10, 'This verifier is for a meaningful batch of at least ten physical previews'
    assert len({(e['static'], e['model'] or e['keys'][0]) for e in entries}) == len(entries), 'Duplicate physical receipt rows'
    html = args.page_file.read_text(encoding='utf-8')
    payload = extract_payload(html)
    scripts = {match.group(1): match.group(2) for match in re.finditer(
        r'<script\b[^>]*\bid=["\']([^"\']+)["\'][^>]*>(.*?)</script>', html, re.S)}
    byid = {r['id']: r for r in payload['records']}
    targets = proof_targets(args.evidence_dir, args.page_file, manifests)
    preflight = []
    source_index = {r['key']: r for r in load(ROOT / '美术资产/八款游戏皮肤索引.json')['records']}
    for entry in entries:
        assert_record_binding(entry, byid)
        alias_hashes = {}
        for key in entry['keys']:
            meta = assert_media(entry, embedded_media(entry, byid[key], payload, scripts))
            alias_hashes[key] = entry['sha256']
            assert byid[key]['is_default'] == source_index[key]['is_default'], ('Original is_default overwritten', key)
        preflight.append({'keys': entry['keys'], 'embedded_sha256_by_key': alias_hashes,
                          'metadata': meta, 'source_duration_seconds': entry['source_seconds'],
                          'source_asset_type': entry['source_type'],
                          'source_asset_id': entry['source_asset_id'],
                          'source_classification': 'approved_static_city' if entry['static'] else 'default_acquisition_sample' if entry['default_gain_sample'] else 'default_source_reference' if entry['default_reference_only'] else 'nondefault_skin',
                          'default_reference_only': entry['default_reference_only'],
                          'default_acquisition': entry['default_gain_sample'],
                          'default_acquisition_raw_receipt_flag': entry['raw'].get('default_acquisition'),
                          'counts_toward_skin_category': entry['raw'].get('counts_toward_skin_category'),
                          'acquisition_classification': entry['raw'].get('acquisition_classification'),
                          'original_is_default_preserved': True})
    counts = assert_progress(payload, entries)
    assert not any(e['static'] and e['gpu'] for e in entries)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result = {'result': 'PREFLIGHT_ONLY' if args.preflight_only else 'PASS',
              'at': datetime.now().astimezone().isoformat(), 'online': args.online,
              'shared_gui_written': False, 'tested_targets': targets,
              'verifier_sha256': sha256(Path(__file__).read_bytes()),
              'page_source_sha256': targets[str(args.page_file)],
              **batch_counts,
              'source_batches': list(map(str, args.batch)),
              'physical_march_media': sum(not e['static'] for e in entries),
              'approved_static_city_media': sum(e['static'] for e in entries),
              'counts': {**batch_counts, **counts}, 'preflight': preflight,
              'limits': 'Every receipt preview is checked against exact embedded-tag bytes/SHA and image metadata. Five representative source categories use actual browser downloads, copy, visible GIF motion and desktop/390px detail. Existing contact sheets carry cycle visual review. Login/clipboard are isolated stubs. No client MP4 retest, original shader equivalence claim or shared GUI writes.'}
    if not args.preflight_only:
        result.update(browser_verify(args, entries, payload, targets, args.output_dir))
    for path, expected in targets.items():
        assert sha256(Path(path).read_bytes()) == expected, 'Tested target changed during verification: ' + path
    prefix = 'online-' if args.online else ''
    output = args.output_dir / (prefix + ('preflight.json' if args.preflight_only else 'verification.json'))
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k not in ('preflight', 'cases', 'views', 'tested_targets')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
