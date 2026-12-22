import hashlib,json
from pathlib import Path
import runtime_session3 as rs
R=Path(__file__).parent
p=R/'inspection.json';d=json.loads(p.read_text(encoding='utf-8'));old=json.loads((R.parent/'海域藏品入口修复_1345/inspection.json').read_text(encoding='utf-8'))
d['nodes'] += [n for n in old['nodes'] if n['path'].startswith('Shared UICardBookHandbook/') and n['path'] not in {x['path'] for x in d['nodes']}]
extra=[str(rs.sr.REPO/p) for p in rs.FILES[4:]]+[str(Path('D:/X3Worktrees/cardbook-handbook-prefab-master-20261120')/p) for p in rs.FILES[4:]]
for t in extra:
    if t not in d['targets']:d['targets'].append(t)
d['references'].append(str(rs.ROOT/'baseline.json'));p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
p=R/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'))
for rel in rs.FILES[4:]:
    t=str(Path('D:/X3Worktrees/cardbook-handbook-prefab-master-20261120')/rel);m['targets'][t]=hashlib.sha256(Path(t).read_bytes()).hexdigest()
if '独立节日入口与手册首卡' not in m['views']:m['views'].append('独立节日入口与手册首卡')
m['runtime_status']='第三轮按leader15:03预授权重录入口+手册最终组合，全链录像进行中';m['runtime']=[];m['recording_required']=True
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print('inspection and candidate source ledger extended for combined final state')
