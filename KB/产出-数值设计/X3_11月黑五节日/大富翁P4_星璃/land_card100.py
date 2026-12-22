# -*- coding: utf-8 -*-
"""纪念卡 100「月下梳妆」(星璃) 落库：由 ../大富翁P1_艾琳娜/land_card97.py 改出（卡号 / 英雄 / 素材 / 对白 / 锚点换掉，流程不变）。
卡面 face1/face2 + 剧情 memory_1/2 → Resources/MemorialCardUpgrade/Celeste/celeste_t2_*；Memory DK×4 手工双写（插在 97_memory2 之后）；
配置补卡名 / 描述 / DK / 二阶 / 剧情对白 1000101-1000206 / Lv2-4 解锁（等级组 1032）。道具图标 DK_icon_card_image_100 另用 x3_dk_register.py（Item ns）。
用法: python land_card100.py
"""
import io, os, re, uuid, subprocess, shutil, sys, csv
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8"); csv.field_size_limit(10**9)
WT = 'C:/x3-wt-bf202611/'; CL = WT + 'client/Assets/'; TSV = WT + 'gdconfig/tsv/'
A = 'C:/ADHD_agent/KB/产出-本地化与美术/X3/黑五大富翁纪念卡_20261019/P4_星璃/'
CID = 100; FO = 'Celeste'; PRE = 'celeste'; HERO = '星璃'
NAME = '月下梳妆'
DESC = '寝殿的烛光映着镜台，她侧坐着戴上那枚金星耳坠，抬眼看你；原来女神也会为了见一个人，认真打扮很久。'
PICK = {'face1': 'xl_face1_r8_1b_680x1024.png', 'face2': 'xl_face2_r9_b_680x1024.png',
        'memory_1': 'xl_memory1_r9_c1_576x1024.png', 'memory_2': 'xl_memory2_r9_c2_576x1024.png'}
N = None
MEM = [('深夜的信使', [(None, '长廊尽头只剩一排烛台还暗着，你攥着那封火漆信，脚步声在黑石地面上回响。'), (1, '这么晚还有客人？……别紧张，我只是在点蜡烛。'), (None, '有人托我把这封信送给神殿的主人。'), (1, '神殿的主人就在你面前。不过——送信的人，我倒是第一次见。'), (None, '那……信送到了，我是不是该走了？'), (1, '蜡烛才刚点亮，路还长得很。留下来，陪我把这一排点完吧。')]), ('窗前的耳坠', [(None, '寝殿的窗开着，月光落在她的发辫上，镜台上那对金星耳坠还剩一只没戴。'), (1, '手稳一点……这只耳坠，我只让你碰。'), (None, '女神也要自己戴首饰？'), (1, '平时有星光替我打扮。可今晚，我想让你来。'), (None, '戴好了。很好看。'), (1, '那就记住这个样子——下次你来，我还为你这样打扮。')])]

# ---------- 资源 ----------
allg = subprocess.run(['git', '-C', 'C:/x3-project', 'grep', '-h', '-o', '^guid: [0-9a-f]*', 'origin/dev_festival', '--',
                       'client/Assets/Resources', 'client/Assets/Res'], capture_output=True, text=True).stdout
used = set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g = uuid.uuid4().hex
        if g not in used: used.add(g); return g
U = CL + 'Resources/MemorialCardUpgrade/'
face_t = io.open(U + 'Marina/marina_t2_face1.png.meta', encoding='utf-8').read()
mem_t = io.open(U + 'Tiamat/tiamat_t2_memory_1.png.meta', encoding='utf-8').read()
dir_t = io.open(U + 'Marina.meta', encoding='utf-8').read()
d = U + FO; assert not os.path.exists(d), d
os.makedirs(d); io.open(d + '.meta', 'w', encoding='utf-8', newline='\n').write(re.sub(r'guid: [0-9a-f]+', 'guid: ' + ng(), dir_t, 1))
disp, pk, pv = [], [], []
for slot, src in PICK.items():
    fn = f'{PRE}_t2_{slot}.png'; dst = d + '/' + fn
    im = Image.open(A + src).convert('RGB')
    size = (680, 1024) if slot.startswith('face') else (576, 1024)
    if im.size != size: im = im.resize(size, Image.LANCZOS)
    im.save(dst)
    g = ng(); m = re.sub(r'^guid: [0-9a-f]+', 'guid: ' + g, face_t if slot.startswith('face') else mem_t, count=1, flags=re.M)
    m = re.sub(r'spriteID: [0-9a-f]+', 'spriteID: ' + uuid.uuid4().hex, m)
    io.open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(m)
    k = f'img_memorial_card_{CID}_{slot.replace("_", "")}'
    disp.append(f'  - key: {k}\n    type: Memory\n    desc: Memorial card {CID} {slot} (Celeste blackfriday)\n    guid: {g}\n    exportCode: 0\n')
    pk.append(f'    - DK_{k}\n'); pv.append(f'    - key: DK_{k}\n      objPath: Assets/Resources/MemorialCardUpgrade/{FO}/{fn}\n')
