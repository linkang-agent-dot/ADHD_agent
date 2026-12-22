# -*- coding: utf-8 -*-
"""猜酒杯朗姆酒券锚点礼包 + 顶栏「+」（用户 10-20：「把锚点礼包做了呗，还有那个加号」）。
「+」不用改代码：UITopResource 在 UIHelper.CanShowItemObtain(9201001) 为真时显示「+」，UIWineCup 券不够也弹获取途径；
只缺 Item 9201001.ObtainID → ItemObtain（类型 10 礼包列表）→ 礼包。
克隆挖孔「打捞铲补给」13701-13705（PackType 30，ContentID=活动号 ⇒ 只在活动开着时出现，TC 6001，限购 1/1/1/1/10）：
  礼包 920111-920115（$4.99/9.99/19.99/49.99/99.99），ContentID 108501 → 109301
  奖励组 85306-85310 → 92511-92515，行 16166037-16166051：铲 30/50/100/250/600 → 朗姆酒券 3/5/10/25/50
  （1 券 ≈ 11.7 铲，≈0.51 券/$），钻石 2500~50000、VIP 点 25~500 照搬
  ItemObtain 100572 → 100990；Item 9201001 第 11 列 ObtainID = 100990
放大镜 9201002 暂不配（用户只点了朗姆酒券）；新礼包未加进万圣累充白名单。
usage: python cfg_winecup_anchor_pack.py <worktree 根>
"""
import io, sys

ROOT = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/'
SRC_PACK = ['13701', '13702', '13703', '13704', '13705']
NEW_PACK = ['920111', '920112', '920113', '920114', '920115']
SRC_RG = ['85306', '85307', '85308', '85309', '85310']
NEW_RG = ['92511', '92512', '92513', '92514', '92515']
TICKETS = ['3', '5', '10', '25', '50']
ROW0 = 16166037
SHOVEL, TICKET = '8501001', '9201001'
SRC_OBTAIN, NEW_OBTAIN = '100572', '100990'
PACK_ICON = 'DK_img_Activity_winecup_icon'


def load(name):
    raw = io.open(ROOT + name, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl


def save(name, lines, nl):
    io.open(ROOT + name, 'wb').write(nl.join(lines).encode('utf-8'))


def ids_of(lines):
    return set(l.split('\t')[0] for l in lines)


# Pack
lines, nl = load('Pack__Pack.tsv')
assert not ids_of(lines) & set(NEW_PACK)
new = []
for k, src in enumerate(SRC_PACK):
    c = [l for l in lines if l.split('\t')[0] == src][0].split('\t')
    assert c[11] == '108501' and c[13] == SRC_RG[k], (src, c[11], c[13])
    c[0] = NEW_PACK[k]
    c[2] = '猜酒杯朗姆酒券直售%s-锚点礼包(克隆挖孔%s)' % (c[6], src)
    c[11] = '109301'
    c[13] = NEW_RG[k]
    c[27] = PACK_ICON
    c[35] = '朗姆酒券补给'
    new.append('\t'.join(c))
at = [i for i, l in enumerate(lines) if l.split('\t')[0] == SRC_PACK[-1]][0]
lines[at + 1:at + 1] = new
save('Pack__Pack.tsv', lines, nl)

# Reward：新行连续插在 16166036（星际穿越套装最后一行）之后
lines, nl = load('Reward__Reward.tsv')
row, new = ROW0, []
for k, g in enumerate(SRC_RG):
    for c in [l.split('\t') for l in lines if len(l.split('\t')) > 3 and l.split('\t')[1] == g]:
        c = list(c)
        c[0], c[1] = str(row), NEW_RG[k]
        if c[3] == SHOVEL:
            c[3], c[4], c[5] = TICKET, '朗姆酒券', TICKETS[k]
        new.append('\t'.join(c))
        row += 1
assert len(new) == 15, len(new)
assert not ids_of(lines) & set(r.split('\t')[0] for r in new), 'Reward 行号已被占'
at = [i for i, l in enumerate(lines) if l.split('\t')[0] == '16166036'][0]
lines[at + 1:at + 1] = new
save('Reward__Reward.tsv', lines, nl)

# ItemObtain
lines, nl = load('ItemObtain__ItemObtain.tsv')
assert NEW_OBTAIN not in ids_of(lines)
i = [k for k, l in enumerate(lines) if l.split('\t')[0] == SRC_OBTAIN][0]
c = lines[i].split('\t')
c[0], c[1], c[3] = NEW_OBTAIN, '礼包-猜酒杯-朗姆酒券(活动窗内锚点礼包)', NEW_OBTAIN
c[5], c[7] = '|'.join(NEW_PACK), '朗姆酒券'
k = max(j for j, l in enumerate(lines) if l.split('\t')[0].isdigit() and int(l.split('\t')[0]) < int(NEW_OBTAIN))
lines.insert(k + 1, '\t'.join(c))
save('ItemObtain__ItemObtain.tsv', lines, nl)

# Item 9201001.ObtainID（第 11 列）
lines, nl = load('Item__Item.tsv')
hit = 0
for j, l in enumerate(lines):
    c = l.split('\t')
    if c[0] == TICKET:
        assert c[10] == '', c[10]
        c[10] = NEW_OBTAIN
        lines[j] = '\t'.join(c)
        hit += 1
assert hit == 1
save('Item__Item.tsv', lines, nl)

# 礼包名 16 语（cn en sp fr id de kr zh ru ua jp it pl po tr th）
NAME = ['朗姆酒券补给礼包', 'Rum Voucher Supply Pack', 'Paquete de suministro de Vales de Ron', 'Pack de ravitaillement de Bons de Rhum',
        'Paket Pasokan Kupon Rum', 'Rum-Gutschein-Vorratspaket', '럼 교환권 보급 패키지', '朗姆酒券補給禮包',
        'Набор Ромовых ваучеров', 'Набір Ромових ваучерів', 'ラム酒券補給パック', 'Pacchetto rifornimenti Buoni Rum',
        'Pakiet zaopatrzenia w Kupony Rumowe', 'Pacote de suprimentos de Vales de Rum', 'Rom Kuponu İkmal Paketi', 'แพ็กเสบียงคูปองเหล้ารัม']
lines, nl = load('i18n/Text__Text.tsv')
have = ids_of(lines)
at = [j for j, l in enumerate(lines) if l.split('\t')[0] == 'TXT_Pack_Name_13705'][0]
tmpl = lines[at].split('\t')
rows = []
for p in NEW_PACK:
    key = 'TXT_Pack_Name_' + p
    assert key not in have, key
    c = list(tmpl)
    c[0] = key
    c[3:19] = NAME
    rows.append('\t'.join(c))
lines[at + 1:at + 1] = rows
save('i18n/Text__Text.tsv', lines, nl)
print('ok')
