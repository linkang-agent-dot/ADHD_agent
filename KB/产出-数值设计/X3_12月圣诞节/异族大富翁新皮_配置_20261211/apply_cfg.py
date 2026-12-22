# -*- coding: utf-8 -*-
"""异族大富翁两款新皮配置：HeroSkin/Item 克隆行、Text 新行+共享行追加 key、Reward 换道具。字节级插入，不经 csv.writer。
用法: python apply_cfg.py <gdconfig/tsv 目录>"""
import sys, os
T = sys.argv[1]

def load(p):
    return open(os.path.join(T, p), 'rb').read().decode('utf-8').split('\n')
def save(p, lines):
    open(os.path.join(T, p), 'wb').write('\n'.join(lines).encode('utf-8'))

SK = {
 'v': dict(skin='102803', base='102802', item='5302803', bitem='5302802', hero='28', n='03', name='圣夜星辰·维奥莱特', short='圣夜星辰',
           note='26圣诞-异族大富翁特权3档($49.99)-维奥莱特新皮（猎手视频同款）', inote='26圣诞-异族大富翁特权3档维奥莱特新皮,只加属性不配技能', cname='维奥莱特'),
 'h': dict(skin='103407', base='103406', item='5303407', bitem='5303406', hero='34', n='07', name='圣夜兔影·霍普金斯', short='圣夜兔影',
           note='26圣诞-异族大富翁圣夜跨服榜TOP50-霍普金斯新皮（猎手视频同款）', inote='26圣诞-异族大富翁跨服榜TOP50霍普金斯新皮,只加属性不配技能', cname='霍普金斯'),
}
# ---- HeroSkin
L = load('Hero__HeroSkin.tsv')
for k, s in SK.items():
    assert not any(l.split('\t')[0] == s['skin'] for l in L), s['skin'] + ' 已存在'
    idx = [i for i, l in enumerate(L) if l.split('\t')[0] == s['base']]; assert len(idx) == 1
    f = L[idx[0]].split('\t'); n = len(f)
    f[0] = s['skin']; f[1] = s['note']; f[2] = s['name']
    f[5] = f"DK_Img_C_H_{s['hero']}_Skin{s['n']}"; f[6] = f"DK_Role_F_{s['hero']}_Skin{s['n']}"; f[9] = f"DK_Role_C_{s['hero']}_Skin{s['n']}"
    f[11] = s['item']; f[20] = f"DK_video_{s['skin']}"
    assert len(f) == n
    L.insert(idx[0] + 1, '\t'.join(f))
save('Hero__HeroSkin.tsv', L)
# ---- Item
L = load('Item__Item.tsv')
for k, s in SK.items():
    assert not any(l.split('\t')[0] == s['item'] for l in L), s['item'] + ' 已存在'
    idx = [i for i, l in enumerate(L) if l.split('\t')[0] == s['bitem']]; assert len(idx) == 1
    f = L[idx[0]].split('\t'); n = len(f)
    f[0] = s['item']; f[1] = s['name']; f[2] = s['inote']; f[3] = f"使用后可获得{s['cname']}皮肤——{s['short']}。"
    f[8] = f"{s['skin']}|-1"; f[10] = ''; f[20] = f"DK_Img_C_H_{s['hero']}_Skin{s['n']}"
    assert len(f) == n
    L.insert(idx[0] + 1, '\t'.join(f))
save('Item__Item.tsv', L)
# ---- Reward
L = load('Reward__Reward.tsv'); hit = 0
for i, l in enumerate(L):
    f = l.split('\t')
    if len(f) > 11 and f[0] == '152001256' and f[3] == '5302802':
        f[3] = '5302803'; f[11] = '异族大富翁P4-特权礼包档3($49.99 维奥莱特圣诞新皮·圣夜星辰)'; L[i] = '\t'.join(f); hit += 1
    elif len(f) > 11 and f[0] in ('152001309','152001313','152001317','152001321','152001325','152001329') and f[3] == '5303406':
        f[3] = '5303407'; f[11] = f[11].replace('霍普金斯染色', '霍普金斯新皮·圣夜兔影'); L[i] = '\t'.join(f); hit += 1
