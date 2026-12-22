"""钓鱼数值摸底：只读远端提交 / P2 历史快照 / Datain 聚合，所有证据落本案。
python -X utf8 tools/research.py snapshot | query NAME | inspect
"""
import csv, io, json, os, sys, hashlib, subprocess, datetime
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT.parent
OLD = CASE / '钓鱼鱼竿权益_P2调研_20261105'
SRC = CASE / '第3包_20261030' / '_sources'
REPO = Path('C:/x3-project')
for folder in ['evidence', 'sql', 'sources/x3', 'sources/p2']:
    (ROOT / folder).mkdir(parents=True, exist_ok=True)

def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding='utf-8')

def git(*args):
    r = subprocess.run(['git', '-C', str(REPO), *args], capture_output=True, check=True)
    return r.stdout

def snapshot():
    ref = git('rev-parse', 'origin/dev_festival').decode().strip()
    paths = git('ls-tree', '-r', '--name-only', ref, '--', 'gdconfig/tsv',
                'server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame').decode().splitlines()
    tables = ['ActvOnline__ActvOnline','ActvExchange__ActvExchange','ActvTask__ActvTask',
              'ActvBattlePass__BattlePass','ActvBattlePass__BattlePassReward',
              'ActvBattlePassScore__BattlePassScore','ActvBattlePassScore__BattlePassScoreReward',
              'Pack__Pack','Pack__PackPrice','Pack__ChainPack','Pack__AchievePack',
              'Reward__Reward','Item__Item','Task__Task','Rank__RankCfg']
    keep = [p for p in paths if '/FishingGame/' in p or 'ActvFishingGame' in p
            or Path(p).stem in tables]
    manifest = {'ref':ref, 'branch':'origin/dev_festival', 'at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'files':[]}
    for path in keep:
        raw = git('show', ref + ':' + path)
        dst = ROOT / 'sources/x3' / Path(path).name
        dst.write_bytes(raw)
        manifest['files'].append({'source':path,'local':str(dst.relative_to(ROOT)), 'sha256':hashlib.sha256(raw).hexdigest()})
    for old in ['sku','rod','daily','iap_fish','iap_items','p2_trade','reasons','x3_packs']:
        p = OLD / (old+'.json')
        if p.exists():
            save(ROOT / 'evidence' / ('reused_'+old+'.json'),json.loads(p.read_text(encoding='utf-8')))
    for no in ['1111','2115','2118','2121','2122','2188']:
        matches = sorted(SRC.glob('p2_slot_config_'+no+'_*.csv'))
        if not matches: continue
        src = matches[-1]
        with src.open(encoding='utf-8-sig',newline='') as f:
            rows = list(csv.DictReader(f))
        # Retain original file provenance; full local snapshots already exist, no duplicate mega CSV.
        manifest.setdefault('p2_snapshots',[]).append({'source':str(src),'rows':len(rows), 'sha256':hashlib.sha256(src.read_bytes()).hexdigest()})
        picked = [r for r in rows if any('fish' in str(v).lower() or '钓鱼' in str(v) or '鱼饵' in str(v) or '鱼币' in str(v) for v in r.values())]
        save(ROOT / 'sources/p2' / (no+'_fishing_rows.json'), picked)
    save(ROOT/'evidence/source_manifest.json',manifest)
    print(ref, len(keep),'X3 files snapshotted')

def query(name):
    sqlpath = ROOT/'sql'/(name+'.sql')
    sql = sqlpath.read_text(encoding='utf-8')
    sys.path.insert(0, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
    from query_trino import execute_sql
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        result = execute_sql(sql, limit=20000, datasource='TRINO_AWS')
        assert result['row_count'] < 20000, 'possible truncation'
        result['audit'] = {'started_utc':started, 'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'datasource':'TRINO_AWS', 'sql_sha256':hashlib.sha256(sql.encode()).hexdigest()}
        save(ROOT/'evidence'/(name+'.json'), result)
        print(name,'rows=',result['row_count'])
        for row in result['data'][:12]: print(json.dumps(row, ensure_ascii=False))
    except Exception as e:
        save(ROOT/'evidence'/(name+'_error.json'),{'at':started,'error':str(e)})
        raise

def table(name):
    with (ROOT/'sources/x3'/(name+'.tsv')).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.reader(f,delimiter='\t'))
    return rows

def inspect():
    for p in sorted((ROOT/'sources/x3').glob('*.tsv')):
        rows=table(p.stem)
        print('\nTABLE',p.stem, 'rows',len(rows))
        for i,r in enumerate(rows[:7]): print(i, json.dumps(r,ensure_ascii=False)[:1800])
    for p in sorted((ROOT/'sources/p2').glob('*.json')):
        rows=json.loads(p.read_text(encoding='utf-8'))
        print('\nP2',p.name,len(rows))
        for r in rows[:3]: print(json.dumps(r,ensure_ascii=False)[:1800])

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='snapshot': snapshot()
    elif cmd=='query': query(sys.argv[2])
    elif cmd=='inspect': inspect()
