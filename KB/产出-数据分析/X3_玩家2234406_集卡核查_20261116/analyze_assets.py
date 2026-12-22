import sys,json,subprocess,csv,io,collections
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent
def git(*args):
    return subprocess.check_output(['git','-C',r'C:\x3-project',*args],encoding='utf-8')
ref='origin/master'
cfg={}
for name in ['CardGallaryBook__CardGallaryBook','CardGallaryGroup__CardGallaryGroup','CardGallary__CardGallary','Item__Item','Reward__Reward','CustomCard__CustomCard']:
    text=git('show',ref+':gdconfig/tsv/'+name+'.tsv')
    (R/(name+'.tsv')).write_text(text,encoding='utf-8')
    rows=list(csv.reader(io.StringIO(text),delimiter='\t'))
    ix=next(i for i,r in enumerate(rows) if r and r[0].lower()=='id')
    cfg[name]=[dict(zip(rows[ix],r)) for r in rows[ix+1:] if r and r[0].isdigit()]
cards={r['Id']:r for r in cfg['CardGallary__CardGallary']}
print('card headers',list(next(iter(cards.values())).keys()))
print('reward headers',list(cfg['Reward__Reward'][0]))
for r in cfg['Reward__Reward']:
    if (r.get('Id') or r.get('ID')) in [str(i) for i in range(825247,825254)]: print('reward',r)
(R/'config.json').write_text(json.dumps({'commit':git('rev-parse',ref).strip(),'tables':cfg},ensure_ascii=False,indent=2),encoding='utf-8')
allrows=[]
for file in sorted(R.glob('assets_*.json')):
    rows=json.loads(file.read_text(encoding='utf-8'))
    allrows+=rows
    print(file.name,len(rows),collections.Counter(r['reason_id'] for r in rows))
own=set()
for r in sorted(allrows,key=lambda r:r['created_at']):
    if r['asset_id'].startswith('Card_') and r['change_type']=='1': own.add(r['asset_id'])
    if 'book_reward' in (r['reason_id'] or ''): print('BOOK_REWARD',r)
print('distinct cards',len(own),'first',min((r['created_at'] for r in allrows),default=''))
for key,n in collections.Counter((r['asset_id'],r['change_type'],r['reason_id']) for r in allrows if not r['asset_id'].startswith('Card_')).items():
    if key[1]=='2': print('use',key,n,sum(int(r['change_count']) for r in allrows if (r['asset_id'],r['change_type'],r['reason_id'])==key))
