import json,hashlib
from pathlib import Path
p=Path(__file__).parent;r2=p/'第二轮_20261119';draft=json.loads((r2/'钓鱼_25条文案_15语翻译草稿_待审_20261119.json').read_text(encoding='utf-8'));checks={b:json.loads((p/('scan_'+b+'.json')).read_text(encoding='utf-8'))['i18n']['checks'] for b in ['df','audit']}
assert all(r['source_line_df']==checks['df'][r['keys'][0]]['line'] and r['source_line_audit']==checks['audit'][r['keys'][0]]['line'] for r in draft['rows'])
out={'physical_source_lines_25rows_both_branches':'pass','draft_sha256':hashlib.sha256((r2/'钓鱼_25条文案_15语翻译草稿_待审_20261119.json').read_bytes()).hexdigest(),'html_sha256':hashlib.sha256((p.parent/'钓鱼资源到位扫描_20261119.html').read_bytes()).hexdigest()};(r2/'final_draft_coordinates_check.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out))
