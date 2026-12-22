import csv,io,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'evidence'
def git(*args):return subprocess.check_output(['git','-C',r'C:\x3-project',*args]).decode('utf-8-sig')
sha=git('rev-parse','origin/master').strip()
names=['Hero__HeroSkin','Hero__Hero','ActvOnline__ActvOnline','Pack__ChainPack','Pack__Pack','Reward__Reward','MemorialCard__MemorialCard','Item__Item','ActvVoyage__ActvVoyage','ActvVoyage__ActvVoyageProgressReward','ActvBattlePass__BattlePassReward']
t={}
for name in names:
    raw=git('show',sha+':gdconfig/tsv/'+name+'.tsv')
    rows=list(csv.reader(io.StringIO(raw),delimiter='\t'))
    t[name]=[dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()]
(ROOT/'configs.json').write_text(json.dumps({'sha':sha,'tables':t},ensure_ascii=False),encoding='utf-8')
skins=[{k:v for k,v in r.items() if v} for r in t['Hero__HeroSkin'] if any(s in str(r) for s in ['圣诞','雪','冬','糖杖','冰雪'])]
cards=[{k:v for k,v in r.items() if v} for r in t['MemorialCard__MemorialCard'] if any(s in str(r) for s in ['黑五','艾琳娜','克里斯塔尔','爱莉希雅','星璃'])]
print(json.dumps({'sha':sha,'skins':skins,'cards':cards,'headers':{n:list(t[n][0]) for n in ['Hero__HeroSkin','MemorialCard__MemorialCard','ActvVoyage__ActvVoyage','ActvVoyage__ActvVoyageProgressReward']}},ensure_ascii=False,indent=2))
