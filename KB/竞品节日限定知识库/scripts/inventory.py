"""Read saved gamelab/radar sources; never downloads packages or changes the radar.

Usage: python -X utf8 scripts/inventory.py --evidence evidence/20261116 --radar C:/Users/linkang/game-radar
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from bs4 import BeautifulSoup


def identity(url):
    if 'apps.apple.com' in url:
        m = re.search(r'/id(\d+)', url)
        return 'apple:' + m.group(1) if m else None
    if 'play.google.com' in url:
        value = parse_qs(urlparse(url).query).get('id', [])
        return 'gplay:' + value[0] if value else None
    return None


def normalized(name):
    return re.sub(r'[^\w]', '', name.casefold())


def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('--evidence', type=Path, required=True)
    ap.add_argument('--radar', type=Path, required=True)
    ap.add_argument('--radar-file', type=Path, help='saved HTML snapshot; defaults to radar/output/latest.html')
    args = ap.parse_args()
    ev = args.evidence
    live_source = args.radar / 'output/latest.html'
    source = args.radar_file or live_source
    radar_bytes = source.read_bytes()
    soup = BeautifulSoup(radar_bytes.decode('utf-8'), 'html.parser')
    projects = json.loads((ev / 'gamelab_projects.json').read_text(encoding='utf-8'))
    by_id = {}
    by_name = {}
    games = {}
    for p in projects['items']:
        key = 'gamelab:' + p['dir']
        root = json.loads((ev / ('root_' + p['dir'] + '.json')).read_text(encoding='utf-8'))
        dirs = [x['name'] for x in root.get('items', []) if x.get('dir')]
        files = {x['name']: x for x in root.get('items', []) if not x.get('dir')}
        games[key] = {'key': key, 'name': p.get('name_cn') or p['name'],
                      'name_en': p['name'], 'gamelab_dir': p['dir'],
                      'stores': p.get('stores', []), 'module_counts': p.get('module_counts', {}),
                      'root_dirs': dirs, 'metadata_url': files.get('gamelab.json', {}).get('url'),
                      'signals': [], 'recommendations': []}
        for store in p.get('stores', []):
            sid = identity(store['url'])
            if sid:
                by_id[sid] = key
        for name in (p['name'], p.get('name_cn')):
            if name:
                by_name[normalized(name)] = key

    chart_rows = []
    for cc in ('cn', 'us', 'jp'):
        pane = soup.select_one('#p-' + cc)
        for chart in pane.select('.charts .chart'):
            label = chart.h4.get_text(' ', strip=True)
            label = re.sub(r'\s+\d+$', '', label)
            kind = 'grossing' if '畅销' in label else 'paid' if '付费' in label else 'free'
            for a in chart.select('a.rowi'):
                sid = identity(a.get('href', ''))
                nm = a.select_one('.nm').get_text(' ', strip=True)
                if sid is None:
                    continue
                chart_rows.append({'id': sid, 'name': nm, 'region': cc,
                                   'label': label, 'kind': kind,
                                   'rank': int(a.select_one('.rk').get_text(strip=True)),
                                   'url': a['href']})

    # A grossing list identical to the free list provides no independent revenue evidence.
    invalid = []
    for cc in ('cn', 'us', 'jp'):
        for platform in ('gplay', 'apple'):
            a = [(x['id'], x['rank']) for x in chart_rows if x['region'] == cc and x['id'].startswith(platform + ':') and x['kind'] == 'free']
            b = [(x['id'], x['rank']) for x in chart_rows if x['region'] == cc and x['id'].startswith(platform + ':') and x['kind'] == 'grossing']
            if a and a == b:
                invalid.append(platform + ':' + cc)

    for x in chart_rows:
        key = by_id.get(x['id']) or by_name.get(normalized(x['name'])) or x['id']
        by_id[x['id']] = key
        by_name[normalized(x['name'])] = key
        games.setdefault(key, {'key': key, 'name': x['name'], 'gamelab_dir': None,
                               'stores': [], 'signals': [], 'recommendations': []})
        x['valid_heat'] = not (x['kind'] == 'grossing' and x['id'].split(':')[0] + ':' + x['region'] in invalid)
        games[key]['signals'].append(x)

    for card in soup.select('#p-reco .acard'):
        link = next((a.get('href') for a in card.select('a') if identity(a.get('href', ''))), None)
        if not link:
            continue
        key = by_id.get(identity(link))
        if key:
            games[key]['recommendations'].append(card.get_text(' ', strip=True))

    watchlist = []
    activity = soup.select_one('#p-activity table')
    if activity:
        for row in activity.select('tr')[1:]:
            cells = row.select('td')
            if cells:
                watchlist.append(cells[0].get_text(' ', strip=True))
    # The fixed non-SLG watchlist is retained even if a title is absent from today's charts.
    for name in watchlist:
        key = by_name.get(normalized(name)) or 'watch:' + name
        games.setdefault(key, {'key': key, 'name': name, 'gamelab_dir': None,
                               'stores': [], 'signals': [], 'recommendations': []})
        games[key]['fixed_watchlist'] = True

    output = {'radar_header': soup.header.get_text(' ', strip=True),
              'radar_source': str(source), 'radar_source_live': str(live_source),
              'radar_sha256': hashlib.sha256(radar_bytes).hexdigest(),
              'previous_sha256': hashlib.sha256((args.radar / 'data/previous.json').read_bytes()).hexdigest(),
              'gamelab_synced_at': projects.get('synced_at'), 'invalid_heat_lists': invalid,
              'chart_rows': len(chart_rows), 'games': list(games.values())}
    (ev / 'inventory.json').write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'games': len(games), 'gamelab': len(projects['items']),
                      'chart_rows': len(chart_rows), 'invalid_heat_lists': invalid,
                      'radar_only': [{'key': g['key'], 'name': g['name']} for g in games.values() if not g['gamelab_dir']]}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
