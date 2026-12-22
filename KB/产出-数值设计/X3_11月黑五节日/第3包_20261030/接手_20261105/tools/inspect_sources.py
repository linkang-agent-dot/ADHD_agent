"""Read-only Git snapshots for the 3791 takeover; no working-tree config reads/writes."""
import csv, hashlib, io, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = 'C:/x3-project'
REFS = ['origin/dev_festival', 'origin/dev_festival_11', 'origin/backup/bf-slot-r6-20261104']
TABLES = ['Hero__HeroSkin', 'Item__Item', 'ActvOnline__ActvOnline',
          'ActvOnline__ActvGroupSchedule', 'ActvOnline__ActvEmbeddedTask',
          'ActvCrafting__ActvCrafting', 'ActvCrafting__ActvCraftingOtherReward',
          'ActvBuildup__ActvBuildup', 'ActvTask__ActvTask', 'Reward__Reward',
          'ActvSlotMachine__ActvSlotMachine', 'ActvExchange__ActvExchange']

def git(*args, check=True):
    p = subprocess.run(['git', '-C', REPO, *args], capture_output=True)
    if check and p.returncode:
        raise RuntimeError(p.stderr.decode('utf-8', 'replace'))
    return p

def table(ref, name):
    p = git('show', f'{ref}:gdconfig/tsv/{name}.tsv', check=False)
    if p.returncode:
        return [], None
    rows = list(csv.reader(io.StringIO(p.stdout.decode('utf-8-sig')), delimiter='\t'))
    hi = next(i for i,r in enumerate(rows) if r and r[0] == 'ID')
    header = rows[hi]
    return [dict(zip(header,r)) for r in rows[hi+1:] if r and r[0].isdigit()], hashlib.sha256(p.stdout).hexdigest()

result = {}
skins = {'104704','104405'}
for ref in REFS:
    tables, hashes = {}, {}
    for name in TABLES:
        tables[name], hashes[name] = table(ref, name)
    sr = [r for r in tables['Hero__HeroSkin'] if r['ID'] in skins]
    items = {r['ObtainItemID'] for r in sr}
    rw = [r for r in tables['Reward__Reward'] if r.get('ItemID') in items]
    rg = {r['RewardID'] for r in rw}
    task = [r for r in tables['ActvTask__ActvTask'] if any(v in rg for v in r.values())]
    taskgroups = {r.get('ContentID') for r in task}
    buildup = [r for r in tables['ActvBuildup__ActvBuildup'] if r.get('TaskGroup') in taskgroups or r.get('Reward') in rg]
    crafting_other = [r for r in tables['ActvCrafting__ActvCraftingOtherReward'] if any(v in rg for v in r.values())]
    cgroups = {r.get('Group') for r in crafting_other}
    crafting = [r for r in tables['ActvCrafting__ActvCrafting'] if r.get('OtherRewardGroup') in cgroups or '黑五' in r.get('列1','')]
    cids = {r.get('ContentID') for r in buildup} | {r['ID'] for r in crafting}
    ao = [r for r in tables['ActvOnline__ActvOnline'] if r.get('ContentID') in cids or r['ID'] in {'103791','103792','103793'}]
    result[ref] = {'sha':git('rev-parse',ref).stdout.decode().strip(),'table_sha256':hashes,
        'skins':sr,'items':[r for r in tables['Item__Item'] if r['ID'] in items],
        'direct_reward_references':rw,'task_references':task,'buildup_references':buildup,
        'crafting_stage_references':crafting_other,'crafting':crafting,'activity_references':ao,
        'slot':[r for r in tables['ActvSlotMachine__ActvSlotMachine']],
        'second_skin_all_field_matches':{n:[r for r in rs if any(v in items|skins for v in r.values())] for n,rs in tables.items() if n not in {'Item__Item','Hero__HeroSkin','Reward__Reward'}}}
out=ROOT/'source_evidence.json'
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for ref,d in result.items():
    print(json.dumps({'ref':ref,'sha':d['sha'],'skins':d['skins'],
        'reward':d['direct_reward_references'],'tasks':d['task_references'],
        'buildup':d['buildup_references'],'crafting_stages':d['crafting_stage_references'],
        'crafting':d['crafting'],'ao':d['activity_references'],'slot':d['slot']},ensure_ascii=False))
print(f'EVIDENCE {out}')
