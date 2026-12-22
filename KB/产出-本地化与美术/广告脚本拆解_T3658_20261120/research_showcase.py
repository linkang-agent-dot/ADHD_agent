"""Read-only showcase research: cache source batches and rank thematic candidates."""
import concurrent.futures
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent
BASE = 'https://demo.tap4fun.com/showcase_e0dcba6e/'
PATTERN = re.compile(r'微恐|怪谈|伪人|海怪|海妖|人鱼|检测|异常|幽灵|寄生|监控|别开门|不是人')

def get_json(path):
    with urllib.request.urlopen(BASE + path, timeout=40) as response:
        return json.load(response)

def load_batch(key):
    target = ROOT / (key + '.json')
    if target.exists():
        data = json.loads(target.read_text(encoding='utf-8-sig'))
    else:
        data = get_json('data/' + key + '.json')
        target.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return key, data

index = get_json('data/index.json')
(ROOT / 'index_snapshot.json').write_text(json.dumps(index, ensure_ascii=False), encoding='utf-8')
keys = {b['key'] for b in index['batches'] if any(PATTERN.search(str(i.get('name', ''))+' '+str(i.get('full', ''))) for i in b.get('scope_items', []))}
keys.add('b97')
rows, errors = [], []
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    futures = {pool.submit(load_batch, key): key for key in sorted(keys)}
    for future in concurrent.futures.as_completed(futures):
        try:
            key, data = future.result()
            for item in data.get('items', []):
                if not PATTERN.search(str(item.get('name', ''))+' '+str(item.get('full', ''))+' '+str(item.get('gtags', ''))):
                    continue
                row = dict(item)
                row['batch_key'] = key
                row['source_url'] = BASE + '?batch=' + key + '&video=' + urllib.parse.quote(item.get('mp4') or '', safe='')
                rows.append(row)
        except Exception as exc:
            errors.append({'batch': futures[future], 'error': str(exc)})

metrics = ['r3', 'r15', 'ctr', 'ir', 'cpi']
complete = [r for r in rows if all(isinstance(r.get(m), (int, float)) and r[m] > 0 for m in metrics) and r.get('mp4')]
for row in complete:
    percentiles = {}
    for metric in metrics:
        values = [r[metric] for r in complete]
        percentiles[metric] = sum((v >= row[metric]) if metric == 'cpi' else (v <= row[metric]) for v in values)/len(values)
    row['metric_percentiles'] = percentiles
    row['weakest_percentile'] = min(percentiles.values())
    row['mean_percentile'] = sum(percentiles.values()) / len(metrics)
ranked = sorted(complete, key=lambda r:(r['weakest_percentile'], r['mean_percentile']), reverse=True)
report = {'candidate_count': len(rows), 'complete_count': len(complete), 'batches': len(keys), 'errors': errors, 'method': 'Keyword-scoped relative percentiles, cpi lower is better; prioritize weakest of five metrics, then mean. Different batches are observational references, not a controlled experiment.', 'rows': rows, 'ranked_ids': [[r['batch_key'], r['id']] for r in ranked]}
(ROOT/'微恐候选_指标原始与排序.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k:report[k] for k in ['candidate_count','complete_count','batches','errors']}, ensure_ascii=False))
for row in ranked[:24]:
    print(json.dumps({k:row.get(k) for k in ['batch_key','id','name','dur','spend','cpi','ctr','ir','r3','r15','weakest_percentile','audience','data_quality']}, ensure_ascii=False)[:1500])
