import io
from t import Tab
T='C:/x3p-wt-hwvoy/gdconfig/tsv/'
N=None
S={93:('夜玫瑰',[('玫瑰迷宫之约',[(N,'舞会散场，她提着裙摆领你穿过古堡后的玫瑰迷宫。'),(1,'跟紧些。这座迷宫，只有我知道出口。'),(N,'那你为什么带我进来？'),(1,'因为这枝玫瑰，我想亲手交给一个不会迷路的人。'),(N,'我收下了。然后呢？'),(1,'然后——绯月升起的时候，来塔楼找我。别让我等。')]),
                ('假面的丝结',[(N,'塔楼私室的镜前，她把那枝玫瑰放回你掌心，指尖停在眼罩的丝结上。'),(1,'你来了。我还以为你会被月色吓退。'),(N,'这次不戴着它了吗？'),(1,'假面是给舞会的。今晚这里，只有你一位客人。'),(N,'那就让我看看真正的你。'),(1,'结解开了……记住这张脸，它从今夜起只给你看。')])]),
   94:('哈妮',[('集市的南瓜糖',[(N,'万圣集市灯火正盛，她在摊位间俯身，把一颗发光的南瓜糖放进你手心。'),(1,'拿好，这是给迷路旅人的护身符。'),(N,'我看起来像迷路了？'),(1,'在魔女的集市里东张西望的，都算迷路。'),(N,'那护身符能带我去哪？'),(1,'去我的小屋。今晚还差最后一句咒语，得有人在旁边听着。')]),
                ('最后一句咒语',[(N,'夜深了，阁楼圆窗外的南瓜灯一盏盏暗下，她压低帽檐靠近你。'),(1,'手给我。这句咒语要写在掌心才灵。'),(N,'是什么咒语？'),(1,'一个很老的魔法……念完之后，被念的人就走不掉了。'),(N,'那你念吧。'),(1,'嘘——已经念完了。你感觉到了吗？它的名字，叫留下。')])]),
   96:('阿迪娜',[('拉住你的手',[(N,'月蚀吞没了天光，南瓜田里的稻草人一个接一个亮起了眼。'),(1,'别回头，抓住我的手。'),(N,'它们在动……'),(1,'让它们动。这片田今晚归我守，你只管站在我身后。'),(N,'你一个人守得住？'),(1,'我从没一个人守过——现在多了你，更不会输。')]),
                ('篝火边的暖光',[(N,'天亮之前，篝火只剩余烬，她放下镰刀，在你身旁坐下。'),(1,'结束了。今晚的猎物，一个都没跑掉。'),(N,'你不累吗？'),(1,'累。但猎人收工前，要先确认重要的东西还在。'),(N,'确认到了吗？'),(1,'嗯。南瓜灯里最后一点暖光，给你——这样天亮了你也记得我。')])])}
D=Tab('Dialogue__Dialogue'); cols=D.cols
src=D.get('920102'); assert src
lines=[]
for cid,(hero,mems) in S.items():
    for mi,(title,ls) in enumerate(mems,1):
        for li,(who,txt) in enumerate(ls,1):
            c=['']*len(cols)
            c[0]=f'{cid}{mi:02d}{li:02d}'; c[1]=f'{cid}{mi:02d}{li+1:02d}' if li<len(ls) else '0'
            for k,v in {'Type':'1','备注':f'纪念卡{cid}-{title}-{li}','DialogueTxt':txt,'TxtType':'1','RoleSide':'1','DK_Background':f'DK_img_memorial_card_{cid}_memory{mi}'}.items(): c[cols.index(k)]=v
            if who: c[cols.index('RoleName')]=hero
            lines.append(c)
# trim trailing to source row length style
L=len(src)
f=T+'Dialogue__Dialogue.tsv'; s=io.open(f,encoding='utf-8',newline='').read()
assert '\n930101\t' not in s
s+='\n'.join('\t'.join(c[:L]) for c in lines)+'\n'
io.open(f,'w',encoding='utf-8',newline='').write(s)
# MemorialCard fields
M=Tab('MemorialCard__MemorialCard'); mc=M.cols
f=T+'MemorialCard__MemorialCard.tsv'; R=io.open(f,encoding='utf-8',newline='').read().split('\n')
for i,l in enumerate(R):
    c=l.split('\t')
    if c[0] in ('93','94','96'):
        cid=int(c[0]); t1,t2=S[cid][1][0][0],S[cid][1][1][0]
        while len(c)<len(mc): c.append('')
        c[mc.index('Memory1Dialogue')]=f'{cid}0101'; c[mc.index('Memory2Dialogue')]=f'{cid}0201'
        c[mc.index('Memory1Title')]=t1; c[mc.index('Memory2Title')]=t2; R[i]='\t'.join(c)
io.open(f,'w',encoding='utf-8',newline='').write('\n'.join(R))
# Level unlocks: L2=1, L3=2, L4=3
ML=Tab('MemorialCard__MemorialCardLevel'); uj=ML.cols.index('UnlockContents')
f=T+'MemorialCard__MemorialCardLevel.tsv'; R=io.open(f,encoding='utf-8',newline='').read().split('\n')
u={'002':'1','003':'2','004':'3'}
for i,l in enumerate(R):
    c=l.split('\t')
    if c[0][:4] in ('1025','1026','1028') and len(c[0])==7 and c[0][4:] in u:
        while len(c)<=uj: c.append('')
        c[uj]=u[c[0][4:]]; R[i]='\t'.join(c)
io.open(f,'w',encoding='utf-8',newline='').write('\n'.join(R))
print('dialogue rows',len(lines))