assert hit == 7, hit
save('Reward__Reward.tsv', L)
# ---- Text
TX = {
 'v': (['圣夜星辰·维奥莱特','Holy Night Starlight Violet','Violeta Luz Estelar de Nochebuena','Violet Lumière Étoilée de la Nuit Sainte','Violet Cahaya Bintang Malam Suci','Violet Sternenlicht der Heiligen Nacht','성야의 별빛 비올레트','聖夜星辰·維奧萊特','Виолет Звёздный свет Святой ночи','Вайолет Зоряне світло Святої ночі','聖夜の星辰・ヴァイオレット','Violet Luce Stellare della Notte Santa','Violet Gwiezdny Blask Świętej Nocy','Violet Luz Estelar da Noite Santa','Kutsal Gece Yıldız Işığı Violet','Violet แสงดาวราตรีศักดิ์สิทธิ์'],
       ['使用后可获得维奥莱特皮肤——圣夜星辰。','Unlocks the Violet skin —— Holy Night Starlight.','Desbloquea la skin de Violeta —— Luz Estelar de Nochebuena.','Débloque le skin de Violet —— Lumière Étoilée de la Nuit Sainte.','Membuka skin Violet —— Cahaya Bintang Malam Suci.','Schaltet den Violet-Skin frei —— Sternenlicht der Heiligen Nacht.','사용 시 비올레트 스킨—성야의 별빛을 획득할 수 있습니다.','使用後可獲得維奧萊特皮膚——聖夜星辰。','Открывает облик Виолет —— Звёздный свет Святой ночи.','Відкриває скін Вайолет —— Зоряне світло Святої ночі.','使用するとヴァイオレットのスキン——聖夜の星辰を獲得します。','Sblocca la skin di Violet —— Luce Stellare della Notte Santa.','Odblokowuje skórkę Violet —— Gwiezdny Blask Świętej Nocy.','Desbloqueia a skin de Violet —— Luz Estelar da Noite Santa.','Violet kostümünü açar —— Kutsal Gece Yıldız Işığı.','ปลดล็อคสกินViolet —— แสงดาวราตรีศักดิ์สิทธิ์.']),
 'h': (['圣夜兔影·霍普金斯','Holy Night Bunny Hopkins','Conejita de Nochebuena Hopkins','Lapine de la Nuit Sainte Hopkins','Kelinci Malam Suci Hopkins','Hasin der Heiligen Nacht Hopkins','성야의 토끼 그림자 홉킨스','聖夜兔影·霍普金斯','Зайка Святой ночи Хопкинс','Зайчиця Святої ночі Гопкінс','聖夜の兎影・ホプキンス','Coniglietta della Notte Santa Hopkins','Króliczka Świętej Nocy Hopkins','Coelhinha da Noite Santa Hopkins','Kutsal Gece Tavşanı Hopkins','กระต่ายราตรีศักดิ์สิทธิ์ ฮอปกินส์'],
       ['使用后可获得霍普金斯皮肤——圣夜兔影。','Unlocks the Hopkins skin —— Holy Night Bunny.','Desbloquea la skin de Hopkins —— Conejita de Nochebuena.','Débloque le skin de Hopkins —— Lapine de la Nuit Sainte.','Membuka skin Hopkins —— Kelinci Malam Suci.','Schaltet den Hopkins-Skin frei —— Hasin der Heiligen Nacht.','사용 시 홉킨스 스킨—성야의 토끼 그림자를 획득할 수 있습니다.','使用後可獲得霍普金斯皮膚——聖夜兔影。','Открывает облик Хопкинс —— Зайка Святой ночи.','Відкриває скін Гопкінс —— Зайчиця Святої ночі.','使用するとホプキンスのスキン——聖夜の兎影を獲得します。','Sblocca la skin di Hopkins —— Coniglietta della Notte Santa.','Odblokowuje skórkę Hopkins —— Króliczka Świętej Nocy.','Desbloqueia a skin de Hopkins —— Coelhinha da Noite Santa.','Hopkins kostümünü açar —— Kutsal Gece Tavşanı.','ปลดล็อคสกินฮอปกินส์ —— กระต่ายราตรีศักดิ์สิทธิ์.']),
}
L = load('i18n/Text__Text.tsv')
W = len(L[0].split('\t'))
anchor = [i for i, l in enumerate(L) if l.split('\t')[0] == 'TXT_Item_Desc_5303406']; assert len(anchor) == 1
new = []
for k, s in SK.items():
    nm, ds = TX[k]
    for key, vals in ((f"TXT_HeroSkin_Name_{s['skin']}|TXT_Item_Name_{s['item']}", nm), (f"TXT_Item_Desc_{s['item']}", ds)):
        assert not any(key.split('|')[0] in l.split('\t')[0].split('|') for l in L), key
        row = [key, 'AI', ''] + vals; row += [''] * (W - len(row)); new.append('\t'.join(row))
L[anchor[0] + 1:anchor[0] + 1] = new
# 共享行追加 key：史诗标签、获取途径
def append_key(pred_key, add):
    idx = [i for i, l in enumerate(L) if pred_key in l.split('\t')[0].split('|')]; assert len(idx) == 1, pred_key
    f = L[idx[0]].split('\t'); ks = f[0].split('|')
    for a in add:
        if a not in ks: ks.append(a)
    f[0] = '|'.join(ks); L[idx[0]] = '\t'.join(f)
append_key('TXT_HeroSkin_CollectTxt_102802', ['TXT_HeroSkin_CollectTxt_102803', 'TXT_HeroSkin_CollectTxt_103407'])
ot = [i for i, l in enumerate(L) if 'TXT_Item_ObtainTips_5302802' in l.split('\t')[0].split('|')]
if ot: append_key('TXT_Item_ObtainTips_5302802', ['TXT_Item_ObtainTips_5302803', 'TXT_Item_ObtainTips_5303407'])
else: print('WARN: 没找到 TXT_Item_ObtainTips_5302802 共享行')
save('i18n/Text__Text.tsv', L)
print('done')
