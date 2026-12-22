"""Compare two saved project-list snapshots; never imply unchanged file contents."""
import argparse
import json
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--old',type=Path,required=True)
ap.add_argument('--new',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args()
old=json.loads(args.old.read_text(encoding='utf-8'))
new=json.loads(args.new.read_text(encoding='utf-8'))
assert isinstance(old,dict) and isinstance(new,dict)
a={r['dir']:r for r in old['items']}; b={r['dir']:r for r in new['items']}
receipt=json.loads(args.new.with_name(args.new.name+'.receipt.json').read_text(encoding='utf-8'))
assert receipt['exit']==0 and receipt['http']==200
changes=[{'project':k,'old':a[k].get('module_counts'),'new':b[k].get('module_counts')}
         for k in sorted(a.keys() & b.keys()) if a[k].get('module_counts')!=b[k].get('module_counts')]
result={'checked_at':receipt['at_end'],'projects':len(b),'added':sorted(b.keys()-a.keys()),
        'removed':sorted(a.keys()-b.keys()),'table_count_changes':changes,
        'same_sync_timestamp':old.get('synced_at')==new.get('synced_at'),
        'scope':'project list and module counts only; no per-file content rehash',
        'baseline':args.old.name,'snapshot':args.new.name}
args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
