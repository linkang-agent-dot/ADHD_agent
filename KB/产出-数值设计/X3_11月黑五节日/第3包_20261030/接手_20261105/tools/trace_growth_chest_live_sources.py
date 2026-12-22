"""Freeze read-only config/code evidence behind historical candidate qualification."""
from pathlib import Path
import csv,io,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];O=R/'养成宝箱投放实证_2131';W='D:/X3Worktrees/bf-slot-df-b776-20261105'
def git(*a):return subprocess.check_output(['git','-C',W,*a])
REF=git('rev-parse','origin/dev_festival').decode().strip();paths=git('ls-tree','-r','--name-only',REF,'--','gdconfig/tsv').decode().splitlines();sources={}
def table(name):
 p=next(x for x in paths if x.endswith('__'+name+'.tsv'));b=git('show',REF+':'+p);r=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));sources[p]=hashlib.sha256(b).hexdigest();return [dict(zip(r[5],x)) for x in r[6:] if x and x[0]]
rr=table('Reward');items={r['ID']:r for r in table('Item')};booty=[r for r in table('WonderTitleBooty') if r['ID'] in ['17555001','17555002','17555003','17555004']]
all_wine_rewards=[r for r in rr if r['ItemID']=='9201004' and r['ItemType']=='1'];g={r['RewardID'] for r in all_wine_rewards}
wine_levels=[r for r in table('ActvWineCupLevel') if r['RewardID'] in g];used_groups={r['RewardID'] for r in wine_levels}
wine_rewards=[r for r in all_wine_rewards if r['RewardID'] in used_groups];other_wine_rewards=[r for r in all_wine_rewards if r['RewardID'] not in used_groups]
assert len(wine_rewards)==len(wine_levels)==23 and len(other_wine_rewards)==3
code={}
for p,start,end in [('server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.WineCup.cs',365,390),('server/GameServer.Hotfix/UnionMeta/UnionWonderTitleMeta.cs',620,630),('server/GameServer.Hotfix/UnionMeta/UnionWonderTitleMeta.Msg.cs',572,578)]:
 b=git('show',REF+':'+p);sources[p]=hashlib.sha256(b).hexdigest();lines=b.decode('utf-8-sig').splitlines();code[p]={'lines':[[n,lines[n-1]] for n in range(start,min(end,len(lines))+1)]}
data={'ref':REF,'sources_sha256':sources,'items':[items[i] for i in ['4302','9201004','165905','166006','8501003']],'wonder_booty':booty,'wonder_rewards':[r for r in rr if r['RewardID'] in {x['RewardID'] for x in booty} and r['ItemID']=='4302'],'wine_levels':wine_levels,'wine_rewards':wine_rewards,'wine_main':[r for r in table('ActvWineCup') if r['ID']=='9201'],'wine_AO':[r for r in table('ActvOnline') if r['ID']=='109301'],'code':code,'note':'当前dev_festival固定ref解释链路；实际历史发放数量来自Datain，不声称已复原所有活动线上配置版本。'}
data['wine_box_non_level_rewards_not_counted_in_level_total']=other_wine_rewards
assert sorted(int(x['MinNum']) for x in data['wonder_rewards'])==[1,2,3,5]
(O/'来源链_配置与代码.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'ref':REF,'wonder_rows':len(booty),'wine_levels':len(wine_levels),'wine_box_total_all_100_levels':sum(int(x['MinNum']) for x in wine_rewards),'sources':len(sources)},ensure_ascii=False))
