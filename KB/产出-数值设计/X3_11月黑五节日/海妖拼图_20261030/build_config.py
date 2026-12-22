"""海妖拼图：原样克隆黑五大富翁P1拼图，罗盘等量替换打捞铲。

所有源行、ID冲突断言通过后才统一写盘；不改任何共享源组。
"""
from pathlib import Path
import argparse, csv, io, json, subprocess, hashlib

parser = argparse.ArgumentParser()
parser.add_argument('--repo', required=True)
parser.add_argument('--apply', action='store_true')
args = parser.parse_args()
repo = Path(args.repo)
assert subprocess.check_output(['git','-C',str(repo),'branch','--show-current']).decode().strip() == 'feature/siren-puzzle-df11-20261030'
prefix = 'gdconfig/tsv/'
tables = {}
pending = {}

def load(name):
    if name not in tables:
        path = repo/prefix/name
        raw = path.read_bytes()
        rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
        tables[name] = (raw, rows[5], rows[6:])
    return tables[name][1:]

def get(name, ident):
    h, rs = load(name)
    matches = [r for r in rs if r and r[0] == str(ident)]
    assert len(matches) == 1, (name,ident,len(matches))
    return dict(zip(h, matches[0]+['']*(len(h)-len(matches[0]))))

def add(name, row):
    h, rs = load(name)
    values = [str(row.get(k,'')) for k in h]
    assert values[0] not in {r[0] for r in rs if r}, (name,values[0])
    assert values[0] not in {r[0] for r in pending.get(name,[])}, (name,values[0])
    assert all('\t' not in x and '\n' not in x and '\r' not in x for x in values)
    pending.setdefault(name,[]).append(values)

ao='ActvOnline__ActvOnline.tsv'
puzzle='ActvPuzzle__ActvPuzzle.tsv'
task='ActvPuzzle__ActvPuzzleTask.tsv'
stage='ActvPuzzle__ActvPuzzleReward.tsv'
reward='Reward__Reward.tsv'
card='MemorialCard__MemorialCard.tsv'
levels='MemorialCard__MemorialCardLevel.tsv'
item='Item__Item.tsv'
dialogue='Dialogue__Dialogue.tsv'
schedule='ActvOnline__ActvGroupSchedule.tsv'

host=get(ao,108502)
assert host['ActvType']=='85' and host['GroupId']=='168'
r=get(ao,101841)
r.update(ID='101845',列1='26黑五-海妖挖孔配套拼图；照大富翁P1，罗盘等量换打捞铲；全亮奖新纪念卡111',ActvName='深渊拼图',ActvDesc='点亮深渊拼图，领取打捞铲，见证提亚马特的深渊加冕！',ContentID='1845',ActvImg=host['ActvImg'],TopResource='8501001|8501002',Priority='998',GroupId='168')
add(ao,r)
r=get(puzzle,1841)
r.update(ID='1845',RewardGroup='1116',TaskGroup='116',PuzzleImg='DK_img_memorial_card_111_puzzle',PuzzleName='金冠之下')
add(puzzle,r)
h,rs=load(task)
src=[dict(zip(h,r)) for r in rs if len(r)>2 and r[2]=='115']
assert len(src)==25
for n,r in enumerate(src):
    assert r['Reward']=='62733'
    r.update(ID=str(11600+n),Group='116',Reward='1085021',列2='海妖挖孔配套拼图；源115等量罗盘换铲')
    add(task,r)
h,rs=load(stage)
src=[dict(zip(h,r)) for r in rs if len(r)>3 and r[3]=='1112']
assert len(src)==11
for n,r in enumerate(src):
    assert r['RewardID'] in ['62731','1028168']
    r.update(ID=str(1102143+n),Group='1116',RewardID='1085023' if r['Type']=='3' else '1085022')
    add(stage,r)
h,rs=load(reward)
seq=82190100
for source,dest in [('62733','1085021'),('62731','1085022'),('1028168','1085023')]:
    src=[dict(zip(h,r)) for r in rs if len(r)>1 and r[1]==source]
    assert len(src)==(4 if source=='1028168' else 1)
    for r in src:
        seq+=1
        r.update(ID=str(seq),RewardID=dest,DisplayOrder=str(seq),列2='海妖拼图：大富翁P1原量替换')
        if r['ItemID']=='1057':r.update(ItemID='8501001',列1='打捞铲')
        elif r['ItemID']=='180097':r.update(ItemID='180111',列1='金冠之下（纪念卡）')
        add(reward,r)
r=get(schedule,10791)
r.update(ID='10806',MainActvID='108502',主活动='深渊探宝',ActvID='101845',活动名='深渊拼图',StartTime='0',DurationType='2',DurationTime='')
add(schedule,r)

