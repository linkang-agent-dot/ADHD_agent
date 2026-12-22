# -*- coding: utf-8 -*-
"""前期版钓鱼独立兑换 10072114/8503（去感恩鉴赏宝箱、加金钩渔环头像框 80365/10103）。
用法: python apply_early_shop.py <gdconfig/tsv 目录>。新 ID 已存在则断言失败。按表头英文名定位列。"""
import io, sys, os
D = sys.argv[1]
def rd(p): return io.open(os.path.join(D, p), encoding='utf-8', newline='').read().split('\n')
def wr(p, L): io.open(os.path.join(D, p), 'w', encoding='utf-8', newline='').write('\n'.join(L))
def hdr(L): return [i for i, l in enumerate(L[:120]) if l.startswith('ID\t')][0]
def find(L, key, start):
    r = [i for i in range(start, len(L)) if L[i].split('\t')[0] == key]
    assert len(r) == 1, (key, r); return r[0]
def absent(L, key, start):
    assert not any(l.split('\t')[0] == key for l in L[start:]), 'already exists: ' + key

# ActvOnline
p = 'ActvOnline__ActvOnline.tsv'; L = rd(p); hi = hdr(L); h = L[hi].split('\t')
absent(L, '10072114', hi + 1)
i = find(L, '10072108', hi + 1); c = L[i].split('\t')
assert c[h.index('ContentID')] == '8502'
c[0] = '10072114'; c[h.index('ContentID')] = '8503'
L.insert(i + 1, '\t'.join(c)); wr(p, L)

# ActvExchange
p = 'ActvExchange__ActvExchange.tsv'; L = rd(p); hi = hdr(L); h = L[hi].split('\t')
# 850302（原 850126 月神头像框 5304712）用户 11-30 要求前期版不卖，号空着不用；850138/139 感恩鉴赏宝箱不搬。
src = ['850124', '850125', None, '850128', '850129', '850130', '850131', '850132', '850133', '850134', '850135', '850136', '850137', '850140']
new = []
for n, s in enumerate(src):
    absent(L, str(850300 + n), hi + 1)
    if s is None: continue
    c = L[find(L, s, hi + 1)].split('\t'); assert c[1] == '8502'
    c[0] = str(850300 + n); c[1] = '8503'; new.append('\t'.join(c))
src = [s for s in src if s]
f = L[find(L, '850140', hi + 1)].split('\t')
f[0] = '850314'; f[h.index('ContentID')] = '8503'; f[h.index('ChangeItem')] = '80365'; f[4] = '金钩渔环头像框'
f[h.index('ChangeItemNum')] = '1'; f[h.index('NeedItem')] = '9201077'; f[h.index('NeedItemNum')] = '1000'
f[h.index('Limit')] = '1'; f[h.index('Sort')] = '997'; f[h.index('Label')] = '专属'
new.append('\t'.join(f))
last = max(find(L, s, hi + 1) for s in src)
L[last + 1:last + 1] = new; wr(p, L)

# Item
p = 'Item__Item.tsv'; L = rd(p); hi = hdr(L); h = L[hi].split('\t')
absent(L, '80365', hi + 1)
i = find(L, '80364', hi + 1); c = L[i].split('\t')
c[0] = '80365'; c[1] = '金钩渔环头像框（永久）'; c[2] = '头像框-钓鱼大师前期服龄版兑换商店（永久）'
c[h.index('Desc')] = '使用后可获得头像框「金钩渔环」，永久有效。'
c[h.index('UseParameter')] = '10103|-1'; c[h.index('ObtainTips')] = '钓鱼大师鱼币兑换获取'
c[h.index('DK_Icon')] = 'DK_Img_Player_AvatarFrame_fishing_master'
L.insert(i + 1, '\t'.join(c)); wr(p, L)

# Personalize
p = 'Personalize__PersonalizeAvatarFrameCfg.tsv'; L = rd(p); hi = hdr(L); h = L[hi].split('\t')
absent(L, '10103', hi + 1)
# Order 只管排序、表里本就有重复；取当前最大的 2xx 段 +1（df 12-01 为 227，本地测试 WT 用的是 224）。
orders = [int(l.split('\t')[h.index('Order')]) for l in L[hi + 1:] if l.count('\t') > 3 and l.split('\t')[h.index('Order')].isdigit()]
order = str(max(o for o in orders if 200 <= o < 300) + 1)
i = find(L, '10102', hi + 1); c = L[i].split('\t')
c[0] = '10103'; c[h.index('Order')] = order; print('frame Order', order); c[h.index('ImgRes')] = 'DK_Img_Player_AvatarFrame_fishing_master'
c[h.index('SourceDesc')] = '钓鱼大师鱼币兑换获取'; c[h.index('Name')] = '金钩渔环'
L.insert(i + 1, '\t'.join(c)); wr(p, L)

# Text
p = 'i18n/Text__Text.tsv'; L = rd(p)
keys0 = {k for l in L for k in l.split('\t')[0].split('|')}
for k in ['TXT_Item_Name_80365', 'TXT_Item_Desc_80365', 'TXT_Item_ObtainTips_80365', 'TXT_PersonalizeAvatarFrameCfg_Name_10103',
          'TXT_ActvOnline_ActvName_10072114'] + ['TXT_ActvExchange_Label_%d' % x for x in (850300, 850301, 850302, 850307, 850313, 850314)]:
    assert k not in keys0, k
def alias(first_key, add):
    idx = [i for i, l in enumerate(L) if l.split('\t')[0].split('|')[0] == first_key]
    assert len(idx) == 1, (first_key, idx)
    c = L[idx[0]].split('\t'); c[0] += ''.join('|' + a for a in add); L[idx[0]] = '\t'.join(c)
