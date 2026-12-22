# -*- coding: utf-8 -*-
"""纪念卡 97「猎月之约」(艾琳娜) 落库：卡面 face1/face2 + 剧情 memory_1/2 → Resources/MemorialCardUpgrade/Elina/，
Memory DK×4 手工双写（插在 95_memory2 之后，照万圣 reg_cards / reg_r2 规则）；配置补卡名 / DK / 二阶 / 剧情对白 / Lv2-4 解锁。
道具图标 icon_card_image_97 另用 x3_dk_register.py（Item ns）。动态卡面未做，Lv5/6 不挂解锁。
用法: python land_card97.py
"""
import io, os, re, uuid, subprocess, shutil, sys, csv
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8"); csv.field_size_limit(10**9)
WT = 'C:/x3-wt-bf202611/'; CL = WT + 'client/Assets/'; TSV = WT + 'gdconfig/tsv/'
A = 'C:/ADHD_agent/KB/产出-本地化与美术/X3/黑五大富翁纪念卡_20261019/P1_艾琳娜/'
CID = 97; FO = 'Elina'; PRE = 'elina'
NAME = '猎月之约'
DESC = '猎人之月升上圣泉，她放下那张银月长弓，踏着白石台阶向你走来；女神的箭从不落空，今夜它只为你停下。'
PICK = {'face1': 'el_face1_r3_c2b_680x1024.png', 'face2': 'el_face2_r3_c2_1360x2048.png',
        'memory_1': 'el_memory1_r3_c1_576x1024.png', 'memory_2': 'el_memory2_r3_c1_576x1024.png'}
N = None
MEM = [('林中的篝火', [(N, '猎人之月挂在松林上空，你在落叶里摔了一跤，篝火那头传来轻快的脚步声。'), (1, '别乱动——这片林子夜里有狼。来，抓住我的手。'),
                    (N, '谢谢……你一个人在这儿打猎？'), (1, '月亮这么亮的晚上，我从不失手。倒是你，怎么一个人走到这么深的地方？'),
                    (N, '大概……是被这轮月亮引过来的。'), (1, '那它眼光不错。今晚先陪我守着这堆火，天亮了我送你出林子。')]),
       ('月神的箭', [(N, '山顶的月神殿只剩几根断柱。满月升到她身后时，那身绿色猎装化成了银白与夜色。'), (1, '林子里的女猎手只是我的伪装。现在你看到的，才是真正的我。'),
                  (N, '阿尔忒弥斯……原来一直是你。'), (1, '这支箭是用月光铸的，从不落空。我把它交给你。'),
                  (N, '为什么是我？'), (1, '因为从今夜起，它要追的方向，只有你。')])]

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
    disp.append(f'  - key: {k}\n    type: Memory\n    desc: Memorial card {CID} {slot} (Elina blackfriday)\n    guid: {g}\n    exportCode: 0\n')
    pk.append(f'    - DK_{k}\n'); pv.append(f'    - key: DK_{k}\n      objPath: Assets/Resources/MemorialCardUpgrade/{FO}/{fn}\n')
p = CL + 'Editor/Config/DisplayKey/Display_Memory.asset'; s = io.open(p, encoding='utf-8', newline='').read()
a = '  - key: img_memorial_card_95_memory2\n'; assert s.count(a) == 1; i = s.index(a); j = s.index('  - key:', i + len(a))
io.open(p, 'w', encoding='utf-8', newline='').write(s[:j] + ''.join(disp) + s[j:])
p = CL + 'Res/Config/DisplayKey/Path_Memory.asset'; s = io.open(p, encoding='utf-8', newline='').read()
a = '    - DK_img_memorial_card_95_memory2\n'; assert s.count(a) == 1; i = s.index(a) + len(a); s = s[:i] + ''.join(pk) + s[i:]
b = '    - key: DK_img_memorial_card_95_memory2\n'; i = s.index(b) + len(b); i = s.index('\n', i) + 1; s = s[:i] + ''.join(pv) + s[i:]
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
    u = {'1029002': '1', '1029003': '2', '1029004': '3'}
    if c[0] not in u and not (c[0].startswith('1029') and len(c[0]) == 7): return None
    j = cols.index('UnlockContents')
    while len(c) <= j: c.append('')
    c[cols.index('备注')] = NAME
    if c[0] in u: c[j] = u[c[0]]
    return c
edit_tsv('MemorialCard__MemorialCardLevel', lv)
def it(c, cols):
    if c[0] != '180097': return None
    c[cols.index('Name')] = f'{NAME}（纪念卡）'; c[cols.index('Desc')] = f'使用后获得艾琳娜纪念卡「{NAME}」。'
    c[cols.index('DK_Icon')] = f'DK_icon_card_image_{CID}'
    return c
edit_tsv('Item__Item', it)
# 集市道具名备注
edit_tsv('ActvExchange__ActvExchange', lambda c, cols: (c.__setitem__(cols.index('道具名'), f'{NAME}（纪念卡）') or c)
         if len(c) > cols.index('ChangeItem') and c[cols.index('ChangeItem')] == '180097' else None)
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
        if who: c[cols.index('RoleName')] = '艾琳娜'
        lines.append('\t'.join(c[:L]))
io.open(f, 'w', encoding='utf-8', newline='').write(raw + '\n'.join(lines) + '\n')
print('ok: 4 Memory DK + config + dialogue', len(lines))
