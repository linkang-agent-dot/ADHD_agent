"""Xmas package 1: append-only, schema-driven clone of the frozen BF source.
Dry-run writes the dependency manifest; --apply writes only own worktree TSVs.
No implicit source updates, git mutation, deployment, or schema changes.
"""
import csv, io, json, re, sys, subprocess
from pathlib import Path
from collections import defaultdict
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
csv.field_size_limit(10**9)
ROOT = Path(r'D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
OUT = Path(__file__).resolve().parent.parent
BASE = '5f4eef993dfd765b7b783d717d6e4fec2622b26a'
BRANCH = 'feature/xmas-pkg1-reuse-df-20261124-b'
assert subprocess.check_output(['git','-C',str(ROOT),'branch','--show-current'],text=True).strip()==BRANCH
assert subprocess.run(['git','-C',str(ROOT),'merge-base','--is-ancestor',BASE,'HEAD']).returncode==0
FILES = {p.stem.split('__')[-1]:p for p in (ROOT/'gdconfig/tsv').glob('*.tsv')}
tabs = {}
class Table:
    def __init__(self, name):
        self.name=name;self.path=FILES[name]
        self.raw=subprocess.check_output(['git','-C',str(ROOT),'show',BASE+':'+self.path.relative_to(ROOT).as_posix()])
        text=self.raw.decode('utf-8-sig'); it=csv.reader(io.StringIO(text),delimiter='\t')
        self.h=[next(it) for _ in range(6)];self.cols=self.h[5]
        self.rows=[l.rstrip('\r').split('\t') for l in text.split('\n') if l.split('\t',1)[0].isdigit()]
        self.pk=self.cols[0];self.byid={r[0]:r for r in self.rows};self.added=[];self.alloc={}
    def ci(self,col): return self.cols.index(col)
    def allocval(self,col):
        if col not in self.alloc:
            self.alloc[col]=max([int(r[self.ci(col)]) for r in self.rows if len(r)>self.ci(col) and r[self.ci(col)].isdigit()]+[0])+20
        self.alloc[col]+=1
        assert self.alloc[col]<2147483647
        return str(self.alloc[col])
def t(name):
    if name not in tabs:tabs[name]=Table(name)
    return tabs[name]
def textskin(v):
    return v.replace('26黑五节','26圣诞节').replace('26黑五','26圣诞').replace('黑五','圣诞').replace('马戏','圣诞').replace('金秋丰收·黑金预购','圣诞预购')
allowed={'Reward','Pack','ChainPack','ActvCrafting','ActvCraftingReward','ActvCraftingOtherReward',
 'BattlePassScore','BattlePassScoreReward','ActvExchange','ActvScoreMulti','ActvScoreGroup','ActvScoreTask',
 'ActvWishingPool','ActvWishingPoolReward','ActvWishingPoolStageReward','ActvTask','ActvPack',
 'ActvFlashSale','ActvFlashSalePack','ActvLogin','ActvVoyage','ActvVoyageOtherReward','RankCfg','RankRewardSlotCfg',
 'AchievePack','RuleTips','ActvPuzzle','ActvPuzzleReward','ActvKvkTask','MemorialCard','MemorialCardLevel','ItemObtain'}
# Group columns are semantic identities; an unqualified Reward ref always means RewardID.
defaultkey={'Reward':'RewardID'}
nodes={};rowmap={}; provenance=[]
def resolve(ref):
    ss=ref.split('.');name=ss[0]
    return name,(ss[1] if len(ss)>1 else defaultkey.get(name,t(name).pk))
def select(name,col,val):
    val=str(val);key=(name,col,val)
    if key in nodes:return nodes[key]
    tab=t(name);j=tab.ci(col);src=[r for r in tab.rows if len(r)>j and r[j]==val]
    assert src,(name,col,val)
    nv=tab.allocval(col);nodes[key]=nv
    for r in src:
        rk=(name,r[0])
        if rk not in rowmap:
            c=r.copy();c[0]=nv if col==tab.pk else tab.allocval(tab.pk)
            rowmap[rk]=c;tab.added.append(c);provenance.append({'table':name,'source':r[0],'new':c[0]})
        rowmap[rk][j]=nv
    # Allocate all identities before following references, so cycles terminate.
    for r in src:
        for k,(ref,v) in enumerate(zip(tab.h[2],r)):
            if not ref or not v:continue
            rn=ref.split('.')[0]
            if rn not in allowed:continue
            rn,rc=resolve(ref)
            for token in re.findall(r'\d+',v):
                if token!='0':select(rn,rc,token)
    if name=='RankCfg':select('RankRewardSlotCfg','RankType',val)
    return nv

# Dedicated event currency: no sharing of BF remaining balances.
itemmap={}
for old in ['1242','1243']:
    tab=t('Item');c=tab.byid[old].copy();new=tab.allocval(tab.pk);itemmap[old]=new;c[0]=new
    for j,v in enumerate(c):c[j]=textskin(v)
    tab.added.append(c);provenance.append({'table':'Item','source':old,'new':new})

# A new, independently replaceable card identity; art and numeric values borrow card 97.
card=select('MemorialCard','ID','97')
mc=t('MemorialCard');c=mc.added[0]
for field in ['PreviewFace2ResourcePath','PreviewDynamic2AssetPath','DK_ImageBig2','DK_Dynamic1','DK_Dynamic2','Memory1Dialogue','Memory2Dialogue','Memory1Title','Memory2Title']:
    c[mc.ci(field)]=''
c[mc.ci('Name')]='圣诞英雄A纪念卡'
c[mc.ci('Desc')]='圣诞英雄A新纪念卡，卡名与英雄待定。'
for c in t('MemorialCardLevel').added:c[t('MemorialCardLevel').ci('UnlockContents')]=''
it=t('Item');c=it.byid['180097'].copy();c[0]=it.allocval(it.pk);itemmap['180097']=c[0]
c[it.ci('UseParameter')]=card;c[it.ci('Name')]='圣诞英雄A纪念卡';c[it.ci('Desc')]='圣诞英雄A新纪念卡，卡名与英雄待定。'
it.added.append(c);provenance.append({'table':'Item','source':'180097','new':c[0]})

ao=t('ActvOnline'); gr=t('ActvGroup'); groupmap={}
for old in ['168','173']:
    c=gr.byid[old].copy();new=gr.allocval(gr.pk);c[0]=new;groupmap[old]=new
    c=[textskin(v) for v in c];gr.added.append(c)
    provenance.append({'table':'ActvGroup','source':old,'new':new})

spec=[('101047','ActvCrafting','ID'),('102267','BattlePassScore','ID'),('101357','ActvExchange','ContentID'),
 ('10071708','ActvScoreMulti','ContentID'),('105017','ActvWishingPool','ID'),('100657','ActvTask','ContentID'),
 ('106911','ChainPack','ID'),('103015','ActvPack','ID'),('101049','ActvFlashSale','Id'),
 ('101412','ActvLogin','ContentID'),('102815','ActvVoyage','ID'),('102268','BattlePassScore','ID'),('100652','ActvTask','ContentID')]
aomap={}
for old,name,col in spec:
    r=ao.byid[old];c=r.copy();new=ao.allocval(ao.pk);aomap[old]=new;c[0]=new
    c[ao.ci('ContentID')]=select(name,col,r[ao.ci('ContentID')]);c[ao.ci('GroupId')]=groupmap[r[ao.ci('GroupId')]]
    ao.added.append(c);provenance.append({'table':'ActvOnline','source':old,'new':new})
    for field,target in [('RankID','RankCfg'),('ChainPackID','ChainPack'),('ActvRule','RuleTips'),('DailyReward','Reward')]:
        for token in re.findall(r'\d+',r[ao.ci(field)]):
            if token!='0':select(target,defaultkey.get(target,t(target).pk),token)
select('AchievePack','ID','131')
for old in ['100594','100597']:
    select('ItemObtain','ID',old)
    src=t('ItemObtain').byid[old]
    if src[t('ItemObtain').ci('ObtainType')]=='10':
        for pack in src[t('ItemObtain').ci('Value')].split('|'):select('Pack','ID',pack)

# Source automatic subordinate AOs are included as an intact host graph.
schedule=t('ActvGroupSchedule')
for r in schedule.rows:
    if r[schedule.ci('MainActvID')] not in aomap:continue
    child=r[schedule.ci('ActvID')]
    if child not in aomap:
        src=ao.byid[child];typ=src[ao.ci('ActvType')]
        content_type={'13':('ActvExchange','ContentID'),'18':('ActvPuzzle','ID'),'5':('ActvTask','ContentID'),'39':('ActvKvkTask','Group')}
        if typ not in content_type:
            raise AssertionError(('unmapped auto child',child,typ))
        name,col=content_type[typ];c=src.copy();new=ao.allocval(ao.pk);aomap[child]=new;c[0]=new
        c[ao.ci('ContentID')]=select(name,col,src[ao.ci('ContentID')]);c[ao.ci('GroupId')]=groupmap.get(src[ao.ci('GroupId')],groupmap['173'])
        ao.added.append(c);provenance.append({'table':'ActvOnline','source':child,'new':new})
    c=r.copy();c[0]=schedule.allocval(schedule.pk);schedule.added.append(c)
    provenance.append({'table':'ActvGroupSchedule','source':r[0],'new':c[0]})

embedded=t('ActvEmbeddedTask')
for r in embedded.rows:
    if r[embedded.ci('HostActvID')] in aomap and r[embedded.ci('ChildActvID')] in aomap:
        c=r.copy();c[0]=embedded.allocval(embedded.pk);embedded.added.append(c)
        provenance.append({'table':'ActvEmbeddedTask','source':r[0],'new':c[0]})
for c in ao.added:
    for field,target in [('RankID','RankCfg'),('ChainPackID','ChainPack'),('ActvRule','RuleTips'),('DailyReward','Reward')]:
        for token in re.findall(r'\d+',c[ao.ci(field)]):
            if token!='0':select(target,defaultkey.get(target,t(target).pk),token)

# Remap declared references, then explicit undeclared/polymorphic edges.
def tokens(v, mapping):return re.sub(r'\d+',lambda m:mapping.get(m[0],m[0]),v)
for name,tab in list(tabs.items()):
    for c in tab.added:
        for j,v in enumerate(c):
            if j and v:
                ref=tab.h[2][j] if j<len(tab.h[2]) else ''
                if ref and ref.split('.')[0] in allowed:
                    rn,rc=resolve(ref);mp={old:new for (tn,cn,old),new in nodes.items() if tn==rn and cn==rc}
                    c[j]=tokens(v,mp)
                if ref.split('.')[0]=='Item' or tab.cols[j] in ['TopResource','ItemRecycle','ExpiredItemReplace','Parameter1','Parameter2']:
                    c[j]=tokens(c[j],itemmap)
                c[j]=textskin(c[j])
        if name=='Reward' and c[tab.ci('ItemType')]=='1':c[tab.ci('ItemID')]=itemmap.get(c[tab.ci('ItemID')],c[tab.ci('ItemID')])
        if name=='ActvGroupSchedule':
            for k in ['MainActvID','ActvID']:c[tab.ci(k)]=aomap[c[tab.ci(k)]]
        if name=='ActvEmbeddedTask':
            for k in ['HostActvID','ChildActvID']:c[tab.ci(k)]=aomap[c[tab.ci(k)]]
        if name=='ActvTask' and c[tab.ci('TaskType')]=='902':c[tab.ci('Parameter1')]=c[tab.ci('ContentID')]
        if name=='ActvKvkTask' and c[tab.ci('TaskType')]=='902':c[tab.ci('Parameter1')]=c[tab.ci('Group')]
        if name=='Pack' and c[tab.ci('PackType')]=='30':c[tab.ci('ContentID')]=aomap[c[tab.ci('ContentID')]]
        if name=='Item' and c[tab.ci('ObtainID')]:
            c[tab.ci('ObtainID')]=tokens(c[tab.ci('ObtainID')],{old:new for (tn,cn,old),new in nodes.items() if tn=='ItemObtain'})
        if name=='ItemObtain':
            if c[tab.ci('ObtainType')]=='10':
                c[tab.ci('Value')]=tokens(c[tab.ci('Value')],{old:new for (tn,cn,old),new in nodes.items() if tn=='Pack' and cn=='ID'})
            if c[tab.ci('ObtainType')]=='5':c[tab.ci('Value')]=aomap[c[tab.ci('Value')]]
        if name=='AchievePack':
            c[tab.ci('Target')]=nodes['ActvVoyage','ID','2815'];c[tab.ci('TriggerParameter')]=aomap['102815']
        if name=='ActvOnline':
            if c[0]==aomap['101047']:
                c[tab.ci('ActivityBoundPacks')]='|'.join(r[0] for r in t('Pack').added if r[t('Pack').ci('PackType')]=='30')
            # Source whitelist crosses the entire BF festival; rebuild using cloned paid packs only.
            if c[tab.ci('RechargePointPackWhitelist')]:
                paid=[r[0] for r in t('Pack').added if r[t('Pack').ci('Price')] not in ('','0')]
                c[tab.ci('RechargePointPackWhitelist')]='|'.join(paid)

obtain=t('ItemObtain');c=obtain.byid['100597'].copy();c[0]=obtain.allocval(obtain.pk)
c[obtain.ci('Value')]=aomap['102815'];c[obtain.ci('ObtainName')]='航海之路'
c[obtain.ci('ObtainIcon')]=ao.byid['102815'][ao.ci('ActvIcon')]
c[obtain.ci('备注')]='26圣诞-英雄A新纪念卡前往航海之路'
obtain.added.append(c);provenance.append({'table':'ItemObtain','source':'100597','new':c[0]})
next(r for r in t('Item').added if r[0]==itemmap['180097'])[t('Item').ci('ObtainID')]=c[0]

# OAP uses new reward_code keys, 12 tiers, exact BF quantity/threshold, guard 2.
oap=t('OapTopUp');oapnew=[]
existing={r[oap.ci('Key')] for r in oap.rows}
start=max(int(k.rsplit('_',1)[1]) for k in existing if re.fullmatch(r'oap_topup_\d+',k))+1
for i in range(12):
    src=next(r for r in oap.rows if r[oap.ci('Key')]==f'oap_topup_{31+i}')
    c=src.copy();c[0]=oap.allocval(oap.pk);c[oap.ci('Key')]=f'oap_topup_{start+i}'
    c[oap.ci('Content')]=select('Reward','RewardID',src[oap.ci('Content')])
    c[oap.ci('StartTime')]='2026-12-08 00:00:00';c[oap.ci('EndTime')]='2027-01-08 00:00:00';c[oap.ci('Guard')]='2'
    oapnew.append(c);provenance.append({'table':'OapTopUp','source':src[0],'new':c[0]})
oap.added.extend(oapnew)
for c in t('Reward').added:
    if c[t('Reward').ci('ItemType')]=='1':
        j=t('Reward').ci('ItemID');c[j]=itemmap.get(c[j],c[j])

# Three independent AO instances can use one immutable sale price/reward template.
for phase in [2,3]:
    c=next(r for r in ao.added if r[0]==aomap['101049']).copy()
    c[0]=ao.allocval(ao.pk);c[ao.ci('列1')]=f'26圣诞节-限时抢购P{phase}（同P1数值，iGame控时）'
    aomap[f'101049_P{phase}']=c[0];ao.added.append(c)
    provenance.append({'table':'ActvOnline','source':'101049','new':c[0]})

# ActivitySignCondition advances by UTC date since the activity opened.
# With iGame start 12-08 UTC, stage 18 unlocks on 12-25 UTC.
login=t('ActvLogin');days=sorted(login.added,key=lambda r:int(r[login.ci('StageID')]))
assert len(days)==7
regular=days[-2].copy();grand=days[-1].copy()
days[-1][login.ci('Reward')]=regular[login.ci('Reward')]
for day in range(8,19):
    c=(grand if day==18 else regular).copy();c[0]=login.allocval(login.pk);c[login.ci('StageID')]=str(day)
    login.added.append(c)
sign=next(r for r in ao.added if r[0]==aomap['101412'])
sign[ao.ci('ActvName')]='圣诞倒数日历'
sign[ao.ci('ActvDesc')]='活动期间每日解锁奖励，12月25日解锁圣诞大奖！'
sign[ao.ci('列1')]='26圣诞-18格签到；12-08至12-25；第18格12-25解锁；奖励占位待确认'

# This converter requires a derived primary key, unlike ordinary append-only tables.
lev=t('MemorialCardLevel')
for c in lev.added:
    old=c[0];c[0]=str(int(c[lev.ci('Group')])*1000+int(c[lev.ci('Level')]))
    for p in provenance:
        if p['table']=='MemorialCardLevel' and p['new']==old:p['new']=c[0]
bp=t('BattlePassScoreReward')
for c in bp.added:
    old=c[0];c[0]=str(int(c[bp.ci('Group')])*100+int(c[bp.ci('Level')]))
    for p in provenance:
        if p['table']=='BattlePassScoreReward' and p['new']==old:p['new']=c[0]

# User 2026-11-24 approved the feasibility report: seven stages, one day each.
multi=t('ActvScoreMulti')
for c in multi.added:
    if c[multi.ci('ContentID')]==nodes['ActvScoreMulti','ContentID','727']:
        c[multi.ci('StageDuration')]='1'

textrows=csv.reader(io.StringIO((ROOT/'gdconfig/tsv/i18n/Text__Text.tsv').read_text(encoding='utf-8-sig')),delimiter='\t')
oldtext={key:row[3] for row in textrows if len(row)>3 for key in row[0].split('|')}
for tab in tabs.values():
    for c in tab.added:
        for j,v in enumerate(c):
            if v.startswith('TXT_') and tab.h[0][j] and 'TXT_' in tab.h[4][j]:
                assert v in oldtext,('missing legacy text',v)
                c[j]=textskin(oldtext[v])

def ao_note(old,c):
    special={'10071708':'已定7天；7阶段各1天','101412':'18格；12-08至12-25；末格12-25解锁；奖励币种待定',
      '100657':'全程12-08至01-07；独立$800私密累充','102815':'P1 12-10至12-16；英雄A新卡占位',
      '106911':'普通主城皮占位；源Chain876','103015':'P1每日礼包；TC0导表豁免待解'}
    return f'26圣诞第1包-{c[ao.ci("ActvName")]}（克隆{old}；'+special.get(old,'iGame控时')+'）'
for c in ao.added:c[ao.ci('列1')]=ao_note(next(old for old,new in aomap.items() if new==c[0]),c)

manifest={'base':BASE,'branch':BRANCH,'groups':groupmap,'ao':aomap,'currency':itemmap,'nodes':[list(k)+[v] for k,v in nodes.items()],
 'provenance':provenance,'tables':{k:len(v.added) for k,v in tabs.items() if v.added}}
(OUT/'clone_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'groups':groupmap,'ao':aomap,'currency':itemmap,'tables':manifest['tables']},ensure_ascii=False,indent=2))
if '--apply' in sys.argv:
    expected={}
    for name,tab in tabs.items():
        if not tab.added:continue
        ids=[r[0] for r in tab.added];assert len(ids)==len(set(ids)) and not set(ids)&tab.byid.keys(),name
        suffix=('' if tab.raw.endswith(b'\n') else '\n')+'\n'.join('\t'.join(r) for r in tab.added)+'\n'
        expected[name]=tab.raw+suffix.encode('utf-8')
        assert tab.path.read_bytes() in (tab.raw,expected[name]),('concurrent or unrecognized edit',name)
    for name,tab in tabs.items():
        if tab.added:
            if tab.path.read_bytes()!=expected[name]:tab.path.write_bytes(expected[name])
    print('APPLIED append-only')
