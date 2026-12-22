"""Stage immutable worker-specific exact-archive recovery plans; no source mutation."""
import argparse,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('D:/CompetitorRender/SSCity_01a1f316_20261120')
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);a=ap.parse_args();assert a.revision.isascii() and a.revision.replace('_','').isalnum()
plan=json.loads((A/'缺失原帧ZIP_恢复定位.json').read_text(encoding='utf-8-sig'));outputs=[]
assert shutil.disk_usage('D:/').free>=5*2**30
for worker in sorted({c['worker'] for r in plan['records'] for c in r['candidates']}):
 rows=[]
 for r in plan['records']:
  selected=[c for c in r['candidates'] if c['worker']==worker]
  if selected:rows.append(dict(r,candidates=selected))
 d=E/'恢复输入'/('archive_'+worker+'_'+a.revision);assert not d.exists();d.mkdir(parents=True)
 (d/'plan.json').write_text(json.dumps({'worker':worker,'records':rows,'scope':plan['recovery_scope']},ensure_ascii=False,indent=2),encoding='utf-8')
 shutil.copyfile(Path(__file__).with_name('ss_archive_recovery_worker_01a1f316.py'),d/'recover.py');outputs.append({'worker':worker,'input':str(d),'IDs':len(rows)})
print(json.dumps(outputs,ensure_ascii=False))
