"""Read-only prefab style inventory; reuse the established rect parser. No Unity access.

python unity_prefab_style_audit.py --prefab <file> [--prefab ...] --out <json>
Records exact node paths, serialized visual fields and source hashes for comparisons.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

from x3_prefab_rect_dump import parse, path_of

sys.stdout.reconfigure(encoding='utf-8')


def inspect(path):
    raw = path.read_text(encoding='utf-8-sig')
    rt, fonts = parse(str(path))
    nodes = {}
    for tid, item in rt.items():
        node = dict(item, path=path_of(rt, tid), components=[])
        nodes[item['go']] = node
    nested = []
    for match in re.finditer(r'^--- !u!(\d+) &(-?\d+).*?\n(.*?)(?=^--- !u!|\Z)', raw, re.M | re.S):
        cls, fid, body = match.groups()
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        if cls == '1001':
            nested.append({'fileID': fid, 'sources': re.findall(r'm_SourcePrefab: (.*)', body)})
        if not go or go.group(1) not in nodes or cls in ('1', '224', '4'):
            continue
        fields = {}
        for line in body.splitlines():
            key, sep, value = line.strip().partition(': ')
            if sep and (key in ('m_Script', 'm_Sprite', 'm_Color', 'm_Font', 'm_FontSize',
                                 'm_BestFit', 'm_MinSize', 'm_MaxSize', 'm_Alignment',
                                 'm_HorizontalOverflow', 'm_VerticalOverflow',
                                 'm_Type', 'm_PreserveAspect', 'm_RaycastTarget',
                                 'languageKey', 'm_Text', 'm_Horizontal', 'm_Vertical',
                                 'm_CellSize', 'm_Spacing', 'm_Padding', 'm_ChildAlignment',
                                 'm_ChildControlWidth', 'm_ChildControlHeight',
                                 'm_HorizontalFit', 'm_VerticalFit', 'm_EffectColor',
                                 'm_EffectDistance', 'm_Viewport', 'm_Content', 'root',
                                 'm_ResizeTextForBestFit', 'm_ResizeTextMinSize', 'm_ResizeTextMaxSize')):
                fields[key] = value
        nodes[go.group(1)]['components'].append({'class': cls, 'fileID': fid, **fields})
    return {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'nodes': list(nodes.values()), 'nested': nested}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prefab', action='append', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--detail', help='Regex selecting node paths to print with serialized fields')
    ap.add_argument('--guid-index', help='Optional GUID->Assets path cache; resolved paths are hints, not runtime proof')
    args = ap.parse_args()
    results = [inspect(Path(p)) for p in args.prefab]
    if args.guid_index:
        index = json.loads(Path(args.guid_index).read_text(encoding='utf-8'))
        for row in results:
            for node in row['nodes']:
                for comp in node['components']:
                    match = re.search(r'guid: ([0-9a-f]{32})', comp.get('m_Sprite', ''))
                    if match:
                        comp['sprite_path_hint'] = index.get(match.group(1))
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    for row in results:
        font = Counter(c['m_FontSize'] for n in row['nodes'] for c in n['components'] if 'm_FontSize' in c)
        paths = [n['path'] for n in row['nodes'] if n['path'].count('/') <= 2]
        print(Path(row['path']).name, 'nodes=', len(row['nodes']), 'fonts=', dict(font), 'nested=', len(row['nested']))
        print(' | '.join(paths))
        if args.detail:
            for node in row['nodes']:
                if re.search(args.detail, node['path']):
                    print(json.dumps(node, ensure_ascii=False))