alias('TXT_ActvOnline_ActvName_10072108', ['TXT_ActvOnline_ActvName_10072114'])
alias('TXT_ActvExchange_Label_850124', ['TXT_ActvExchange_Label_850300', 'TXT_ActvExchange_Label_850313', 'TXT_ActvExchange_Label_850314'])
alias('TXT_ActvExchange_Label_850125', ['TXT_ActvExchange_Label_850301'])
alias('TXT_ActvExchange_Label_850132', ['TXT_ActvExchange_Label_850307'])
TAIL = '\t' * 9
def row(k, vals):
    assert len(vals) == 16; return k + '\tAI\t\t' + '\t'.join(vals) + TAIL
NAME = ['金钩渔环', 'Golden Hook Ring', 'Anillo del Anzuelo Dorado', "Anneau de l'Hameçon Doré", 'Cincin Kail Emas', 'Goldhaken-Ring',
        '황금 낚싯바늘 고리', '金鉤漁環', 'Кольцо золотого крючка', 'Кільце золотого гачка', '金針の漁環', "Anello dell'Amo d'Oro",
        'Pierścień Złotego Haczyka', 'Anel do Anzol Dourado', 'Altın Olta Halkası', 'วงแหวนเบ็ดทองคำ']
INAME = ['金钩渔环头像框（永久）', 'Golden Hook Ring Avatar Frame (Permanent)', 'Marco de Avatar Anillo del Anzuelo Dorado (Permanente)',
         "Cadre d'Avatar Anneau de l'Hameçon Doré (Permanent)", 'Bingkai Cincin Kail Emas (Permanen)', 'Avatar Rahmen Goldhaken-Ring (Dauerhaft)',
         '황금 낚싯바늘 고리 프레임(영구)', '金鉤漁環頭像框（永久）', 'Рамка аватара «Кольцо золотого крючка» (Постоянная)',
         'Рамка аватара «Кільце золотого гачка» (Постійна)', '金針の漁環アバターフレーム（永久）', "Cornice Avatar Anello dell'Amo d'Oro (Permanente)",
         'Ramka Awatara Pierścień Złotego Haczyka (Stała)', 'Moldura de Avatar Anel do Anzol Dourado (Permanente)',
         'Altın Olta Halkası Avatar Çerçevesi (Kalıcı)', 'กรอบอวาตาร์ วงแหวนเบ็ดทองคำ (ถาวร)']
DESC = ['使用后可获得头像框「金钩渔环」，永久有效。', 'Use to obtain the avatar frame “Golden Hook Ring”, permanent.',
        'Úsalo para obtener el marco de avatar “Anillo del Anzuelo Dorado”. Permanente.',
        "Utilisez-le pour obtenir le cadre d'avatar « Anneau de l'Hameçon Doré ». Permanent.",
        'Gunakan untuk mendapatkan bingkai gambar profil “Cincin Kail Emas”, berlaku permanen.',
        'Verwenden, um den Avatar Rahmen „Goldhaken-Ring“ zu erhalten. Dauerhaft.', '사용 시 프레임 「황금 낚싯바늘 고리」 획득. 영구 유효.',
        '使用後可獲得頭像框「金鉤漁環」，永久有效。', 'Используйте, чтобы получить рамку аватара «Кольцо золотого крючка». Навсегда.',
        'Використайте, щоб отримати рамку аватара «Кільце золотого гачка». Назавжди.', '使用するとアバターフレーム「金針の漁環」を獲得できます。永久有効。',
        "Usalo per ottenere la cornice avatar “Anello dell'Amo d'Oro”. Permanente.", 'Użyj, aby zdobyć ramkę awatara „Pierścień Złotego Haczyka”. Na stałe.',
        'Use para obter a moldura de avatar “Anel do Anzol Dourado”. Permanente.', 'Kullanarak “Altın Olta Halkası” avatar çerçevesini elde et. Kalıcı.',
        'ใช้เพื่อรับกรอบอวาตาร์ “วงแหวนเบ็ดทองคำ” ใช้ได้ถาวร']
SRC = ['钓鱼大师鱼币兑换获取', 'Obtained from the Fishing Master Fish Coin Exchange', 'Se obtiene en el Canje de pesca de Maestro Pescador',
       "Obtenu à l'Échange de pêche du Maître Pêcheur", 'Diperoleh dari Penukaran Koin Ikan Master Memancing', 'Aus dem Fischmünztausch des Angelmeisters',
       '낚시 마스터 물고기 코인 교환에서 획득', '釣魚大師魚幣兌換獲取', 'Можно получить в Обмене рыбных монет события «Мастер рыбалки»',
       'Можна отримати в Обміні рибних монет події «Майстер риболовлі»', '釣りマスターの魚コイン交換で獲得', 'Si ottiene con il Cambio monete pesce di Maestro Pescatore',
       'Z Wymiany rybich monet Mistrza Wędkarstwa', 'Obtido na Troca de moedas de peixe do Mestre Pescador', 'Balıkçılık Ustası Balık Parası Takasından elde edilir',
       'ได้รับจากการแลกเหรียญปลา ปรมาจารย์ตกปลา']
i = [i for i, l in enumerate(L) if l.startswith('TXT_PersonalizeAvatarFrameCfg_Name_10102\t')][0]
L.insert(i + 1, row('TXT_PersonalizeAvatarFrameCfg_Name_10103', NAME))
i = [i for i, l in enumerate(L) if l.startswith('TXT_Item_ObtainTips_80364|')][0]
L[i + 1:i + 1] = [row('TXT_Item_Name_80365', INAME), row('TXT_Item_Desc_80365', DESC),
                  row('TXT_Item_ObtainTips_80365|TXT_PersonalizeAvatarFrameCfg_SourceDesc_10103', SRC)]
wr(p, L)
print('ok')
