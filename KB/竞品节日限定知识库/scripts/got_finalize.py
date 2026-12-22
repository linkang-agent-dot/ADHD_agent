"""Save the bounded GoT static task example, source index and fresh checks."""
import json
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path
import got_decode as decoder

ROOT = Path(__file__).resolve().parent.parent
BASE = decoder.BASE
OUT = ROOT/'GameOfThrones'
OUT.mkdir(exist_ok=True)

def load(name):
    return json.loads((BASE/'decoded'/name).read_text(encoding='utf-8'))['rows']

tasks = load('taskTable_merged.json')
progs = load('taskProgressionTable_merged.json')
items = load('itemTable_merged.json')
cogs = load('COGDataTable.1790279739.json')
by_task = {r['DID']['Name']:r for r in tasks}
by_prog = {r['DID']['ID']:r for r in progs}
names = ['task_Witchs_Curse_login_event_holiday',
    'task_winterFestival_event_2025_holiday',
    'task_halloweenSpendGold_event_2025_holiday']
selected = [by_task[n] for n in names]
chains = []
for row in selected:
    obj = row['Object']
    chains.append({'task':row, 'goal':by_prog[obj['GoalProg']['ID']],
        'reward_reference':by_prog[obj['RewardProg']['ID']]})
gold = next(r for r in items if r['DID']['ID'] == -1179591209887277273)
blackfriday = [r for r in cogs if r['Object'].get('Category',{}).get('Name') == 'category_blackfriday']

# Fresh checks against this APK's raw protobuf wire fields, not just prose.
checks = []
with zipfile.ZipFile(BASE/'Resources.zip') as archive:
    raw_tasks = {}
    for f,k,v in decoder.wire(archive.read('Resources/taskTable_merged.pb')):
        env = {ef:(ek,ev) for ef,ek,ev in decoder.wire(v)}
        did = decoder.decode(env[1][1],'DataID')
        raw_tasks[did['Name']] = decoder.wire(env[2][1])
    for row in selected:
        raw_fields = {f:(k,v) for f,k,v in raw_tasks[row['DID']['Name']]}
        assert raw_fields[4] == (0,row['Object']['NumGoals'])
        assert raw_fields[1][1].decode('utf-8') == row['Object']['TargetStatList'][0]
        assert decoder.decode(raw_fields[30][1],'DataID') == row['Object']['GoalProg']
        assert decoder.decode(raw_fields[31][1],'DataID') == row['Object']['RewardProg']
    files = archive.namelist()
    assert not any(re.search(r'/(RewardTable|TreasureTableTable)[._]',n,re.I) for n in files)
checks.append('Three selected task NumGoals/stat/goal/reward references match raw wire tags4/1/30/31')
assert chains[0]['task']['Object']['NumGoals'] == 7
assert chains[0]['goal']['Object']['Entries'] == list(range(1,8))
assert len(chains[0]['reward_reference']['Object']['Entries']) == 7
assert chains[1]['task']['Object']['NumGoals'] == 12
assert chains[1]['goal']['Object']['Entries'] == list(range(1,13))+[153100]
assert len(chains[1]['reward_reference']['Object']['Entries']) == 12
assert chains[2]['task']['Object']['NumGoals'] == 13
assert chains[2]['goal']['Object']['Entries'] == [100,350,850,1850,3600,6600,11100,18100,29100,45100,68600,103100,153100]
assert len(chains[2]['reward_reference']['Object']['Entries']) == 13
assert gold['DID']['Name'] == 'curr_Gold' and gold['Object']['ItemType'] == 'Currency'
assert len(blackfriday) == 2
checks.extend(['Goal/reward reference arrays checked in full; winter13-goal-values vs12 NumGoals discrepancy retained',
    'Halloween stat currency resolves to item curr_Gold, not cash',
    'QA_Test task is separate and excluded from selected case',
    'Reward/Treasure payload table absent from nested resources; identities, odds and exclusivity not asserted'])

proof = {'version':'26.10.58019 / 345','source':'base.apk!assets/Generated/Resources.zip',
    'tasks':chains,'gold_currency':gold,'blackfriday_display':blackfriday,
    'excluded_qa_task':by_task['task_Witchs_Curse_login_QA_Test'],
    'limitations':['client static definitions only; task names containing2025 do not establish2026 server schedule',
        'reward references are IDs, not resolved rewards; no permanent/exclusive item claim',
        'winter goal array has13 values but NumGoals and rewards have12; runtime index behavior not recovered']}
(OUT/'probe_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')

sources = []
for name in ['info.json','base.apk','split_config.arm64_v8a.apk']:
    path = BASE/name
    receipt = json.loads(path.with_name(path.name+'.receipt.json').read_text(encoding='utf-8'))
    assert receipt['http'] == 200 and receipt['exit'] == 0
    sources.append({'file':str(path),'bytes':path.stat().st_size,
        'gamelab_url':'https://gamelab.tap4fun.com'+receipt['project_or_file'],
        'downloaded_at':receipt['at_end'],'role':'original'})
for name in ['Resources.zip','global-metadata.dat','libil2cpp.so','apk_inspection.json','resource_inventory.json','cpp2il.log']:
    path = BASE/name
    assert path.is_file()
    sources.append({'file':str(path),'bytes':path.stat().st_size,'role':'extracted_or_derived',
        'parent':'base.apk + split_config.arm64_v8a.apk'})
for name in ['taskTable_merged.json','taskProgressionTable_merged.json','itemTable_merged.json','COGDataTable.1790279739.json']:
    path = BASE/'decoded'/name
    sources.append({'file':str(path),'bytes':path.stat().st_size,'role':'derived_from_annotated_schema'})
schema_names = ['RepeatableTask','Progression','TableProgression`1','StaticDataObject','StaticDataObjectTable`1','DataID','Stat','Item','COGData']
for name in schema_names:
    path = Path(decoder.SCHEMAS[name]['path'])
    sources.append({'file':str(path),'bytes':path.stat().st_size,'role':'schema_from_same_APK_metadata'})
(OUT/'source_manifest.json').write_text(json.dumps({'version':'26.10.58019 / 345',
    'tool':'Cpp2IL2022.1.0-pre-release.21+58fc404; metadata39; Unity6000.3.21f1',
    'sources':sources,'network_APK_bytes':161212670,
    'note':'extracted files are not additional network downloads; do not sum all source bytes as package size'},ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'validation.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(timespec='seconds'),
    'result':'PASS_WITH_GAPS','checks':checks,'gaps':proof['limitations'],
    'counts':{'decoded_tasks':len(tasks),'decoded_progressions':len(progs),'decoded_items':len(items),'decoded_COG_rows':len(cogs)}},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS_WITH_GAPS','output':str(OUT),'sources':len(sources)},ensure_ascii=False))
