"""Read-only post-clean checks: live gallery routes, KB links, staged tools.

Uses the site's SHA route table, matching mediaURL(), rather than assuming
detail/media objects are hosted beneath the main HTML directory.
"""
import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import platform
from pathlib import Path
import shutil
import subprocess
import urllib.parse
import urllib.request

BASE = 'https://demo.tap4fun.com/gamelab-skin-library_c201/'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while b := f.read(4 * 1024 * 1024):
            h.update(b)
    return h.hexdigest()


def fetch(url, expected):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'CodexDiskCleanupVerification/1.0'}), timeout=30) as r:
        data = r.read()
        actual = hashlib.sha256(data).hexdigest()
        if r.status != 200 or actual != expected:
            raise ValueError('HTTP/SHA mismatch: ' + url)
        return data, {'url': url, 'status': r.status, 'bytes': len(data), 'sha256': actual}


def validate(evidence, output):
    evidence = Path(evidence)
    data = json.loads((evidence / 'online_resource_data.json').read_bytes())
    plan = json.loads((evidence / 'deep_review_frozen.json').read_bytes())
    routes = data['media_delivery']['routes']
    result = {'at': dt.datetime.now().astimezone().isoformat(), 'gallery': [], 'KB_links': [], 'KB_media': [], 'tools': []}
    _, result['manifest'] = fetch(plan['online_manifest_url'], plan['online_manifest_sha256'])

    def url(path, h):
        return urllib.parse.urljoin(BASE, routes.get(h, path))

    def check_record(r):
        try:
            raw, detail = fetch(url(r['detail_data_url'], r['detail_data_sha256']), r['detail_data_sha256'])
            detail_data = json.loads(raw)
            pool = detail_data['image_pool']
            ref = (detail_data['record'].get('image') or {}).get('ref')
            image = pool.get(ref) if ref else None
            if not image:
                image = next((x for x in pool.values() if x.get('url') and x.get('sha256')), None)
            if not image:
                raise ValueError('no image object in bound detail')
            _, media = fetch(url(image['url'], image['sha256']), image['sha256'])
            return {'id': r['id'], 'game': r['game'], 'name': r['name'], 'ok': True, 'detail': detail, 'media': media}
        except Exception as e:
            return {'id': r['id'], 'game': r['game'], 'ok': False, 'error': repr(e)}

    selected = []
    for game, count in [('Last War', 8), ('State of Survival', 8), ('WOS', 4)]:
        candidates = [r for r in data['records'] if r['game'] == game and r.get('detail_data_url') and (r.get('image') or {}).get('ref')]
        for i in range(count):
            selected.append(candidates[i * len(candidates) // count])
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for row in pool.map(check_record, selected):
            result['gallery'].append(row)
            print('GALLERY', row['id'], row['ok'], flush=True)

    prepared = json.loads((evidence / 'protection_and_sources.json').read_bytes())
    for link in prepared['KB_hyperlinks']:
        p = Path(link['target'])
        result['KB_links'].append({**link, 'ok': p.is_file(), 'sha256': sha(p) if p.is_file() else None})
    bindings = json.loads((evidence.parent / 'CompetitorSlim_20261123_01a20765' / 'published_bindings.json').read_bytes())
    seen = set()
    media = []
    for b in bindings['bindings']:
        for m in b.get('retained_media', []):
            p = m['path']
            if p.lower().startswith('c:\\adhd_agent\\kb\\竞品节日限定知识库\\') and p not in seen:
                seen.add(p)
                media.append(m)
    for i in range(min(20, len(media))):
        m = media[i * len(media) // min(20, len(media))]
        p = Path(m['path'])
        actual = sha(p) if p.is_file() else None
        result['KB_media'].append({'path': str(p), 'expected': m['sha256'], 'sha256': actual, 'ok': actual == m['sha256']})

    mapping_path = Path(r'E:\CompetitorRender\_tools\tool_path_map_20261123.json')
    mapping = json.loads(mapping_path.read_bytes())
    result['mapping_count'] = len(mapping['mappings'])
    result['mapping_equals_frozen'] = mapping['mappings'] == plan['tool_mappings']
    unique = {m['shared_path']: m for m in mapping['mappings']}
    result['mapping_SHA_checks'] = [{'path': p, 'ok': Path(p).is_file() and sha(p) == m['sha256']} for p, m in unique.items()]
    for name, arg in [('ffmpeg.exe', '-version'), ('vswhere.exe', '-?'), ('llvm-lipo.exe', '--version'), ('dsymutil.exe', '--version')]:
        paths = [Path(p) for p, m in unique.items() if m['tool'].lower() == name]
        paths.sort(key=lambda p: ('hostwin-arm64' in str(p).lower()) != ('arm64' in platform.machine().lower()))
        if not paths:
            continue
        p = paths[0]
        try:
            proc = subprocess.run([str(p), arg], cwd=str(p.parent), capture_output=True, text=True,
                                  encoding='utf-8', errors='replace', timeout=25, creationflags=subprocess.CREATE_NO_WINDOW)
            row = {'path': str(p), 'args': [arg], 'returncode': proc.returncode,
                   'stdout': proc.stdout[:3000], 'stderr': proc.stderr[:1500], 'ok': proc.returncode == 0}
        except Exception as e:
            row = {'path': str(p), 'args': [arg], 'ok': False, 'error': repr(e)}
        result['tools'].append(row)
        print('TOOL', name, row['ok'], flush=True)
        if sum(x['ok'] for x in result['tools']) >= 3:
            break
    result['free_bytes'] = {d: shutil.disk_usage(d + ':\\').free for d in 'CDE'}
    result['passed'] = (len(result['gallery']) == 20 and all(x['ok'] for x in result['gallery']) and
                        all(x['ok'] for x in result['KB_links'] + result['KB_media'] + result['mapping_SHA_checks']) and
                        result['mapping_equals_frozen'] and sum(x['ok'] for x in result['tools']) >= 3)
    Path(output).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    print('VALIDATION', result['passed'], output, flush=True)
    return result


def retry_tools(output):
    """Retry architecture selection only; retain successful HTTP/KB evidence."""
    result = json.loads(Path(output).read_bytes())
    result['tools_initial_attempt'] = result['tools']
    result['tools'] = [x for x in result['tools'] if x['ok']]
    mapping = json.loads(Path(r'E:\CompetitorRender\_tools\tool_path_map_20261123.json').read_bytes())
    for name, arg in [('llvm-lipo.exe', '--version'), ('dsymutil.exe', '--version')]:
        matches = {m['shared_path']: m for m in mapping['mappings'] if m['tool'].lower() == name}
        paths = sorted(matches, key=lambda p: ('hostwin-arm64' in p.lower()) != ('arm64' in platform.machine().lower()))
        if not paths:
            continue
        p = Path(paths[0])
        try:
            if sha(p) != matches[str(p)]['sha256']:
                raise ValueError('selected tool SHA differs from mapping')
            proc = subprocess.run([str(p), arg], cwd=str(p.parent), capture_output=True, text=True,
                                  encoding='utf-8', errors='replace', timeout=25, creationflags=subprocess.CREATE_NO_WINDOW)
            row = {'path': str(p), 'args': [arg], 'returncode': proc.returncode,
                   'stdout': proc.stdout[:3000], 'stderr': proc.stderr[:1500], 'ok': proc.returncode == 0}
        except Exception as e:
            row = {'path': str(p), 'args': [arg], 'ok': False, 'error': repr(e)}
        result['tools'].append(row)
        print('TOOL_RETRY', name, row['ok'], flush=True)
        if sum(x['ok'] for x in result['tools']) >= 3:
            break
    result['tools_rechecked_at'] = dt.datetime.now().astimezone().isoformat()
    result['free_bytes'] = {d: shutil.disk_usage(d + ':\\').free for d in 'CDE'}
    result['passed'] = (len(result['gallery']) == 20 and all(x['ok'] for x in result['gallery']) and
                        all(x['ok'] for x in result['KB_links'] + result['KB_media'] + result['mapping_SHA_checks']) and
                        result['mapping_equals_frozen'] and sum(x['ok'] for x in result['tools']) >= 3)
    Path(output).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    print('VALIDATION', result['passed'], output, flush=True)
    return result


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--evidence', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--retry-tools', action='store_true')
    args = ap.parse_args()
    r = retry_tools(args.output) if args.retry_tools else validate(args.evidence, args.output)
    raise SystemExit(0 if r['passed'] else 1)
