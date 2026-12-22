"""Read-only focused schema and current wiring probe."""
import json,re
from snapshot import ROOT,Snapshot

s=Snapshot('df')
names=['Hero__HeroSkin','HeroClubInteract__HeroClubInteract','Item__Item','MemorialCard__MemorialCard','MemorialCard__MemorialCardLevel','ActvPuzzle__ActvPuzzle','ActvBattlePass__BattlePass','ActvBattlePass__BattlePassReward','ActvExchange__ActvExchange','ActvPack__ActvPack','Pack__ChainPack','Pack__Pack','Pack__AchievePack','Rank__RankCfg','Rank__RankRewardSlotCfg','Reward__Reward','PlayerTitle__PlayerTitle','Personalize__PersonalizeAvatarFrameCfg']
seeds={'102004','66','20','5302004','1249','180112','101','1846','9203','8502','34304','960','2086','4903088','82054','82055','82056'}
out={}
for n in names:
    rows=s.table(n);out[n]=rows
    chosen=[r for r in rows if r['_id'] in seeds or r.get('Group') in seeds or r.get('GroupID') in seeds or any(r.get(k)=='10072106' for k in ['ActivityID','ActvID','ActvCfgID','ActivityCfgID'])]
    print(n,'rows',len(rows),'columns',list(rows[0]) if rows else [])
    print(json.dumps(chosen[:5],ensure_ascii=False))
codes={}
for p in s.tree:
    if p.endswith('.cs') and ('/UIActivityFishGame' in p or p.endswith('HeroClubQteLoader.cs')):
        text=s.text(p);codes[p]=text
        outp=ROOT/'source'/p;outp.parent.mkdir(parents=True,exist_ok=True);outp.write_text(text,encoding='utf-8')
        for i,l in enumerate(text.splitlines(),1):
            if any(k in l for k in ['ResolveFishingLook','StaticSceneUntil','SkinIdle','SkinPoster','DK_Fishing','DK_img_','49030','Achievement','const string']):
                print(p.split('/')[-1]+':'+str(i),l.strip()[:230])
(ROOT/'probe_tables.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('code files',len(codes))
s.close()