name='金冠之下'
desc='沉没的王座前，她将权杖横在膝上。加冕礼只缺一个见证人，而台阶下的天鹅绒跪垫，还空着。'
source='深渊拼图活动获取'
r=get(card,97)
r.update(ID='111',备注='海妖生命加成 <color=#00B309>{0}</color>',Name=name,Desc=desc,DK_ImageSmall='DK_img_memorial_card_111_face1',DK_ImageBig='DK_img_memorial_card_111_face1',GetTips=source,GetMoreTips=source,PropertyGroup='1041',PreviewFace2ResourcePath='MemorialCardUpgrade/Tiamat/img_memorial_card_111_face2',PreviewDynamic2AssetPath='Assets/Res/Video/Memory/video_memorial_card_111_face2.mp4',DK_ImageBig2='DK_img_memorial_card_111_face2',DK_Dynamic1='DK_video_memorial_card_111_face1',DK_Dynamic2='DK_video_memorial_card_111_face2',Memory1Dialogue='1110101',Memory2Dialogue='1110201',Memory1Title='唯一的见证人',Memory2Title='王冠的影子')
add(card,r)
h,rs=load(levels)
src=[dict(zip(h,r)) for r in rs if len(r)>2 and r[2]=='1024']
assert len(src)==6
for r in src:
    level=int(r['Level'])
    r.update(Id=str(1041000+level),备注=name,Group='1041',UnlockContents={2:'1',3:'2',4:'3',5:'4',6:'5'}.get(level,''))
    add(levels,r)
r=get(item,180097)
r.update(ID='180111',Name=name+'（纪念卡）',Desc='使用后获得提亚马特纪念卡「金冠之下」。',UseParameter='111',ObtainTips=source,DK_Icon='DK_icon_card_image_111')
add(item,r)
stories=[
    ('唯一的见证人',[
        ('','沉没的王座厅只亮着一束光。提亚马特坐在光的尽头，权杖横膝，金冠映着她红发里的细金。'),
        ('提亚马特','来得正好。加冕礼，还缺一个见证人。'),
        ('','台阶下摆着一只天鹅绒跪垫。她的目光从垫子移到你身上，又慢慢移回来。'),
        ('提亚马特','……你在想，那个垫子是给谁准备的，对吧，老板？'),
        ('','你没有动。权杖顶端的琥珀光暗了一下，又亮起来。'),
        ('提亚马特','那就看着我。今天，深渊会记住是谁见证了这顶王冠。')]),
    ('王冠的影子',[
        ('','加冕礼的余音散去，她从王座前缓缓游下台阶，把金冠的影子投在你脚边。'),
        ('提亚马特','跪下，还是站着看完？……你只有一次机会，老板。'),
        ('','你迎着她的目光站定。她停在最后一级台阶上，权杖轻轻点住那只空着的跪垫。'),
        ('提亚马特','原来你真打算，站着看我戴上它。'),
        ('','她将权杖收回身侧。金色的鳍尖掠过水光，那一瞬的笑意只留给近前的你。'),
        ('提亚马特','也好。站近一点——我的见证人。')])]
for part,(title,lines) in enumerate(stories,1):
    for n,(role,text) in enumerate(lines,1):
        r=get(dialogue,970101)
        ident=1110000+part*100+n
        r.update(ID=str(ident),NextID=str(ident+1) if n<len(lines) else '0',备注=f'纪念卡111-{title}-{n}',DialogueTxt=text,RoleName=role,DK_Background=f'DK_img_memorial_card_111_memory{part}')
        add(dialogue,r)

# 多分支查空，防止下次合并撞到已使用的行号与业务组号。
for ref in ['origin/dev_festival_11','origin/dev_festival','origin/dev','origin/master']:
    for name,added in pending.items():
        raw=subprocess.check_output(['git','-C',str(repo),'show',f'{ref}:{prefix}{name}']).decode('utf-8-sig')
        rows=list(csv.reader(io.StringIO(raw),delimiter='\t'))[6:]
        occupied={r[0] for r in rows if r}
        assert not occupied.intersection(r[0] for r in added),(ref,name,'ID collision')
        h=load(name)[0]
        groupcol={'ActvPuzzle__ActvPuzzleTask.tsv':'Group','ActvPuzzle__ActvPuzzleReward.tsv':'Group','Reward__Reward.tsv':'RewardID','MemorialCard__MemorialCardLevel.tsv':'Group'}.get(name)
        if groupcol:
            col=h.index(groupcol)
            assert not {r[col] for r in rows if len(r)>col}.intersection(r[col] for r in added),(ref,name,'group collision')

for name,added in pending.items():
    original=tables[name][0]
    assert (repo/prefix/name).read_bytes()==original,('concurrent change',name)
    data=original+(b'' if original.endswith(b'\n') else b'\n')+('\n'.join('\t'.join(r) for r in added)+'\n').encode('utf-8')
    if args.apply:(repo/prefix/name).write_bytes(data)
    print(name,'+',len(added),'sha256',hashlib.sha256(data).hexdigest()[:16])
print('APPLIED' if args.apply else 'DRY_RUN_OK','25 task shovels + 20 line shovels + 10 final shovels = 55; new card111 x1; legendary tokens52003 x2; diamonds5000')
