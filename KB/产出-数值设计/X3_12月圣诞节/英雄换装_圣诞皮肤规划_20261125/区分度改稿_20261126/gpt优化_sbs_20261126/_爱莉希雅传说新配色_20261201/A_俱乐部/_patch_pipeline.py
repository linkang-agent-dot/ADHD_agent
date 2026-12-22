import io,re
p='pipeline.py'; s=io.open(p,encoding='utf-8').read().split('\n')
def setl(pred,new):
    idx=[i for i,l in enumerate(s) if pred(l)]; assert len(idx)==1,(new[:20],idx); s[idx[0]]=new
s[0]='"""爱莉希雅传说皮 104006 新配色「冰蓝银」（临时代号 ELB）× 9 支俱乐部基础动作。脚本抄自 ../../_赛米拉传说新配色_20261201/A_俱乐部/pipeline.py，'
s[1]='动作文本=_补齐与进包_20261130 里 104006 原皮那一套（free=放在胸前的右手；两支 touch_head 只写本人反应），让换装动作与原皮现役 9 支一致。'
s[3]='锚点 = references/ELB_idle_anchor.png（定稿主画 候选1_冰蓝银 抠出后对齐原皮 idle 首帧外框，prep_refs.py）。'
setl(lambda l:l.startswith('HERO ='),"HERO = {'ELB': '1040'}")
setl(lambda l:l.startswith('ORIG ='),"ORIG = {'ELB': 'RoleF1040_104006'}")
i=[k for k,l in enumerate(s) if l.startswith('DESC =')][0]
s[i]="DESC = {'ELB': '成年冬日公主，银白色长直发、头顶镶蓝宝石的小巧银冠与细辫；白色毛绒披肩与冰蓝色泡泡袖；深宝蓝丝绒胸衣绣银色雪花；白色长手套；'"
s[i+1]="               '冰蓝色缎面大摆舞会长裙，正中深宝蓝丝绒前片绣银色雪花、裙摆银色雪花纹；冰蓝银色细高跟鞋；右手轻放在胸前毛绒领口处，左手在身侧提起一点裙摆'}"
setl(lambda l:l.startswith('FREE ='),"FREE = '放在胸前的右手'")
setl(lambda l:l.startswith('KEEP ='),"KEEP = {'ELB': '左手提着的裙摆可以随动作轻摆，但最后回到首帧位置；裙摆下沿始终停在小腿中部以上，两只高跟鞋和脚踝全程露在裙摆下方清楚可见，裙摆不能垂下或甩下来盖住鞋'}")
setl(lambda l:l.startswith('INTACT ='),"INTACT = {'ELB': '全身、银冠、长发、毛绒披肩、长手套、大摆长裙和高跟鞋'}")
setl(lambda l:l.startswith("ACT = {'SMW'"),"ACT = {'ELB': {k: v.format(free=FREE) for k, v in _A.items()}}")
setl(lambda l:'服装配色全程不变' in l,"         '服装配色全程不变：冰蓝色缎面长裙 + 深宝蓝丝绒胸衣和裙中片 + 银色雪花刺绣与银色金属 + 蓝宝石 + 白毛披肩和白手套；全身没有任何金色，不能变回象牙白、酒红或金色。')")
setl(lambda l:l.startswith('_OPEN ='),"_OPEN = '双眼全程睁开看着观众，瞳孔每一帧都清楚可见；微笑时也不眯眼、不闭眼、不笑成月牙眼，只允许极短的一次自然眨眼。'")
i=[k for k,l in enumerate(s) if l.startswith('EXTRA_REV =')][0]
s[i]="EXTRA_REV = {}  # (act, rev) -> 追加句；重出时在这里登记原因"; s[i+1]=''
t='\n'.join(s).replace('发辫末梢和裙摆飘带边缘','发梢和裙摆边缘').replace('hair tips and ribbon edges','hair tips and skirt edges').replace('赛米拉传说新配色','爱莉希雅传说新配色').replace('冠饰、服装配色','银冠、服装配色')
t=t.replace('raw SMW','raw ELB').replace('prompt SMW','prompt ELB')
assert 'SMW' not in t and '1017' not in t, [l for l in t.split('\n') if 'SMW' in l or '1017' in l]
io.open(p,'w',encoding='utf-8',newline='\n').write(t)