p = CL + 'Editor/Config/DisplayKey/Display_Memory.asset'; s = io.open(p, encoding='utf-8', newline='').read()
a = '  - key: img_memorial_card_97_memory2\n'; assert s.count(a) == 1; i = s.index(a); j = s.index('  - key:', i + len(a))
io.open(p, 'w', encoding='utf-8', newline='').write(s[:j] + ''.join(disp) + s[j:])
p = CL + 'Res/Config/DisplayKey/Path_Memory.asset'; s = io.open(p, encoding='utf-8', newline='').read()
a = '    - DK_img_memorial_card_97_memory2\n'; assert s.count(a) == 1; i = s.index(a) + len(a); s = s[:i] + ''.join(pk) + s[i:]
b = '    - key: DK_img_memorial_card_97_memory2\n'; i = s.index(b) + len(b); i = s.index('\n', i) + 1; s = s[:i] + ''.join(pv) + s[i:]
io.open(p, 'w', encoding='utf-8', newline='').write(s)
ks = re.findall(r'^    - (DK_\S+)$', s, re.M); vs = re.findall(r'^    - key: (DK_\S+)$', s, re.M); assert ks == vs, 'Path keys/values 错位'

# ---------- 配置 ----------
def hdr(rows):
    return next(i for i in range(12) if rows[i] and rows[i][0] in ('ID', 'Id'))
def edit_tsv(name, fn):
    f = TSV + name + '.tsv'; raw = io.open(f, encoding='utf-8', newline='').read(); L = raw.split('\n')
    cols = list(csv.reader(io.StringIO(raw, newline=''), delimiter='\t'))
    cols = cols[hdr(cols)]
    for i, l in enumerate(L):
        c = l.split('\t')
        if c and c[0]:
            r = fn(c, cols)
            if r: L[i] = '\t'.join(r)
    io.open(f, 'w', encoding='utf-8', newline='').write('\n'.join(L))
    return cols
def mc(c, cols):
    if c[0] != str(CID): return None
    while len(c) < len(cols): c.append('')
    v = {'Name': NAME, 'Desc': DESC, 'DK_ImageSmall': f'DK_img_memorial_card_{CID}_face1', 'DK_ImageBig': f'DK_img_memorial_card_{CID}_face1',
         'DK_ImageBig2': f'DK_img_memorial_card_{CID}_face2', 'PreviewFace2ResourcePath': f'MemorialCardUpgrade/{FO}/{PRE}_t2_face2',
         'Memory1Dialogue': f'{CID}0101', 'Memory2Dialogue': f'{CID}0201', 'Memory1Title': MEM[0][0], 'Memory2Title': MEM[1][0]}
    for k, x in v.items(): c[cols.index(k)] = x
    return c
edit_tsv('MemorialCard__MemorialCard', mc)
def lv(c, cols):
    u = {'1032002': '1', '1032003': '2', '1032004': '3'}
    if c[0] not in u and not (c[0].startswith('1032') and len(c[0]) == 7): return None
    j = cols.index('UnlockContents')
    while len(c) <= j: c.append('')
    c[cols.index('备注')] = NAME
    if c[0] in u: c[j] = u[c[0]]
    return c
edit_tsv('MemorialCard__MemorialCardLevel', lv)
def it(c, cols):
    if c[0] != '180100': return None
    c[cols.index('Name')] = f'{NAME}（纪念卡）'; c[cols.index('Desc')] = f'使用后获得星璃纪念卡「{NAME}」。'
    c[cols.index('DK_Icon')] = f'DK_icon_card_image_{CID}'
    return c
edit_tsv('Item__Item', it)
# 集市道具名备注
edit_tsv('ActvExchange__ActvExchange', lambda c, cols: (c.__setitem__(cols.index('道具名'), f'{NAME}（纪念卡）') or c)
         if len(c) > cols.index('ChangeItem') and c[cols.index('ChangeItem')] == '180100' else None)
# 剧情对白（照万圣 dlg.py：首行=旁白，RoleName=英雄名）
f = TSV + 'Dialogue__Dialogue.tsv'; raw = io.open(f, encoding='utf-8', newline='').read()
R = list(csv.reader(io.StringIO(raw, newline=''), delimiter='\t')); cols = R[hdr(R)]
src = next(r for r in R if r and r[0] == '920102'); L = len(src)
assert f'\n{CID}0101\t' not in raw
lines = []
for mi, (title, ls) in enumerate(MEM, 1):
    for li, (who, txt) in enumerate(ls, 1):
        c = [''] * len(cols)
        c[0] = f'{CID}{mi:02d}{li:02d}'; c[1] = f'{CID}{mi:02d}{li + 1:02d}' if li < len(ls) else '0'
        for k, v in {'Type': '1', '备注': f'纪念卡{CID}-{title}-{li}', 'DialogueTxt': txt, 'TxtType': '1', 'RoleSide': '1',
                     'DK_Background': f'DK_img_memorial_card_{CID}_memory{mi}'}.items(): c[cols.index(k)] = v
        if who: c[cols.index('RoleName')] = HERO
        lines.append('\t'.join(c[:L]))
io.open(f, 'w', encoding='utf-8', newline='').write(raw + '\n'.join(lines) + '\n')
print('ok: 4 Memory DK + config + dialogue', len(lines))
