"""Guarded 15:19 cleanup using official byte-preserving TSV tools; dry run by default."""
import argparse, csv, io, json, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent.parent
O = P / 'currency_1519'
WT = Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
BASE = '1b3415b1552b8997d2ad58041912392db674f3f4'
SKILL = Path('C:/Users/linkang/.agents/skills/x3-config-export/scripts')
REMOVED = {'ActvExchange':['9812654','9812655','9812668','9812669'],
           'Reward':['98600526','98600527']}
ap = argparse.ArgumentParser()
ap.add_argument('--apply',action='store_true')
args = ap.parse_args()
def git(*a):return subprocess.check_output(['git','-C',str(WT),*a])
assert git('rev-parse','HEAD').decode().strip() == BASE
assert git('branch','--show-current').decode().strip() == 'feature/xmas-pkg1-reuse-df-20261124-b'
assert not git('status','--porcelain').strip(), 'Do not overwrite pending work'
paths = git('ls-files','gdconfig/tsv').decode().splitlines()
files = {Path(p).stem.split('__')[-1]:p for p in paths if p.endswith('.tsv') and '/i18n/'not in p}
m = json.loads((P/'clone_manifest.json').read_text(encoding='utf-8'))
commands = []
removed_provenance = []
for name,ids in REMOVED.items():
    commands.append([sys.executable,'-X','utf8',str(SKILL/'tsv_delrows.py'),
                     '--repo',str(WT),'--file',files[name],'--ids',','.join(ids),'--expect',str(len(ids))])
    removed_provenance.extend(r for r in m['provenance'] if r['table']==name and r['new']in ids)

raw = (WT/files['ActvFlashSale']).read_bytes()
reader = csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t')
heads = [next(reader) for _ in range(6)]
row = next(r for r in reader if r and r[0]=='8233')
fields = {
 'StageThresholds':('2|5|10','10'),
 'StageRewardIds':('98222310|98222311|98222312','98222312'),
 '备注':(row[heads[5].index('备注')],'26圣诞限时抢购；UTC2/10/18各2小时，每场每档限1；仅保留10份阶段奖；2/5份旧收藏箱移除，替代待定；总窗运营控制')
}
for field,(old,new) in fields.items():
    col = heads[5].index(field)
    assert row[col] == old
    commands.append([sys.executable,'-X','utf8',str(SKILL/'tsv_edit.py'),'--repo',str(WT),
                     'set','--file',files['ActvFlashSale'],'--id','8233','--col',str(col),'--old',old,'--new',new])

for command in commands:
    subprocess.run(command+['--dry-run'],check=True)
plan = {'before':BASE,'removed':REMOVED,'removed_provenance':removed_provenance,
        'flash_sale_fields':fields,'applied':False,'consumer':'阶段3打飞艇；第3包随AO补消费/回收；owner linkang',
        'grant_count_unchanged':194,'replacement':'no Christmas counterpart in black same slots; pending'}
O.mkdir(exist_ok=True)
(O/'patch_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
if args.apply:
    (O/'clone_manifest_before_1519.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    for command in commands:subprocess.run(command,check=True)
    for name,ids in REMOVED.items():
        m['tables'][name]-=len(ids)
        m['provenance']=[r for r in m['provenance'] if not(r['table']==name and r['new']in ids)]
        m['nodes']=[r for r in m['nodes'] if not(r[0]==name and str(r[3])in ids)]
    m['currency_1519']={'removed_outputs':REMOVED,'consumer':'阶段3打飞艇','owner':'linkang',
                        'package':3,'consumer_ao_pending':True,'end_recycle_in_package':3,
                        'replacement_pending':True}
    m['currency_1458']['final_consumer_pending']=False
    m['currency_1458']['consumer_ao_pending']=True
    (P/'clone_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    plan['applied']=True
    (O/'patch_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
print('APPLIED' if args.apply else 'DRY RUN ONLY')
