"""Additional activity reference closure: puzzle reward/task groups -> Reward -> Item -> DK."""
import json,re
from snapshot import ROOT,Snapshot
from audit_resources import tidy
out={}
for b in ['df','audit']:
 s=Snapshot(b);j=json.loads((ROOT/('scan_'+b+'.json')).read_text(encoding='utf-8'));pr=[tidy(r) for r in s.table('ActvPuzzle__ActvPuzzleReward') if r.get('Group')=='1117'];pt=[tidy(r) for r in s.table('ActvPuzzle__ActvPuzzleTask') if r.get('Group')=='117'];groups={r['RewardID'] for r in pr}|{r['Reward'] for r in pt};rewards=[tidy(r) for r in s.table('Reward__Reward') if r.get('RewardID') in groups];items={r['ItemID'] for r in rewards if r.get('ItemType')=='1'};irs=[tidy(r) for r in s.table('Item__Item') if r['_id'] in items];dks={v for r in irs for v in r.values() if isinstance(v,str) and v.startswith('DK_')};new=dks-set(j['dks']);out[b]={'sha':s.sha,'puzzle_rewards':pr,'puzzle_tasks':pt,'rewards':rewards,'items':irs,'dks':sorted(dks),'already_in_primary_scan':not new,'extra_unchecked_dks':sorted(new)};print(b,'puzzleRows',len(pr),len(pt),'rewardgroups',groups,'items',items,'extra DK',sorted(new));s.close()
(ROOT/'puzzle_reference_closure.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
