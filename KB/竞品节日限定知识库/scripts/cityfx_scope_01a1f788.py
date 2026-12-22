"""D-city-FX owned source inventory. Reads shared sources; writes only this task's staging."""
import csv, hashlib, json
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '美术资产/交付暂存/D主城特效_20261120/01a1f788'
BASE = Path('D:/gamelab_cache/last_war/city_dlc_20261119')
OUT.mkdir(parents=True, exist_ok=True)
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
index = ROOT / '美术资产/八款游戏皮肤索引.json'
rows = [r for r in read(index)['records'] if r['kind'] == '主城特效']
assert len(rows) == 36
section = ''; dirs = {}; paths = {}; bundles = {}; by_path = {}
manifest = BASE / 'gameres'
for line in manifest.read_text(encoding='utf-8').splitlines():
    if line.startswith('['): section = line; continue
    if not line: continue
    p = next(csv.reader([line]))
    if section == '[Directories]': dirs[int(p[0])] = p[1]
    elif section == '[Paths]': paths[int(p[0])] = dirs[int(p[1])] + '/' + p[2]
    elif section == '[Bundles]':
        bid = int(p[0]); bundles[bid] = dict(id=bid, name=p[1], crc=int(p[2]), size=int(p[3]), dependencies=[int(x) for x in p[5].split('|') if x])
        for pid in p[4].split('|'):
            if pid: by_path.setdefault(paths[int(pid)].lower(), []).append(bid)
for r in rows:
    r['task_status'] = 'pending_source'
    if r['game'] != 'Last War': continue
    model = r['resource_keys'].get('model_world')
    if not model:
        r['task_status'] = 'source_no_effect_baseline'; continue
    matches = [p for p in by_path if p.endswith('/' + model.lower() + '.prefab')]
    r['official_world_paths'] = matches
    roots = list(dict.fromkeys(b for p in matches for b in by_path[p]))
    todo = list(roots); closure = set()
    while todo:
        bid = todo.pop()
        if bid in closure: continue
        closure.add(bid); todo.extend(bundles[bid]['dependencies'])
    r['root_bundles'] = [bundles[b] for b in roots]
    r['closure'] = [bundles[b] for b in sorted(closure)]
    r['closure_bytes'] = sum(bundles[b]['size'] for b in closure)
    r['task_status'] = 'official_path_mapped' if len(matches) == 1 else 'world_path_unresolved'
source = Path(next(r['source'] for r in rows if r['game'] == 'Last War'))
with source.open(encoding='utf-8-sig', newline='') as f: table = list(csv.DictReader(f))
defaults = [r for r in table if r.get('id') in ['10000','10001'] or r.get('type') == '1' and not r.get('model_world')]
proof = dict(at=datetime.now().astimezone().isoformat(), uuid='01a1f788-4657-7450-8dc6-717cf2bd67d4', source_index=str(index), source_index_sha256=sha(index), official_index=str(manifest), official_index_sha256=sha(manifest), records=rows, default_city_source_candidates=defaults, website_modified=False, qualified_new=0)
(OUT / 'scope.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
default_path='assets/main/prefabs/building/building_10100035_world.prefab'
default_roots=by_path.get(default_path,[]);todo=list(default_roots);closure=set()
while todo:
    bid=todo.pop()
    if bid in closure:continue
    closure.add(bid);todo.extend(bundles[bid]['dependencies'])
(OUT/'default_city_candidate.json').write_text(json.dumps(dict(path=default_path,root_bundles=[bundles[b] for b in default_roots],closure=[bundles[b] for b in sorted(closure)],source='Original BuildPointInfo.GetModelPathById missing/empty skin-model fallback; level-specific building table not recovered, so this candidate is not yet approved as the chosen default host.'),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(out=str(OUT), lw=[dict(id=r['skin_id'], name=r['name'], status=r['task_status'], world=r.get('official_world_paths'), bundle_count=len(r.get('closure', [])), bytes=r.get('closure_bytes')) for r in rows if r['game']=='Last War'], default_candidates=defaults), ensure_ascii=False, indent=2))
