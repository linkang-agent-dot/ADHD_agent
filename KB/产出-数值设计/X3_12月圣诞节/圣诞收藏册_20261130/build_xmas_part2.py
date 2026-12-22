# -*- coding: utf-8 -*-
"""圣诞收藏册 第 2 批（11-30 用户拍板后）：
A. 圣诞册所有借黑五的 DK 换成圣诞新图（只改本册 1081003 自己的行）；
B. 整本大奖圣诞版：铭牌 PlayerTitle 334 + 道具 82062、家具 31001111「永冬王座」+ 道具 151111；Reward 827017 改指；
C. P3（用户 11-30 定：圣诞期黑五册不上）：商店组 163 的 1603/1602 黑五旧行限时到 12-06 结束（TC 723001），
   圣诞新行开 IsOn 并限时 12-08~01-04（TC 723002）；163 顶栏货币加圣诞鉴赏星，描述改通用。
用法: python -X utf8 build_xmas_part2.py <WT根> [--apply]
列一律按英文表头名定位；只改指定 ID 的行；新增行原样拼接。
"""
import sys, os
from pathlib import Path
WT = Path(sys.argv[1]); APPLY = "--apply" in sys.argv; TSV = WT / "gdconfig/tsv"
assert Path(os.popen(f'git -C "{WT}" rev-parse --show-toplevel').read().strip()) == WT

class T:
    def __init__(s, name, hdr=("Id", "ID")):
        s.p = TSV / f"{name}.tsv"; s.name = name
        s.raw = s.p.read_text(encoding="utf-8").split("\n")
        s.hi = next(i for i, l in enumerate(s.raw) if l.split("\t")[0] in hdr); s.h = s.raw[s.hi].split("\t"); s.n = 0
    def c(s, k):
        if isinstance(k, int): return k
        ix = [i for i, x in enumerate(s.h) if x == k]; assert len(ix) == 1, (s.name, k, ix); return ix[0]
    def find(s, rid):
        hits = [i for i, l in enumerate(s.raw) if i > s.hi and l.split("\t")[0] == str(rid)]; assert len(hits) == 1, (s.name, rid, hits); return hits[0]
    def set(s, rid, kv, expect=None):
        i = s.find(rid); cells = s.raw[i].split("\t"); cells += [""] * (len(s.h) - len(cells))
        for k, v in kv.items():
            if expect and k in expect: assert cells[s.c(k)] == expect[k], (s.name, rid, k, cells[s.c(k)])
            v = str(v); assert "\t" not in v and "\n" not in v; cells[s.c(k)] = v
        s.raw[i] = "\t".join(cells); s.n += 1
    def clone_after(s, src, anchor, kv):
        cells = s.raw[s.find(src)].split("\t"); cells += [""] * (len(s.h) - len(cells))
        for k, v in kv.items(): cells[s.c(k)] = str(v)
        assert not any(l.split("\t")[0] == cells[0] for l in s.raw[s.hi + 1:]), (s.name, cells[0])
        s.raw.insert(s.find(anchor) + 1, "\t".join(cells)); s.n += 1
    def append_end(s, line):
        e = len(s.raw) - 1
        while e > 0 and not s.raw[e].strip(): e -= 1
        s.raw.insert(e + 1, line); s.n += 1
    def write(s):
        if APPLY: s.p.write_text("\n".join(s.raw), encoding="utf-8", newline="\n")
        return s.n

rep = {}
CH = ["feast", "workshop", "fireside", "market", "winter", "hunt"]
# ---------- A. DK ----------
t = T("CardGallaryBook__CardGallaryBook")
t.set(1081003, {"DisplayKey": "DK_img_card_v2_xmas_emblem", "DisplayKey1": "DK_img_card_v2_xmas_emblem",
                "DisplayKey2": "DK_img_card_v2_xmas_header", "DisplayKey3": "DK_img_card_v2_xmas_cover",
                "Comment": "节日集卡册·圣夜永冬（圣诞 12-08~01-04；整本奖=圣夜鉴藏家铭牌334+永冬王座）"})
rep[t.name] = t.write()
t = T("CardGallaryGroup__CardGallaryGroup")
for k in range(6): t.set(11071023 + k, {"DisplayKey": f"DK_img_card_v2_theme_xmas_{CH[k]}"})
rep[t.name] = t.write()
t = T("CardGallary__CardGallary")
for g in range(6):
    for i in range(9): t.set(11233201 + g * 100 + i, {"DisplayKey": f"DK_img_card_v2_xmas_c{g + 1}_{i + 1}"})
rep[t.name] = t.write()
t = T("Item__Item")
for iid, dk in [(230021, "pack_xmas_t1"), (230022, "pack_xmas_t2"), (230025, "pack_xmas_t3"), (230026, "pack_xmas_t4"), (230024, "xmas_star_coin")]:
    t.set(iid, {"DK_Icon": f"DK_img_card_v2_{dk}"})
# ---------- B. 大奖道具 ----------
t.clone_after(82050, 230026, {"ID": 82062, "Name": "圣夜鉴藏家（铭牌）", 2: "道具-圣诞收藏册",
              "Desc": "使用后可永久解锁铭牌「圣夜鉴藏家」。集齐圣诞收藏册全部藏品的鉴藏荣誉。", "UseParameter": "334|-1",
              "ObtainTips": "圣诞收藏册集齐全册获取", "DK_Icon": "DK_icon_global_festivaltitle_xmas"})
t.clone_after(151110, 82062, {"ID": 151111, "Name": "永冬王座（家具）", 2: "节庆-圣诞收藏册",
              "Desc": "使用后可获得家具：永冬王座。霜银描蓝的王座，狮首镶嵌蓝宝石，只为集齐全部圣诞藏品的鉴藏家而设。", "UseParameter": "31001111",
              "ObtainTips": "圣诞收藏册集齐全册获取", "DK_Icon": "DK_icon_jiaju_frost_throne"})
rep[t.name] = t.write()
t = T("Pack__Pack")
for pid in range(2081101, 2081106): t.set(pid, {"Head": "DK_img_card_v2_pack_xmas_t3", "Icon": "DK_img_card_v2_pack_xmas_t3"} if t.raw[t.find(pid)].split("\t")[t.c("Head")] else {"Icon": "DK_img_card_v2_pack_xmas_t3"})
t.set(2081106, {"Icon": "DK_img_card_v2_xmas_emblem"})
rep[t.name] = t.write()
t = T("Pack__ChainPack"); t.set(922, {"Icon": "DK_img_card_v2_pack_xmas_t3"}); rep[t.name] = t.write()
t = T("ActvOnline__ActvOnline"); t.set(10072301, {"ActvImg": "DK_img_card_v2_xmas_cover"}); rep[t.name] = t.write()
t = T("PlayerTitle__PlayerTitle")
t.clone_after(330, 330, {"ID": 334, "Name": "圣夜鉴藏家", "DK_Icon": "DK_np_334", "ObtainDesc": "圣诞收藏册集齐全册获取",
                         "DK_SmallIcon": "DK_icon_global_festivaltitle_xmas"})
rep[t.name] = t.write()
t = T("FurnitureDecorate__FurnitureDecorate")
t.clone_after(31001110, 31001110, {"ID": 31001111, "Name": "永冬王座", "Desc": "霜银描蓝的王座，狮首镶嵌蓝宝石，只为集齐全部圣诞藏品的鉴藏家而设。",
                                   "DKPrefabs": "DK_Furniture_FrostThrone", "Icon": "DK_icon_jiaju_frost_throne", "SourceDesc": "圣诞收藏册集齐全册获取"})
rep[t.name] = t.write()
t = T("Reward__Reward")
for i in [k for k, l in enumerate(t.raw) if k > t.hi and l.split("\t")[1:2] == ["827017"]]:
    cells = t.raw[i].split("\t"); old = cells[t.c("ItemID")]
    new = {"82050": "82062", "151110": "151111"}[old]
    cells[t.c("ItemID")] = new
    cells[t.c("列2")] = "圣诞收藏册-集齐全册奖（铭牌 圣夜鉴藏家）" if new == "82062" else "圣诞收藏册-集齐全册奖（永冬王座）"
    t.raw[i] = "\t".join(cells); t.n += 1
rep[t.name] = t.write()
# ---------- C. P3 商店 ----------
t = T("TimeCycle__TimeCycle")
t.clone_after(1519, 1519, {"ID": 723001, 1: "商店-黑五节日藏品兑换1603/1602黑五旧商品显示窗：至2026/12/06 23:59:59 UTC（圣诞期黑五册不上，用户11-30定）",
                           "Attribution": 1, "StartTime": "2026-10-01 00:00:00", "Duration": "66d23h59m59s"})
t.clone_after(1519, 723001, {"ID": 723002, 1: "商店-圣诞收藏册1603/1602圣诞商品显示窗：2026/12/08 00:00 UTC 起28天至01/04 23:59:59（用户11-30定4周）",
                             "Attribution": 1, "StartTime": "2026-12-08 00:00:00", "Duration": "27d23h59m59s"})
rep[t.name] = t.write()
t = T("Shop__ShopItemCfg")
for rid in list(range(1603001, 1603008)) + list(range(1602001, 1602005)):
    t.set(rid, {"ShowType": 3, "ShowValue": 723001}, expect={"ShowType": "", "ShowValue": ""})
for rid in list(range(1603011, 1603018)) + list(range(1602011, 1602015)):
    t.set(rid, {"IsOn": 1, "ShowType": 3, "ShowValue": 723002}, expect={"IsOn": "0"})
    i = t.find(rid); cells = t.raw[i].split("\t"); cells[t.c("列1")] = cells[t.c("列1")].replace("（圣诞；P3待定先IsOn=0）", "（圣诞；TC723002限时12-08~01-04）"); t.raw[i] = "\t".join(cells)
rep[t.name] = t.write()
t = T("Shop__ShopGroupCfg")
t.set(163, {"TopResource": "230024|230015|1002", "ShopDesc": "用鉴赏星和钻石兑换节日鉴藏宝箱；持鉴赏证解锁专享5折与红色宝箱。"}, expect={"TopResource": "230015|1002"})
rep[t.name] = t.write()

# ---------- 文本 ----------
t = T("i18n/Text__Text", hdr=("键值",))
NF = 28
L = lambda keys, langs: "\t".join([keys, "AI", ""] + langs + [""] * (NF - 3 - 16))
OBT = ["圣诞收藏册集齐全册获取","Obtained by completing the Christmas Collection","Se obtiene al completar la Colección navideña","Obtenu en complétant la Collection de Noël","Didapat dengan melengkapi Koleksi Natal","Erhältlich durch Abschluss der Weihnachtssammlung","크리스마스 수집첩 완성 시 획득","聖誕收藏冊集齊全冊獲取","Получено за полную рождественскую коллекцию","Отримано за повну різдвяну колекцію","クリスマス収集帳をコンプリートで入手","Ottenuto completando la Collezione di Natale","Zdobywane za ukończenie Świątecznej kolekcji","Obtido ao completar a Coleção de Natal","Noel Koleksiyonunu tamamlayınca elde edilir","ได้รับเมื่อสะสมคอลเลกชันคริสต์มาสครบ"]
TITLE = ["圣夜鉴藏家","Holy Night Connoisseur","Conocedor de la Noche Sagrada","Connaisseur de la Nuit sacrée","Penilai Malam Suci","Kenner der Heiligen Nacht","성야 감정가","聖夜鑑藏家","Ценитель Святой ночи","Поціновувач Святої ночі","聖夜の鑑蔵家","Intenditore della Notte Santa","Koneser Świętej Nocy","Apreciador da Noite Santa","Kutsal Gece Uzmanı","ผู้เชี่ยวชาญราตรีศักดิ์สิทธิ์"]
TITLE_ITEM = [f"{x}（铭牌）" if k == 0 else (f"{x}（銘牌）" if k == 7 else f"{x} (" + ["","Nameplate","Placa","Plaque","Papan Nama","Namensschild","명판","","Табличка","Табличка","ネームプレート","Targhetta","Tabliczka","Placa","İsim Plakası","ป้ายชื่อ"][k] + ")") for k, x in enumerate(TITLE)]
TITLE_ITEM[6] = "성야 감정가 (명판)"; TITLE_ITEM[10] = "聖夜の鑑蔵家（ネームプレート）"
TITLE_DESC = ["使用后可永久解锁铭牌「圣夜鉴藏家」。集齐圣诞收藏册全部藏品的鉴藏荣誉。","Use to permanently unlock the “Holy Night Connoisseur” nameplate. An honor for completing every item in the Christmas Collection.","Úsalo para desbloquear permanentemente la placa «Conocedor de la Noche Sagrada». Un honor por completar toda la Colección navideña.","Utilisez-le pour débloquer définitivement la plaque « Connaisseur de la Nuit sacrée ». Un honneur pour avoir complété toute la Collection de Noël.","Gunakan untuk membuka papan nama “Penilai Malam Suci” secara permanen. Kehormatan karena melengkapi seluruh Koleksi Natal.","Schaltet das Namensschild „Kenner der Heiligen Nacht“ dauerhaft frei. Eine Ehre für den Abschluss der gesamten Weihnachtssammlung.","사용 시 명판 「성야 감정가」를 영구 해금합니다. 크리스마스 수집첩을 모두 완성한 영예입니다.","使用後可永久解鎖銘牌「聖夜鑑藏家」。集齊聖誕收藏冊全部藏品的鑑藏榮譽。","Навсегда открывает табличку «Ценитель Святой ночи». Награда за полную рождественскую коллекцию.","Назавжди відкриває табличку «Поціновувач Святої ночі». Нагорода за повну різдвяну колекцію.","使用するとネームプレート「聖夜の鑑蔵家」を永久解放。クリスマス収集帳をコンプリートした証。","Usalo per sbloccare per sempre la targhetta «Intenditore della Notte Santa». Un onore per aver completato la Collezione di Natale.","Użyj, aby na stałe odblokować tabliczkę „Koneser Świętej Nocy”. Wyróżnienie za ukończenie Świątecznej kolekcji.","Use para desbloquear permanentemente a placa “Apreciador da Noite Santa”. Uma honra por completar toda a Coleção de Natal.","Kullanınca “Kutsal Gece Uzmanı” isim plakası kalıcı olarak açılır. Noel Koleksiyonunu tamamlamanın onuru.","ใช้เพื่อปลดล็อกป้ายชื่อ “ผู้เชี่ยวชาญราตรีศักดิ์สิทธิ์” ถาวร เกียรติยศของผู้สะสมคอลเลกชันคริสต์มาสครบ"]
THRONE = ["永冬王座","Eternal Winter Throne","Trono del Invierno Eterno","Trône de l'Hiver éternel","Takhta Musim Dingin Abadi","Thron des Ewigen Winters","영원한 겨울의 왕좌","永冬王座","Трон Вечной зимы","Трон Вічної зими","永冬の玉座","Trono dell'Inverno Eterno","Tron Wiecznej Zimy","Trono do Inverno Eterno","Ebedi Kış Tahtı","บัลลังก์ฤดูหนาวนิรันดร์"]
THRONE_ITEM = [THRONE[0] + "（家具）", THRONE[1] + " (Furnishing)", THRONE[2] + " (Mueble)", THRONE[3] + " (Meuble)", THRONE[4] + " (Perabot)", THRONE[5] + " (Möbel)", THRONE[6] + " (가구)", THRONE[7] + "（家具）", THRONE[8] + " (мебель)", THRONE[9] + " (меблі)", THRONE[10] + "（家具）", THRONE[11] + " (Arredo)", THRONE[12] + " (Mebel)", THRONE[13] + " (Mobília)", THRONE[14] + " (Mobilya)", THRONE[15] + " (เฟอร์นิเจอร์)"]
THRONE_DESC = ["霜银描蓝的王座，狮首镶嵌蓝宝石，只为集齐全部圣诞藏品的鉴藏家而设。","A frost-silver throne traced in blue, its lion head set with sapphires - made only for collectors who complete every Christmas treasure.","Un trono de plata escarchada con detalles azules y cabeza de león con zafiros, solo para quienes completan todos los tesoros navideños.","Un trône d'argent givré rehaussé de bleu, tête de lion sertie de saphirs, réservé à qui réunit tous les trésors de Noël.","Takhta perak beku berhias biru, kepala singa bertatah safir, hanya untuk kolektor yang melengkapi semua harta Natal.","Ein frostsilberner Thron mit blauen Akzenten und saphirbesetztem Löwenkopf - nur für Sammler aller Weihnachtsschätze.","푸른 장식의 서리 은빛 왕좌, 사자 머리에 사파이어가 박혀 있다. 크리스마스 진품을 모두 모은 감정가만을 위한 것.","霜銀描藍的王座，獅首鑲嵌藍寶石，只為集齊全部聖誕藏品的鑑藏家而設。","Трон из морозного серебра с синей росписью и львиной головой в сапфирах — только для собравших все рождественские сокровища.","Трон із морозного срібла з синім розписом і левовою головою в сапфірах — лише для тих, хто зібрав усі різдвяні скарби.","青を描いた霜銀の玉座。獅子の頭にサファイアが輝く、クリスマスの秘宝をすべて集めた鑑蔵家のためだけの品。","Un trono d'argento brinato decorato di blu, con testa di leone tempestata di zaffiri, solo per chi completa tutti i tesori di Natale.","Tron ze szronionego srebra zdobiony błękitem, z lwią głową wysadzaną szafirami — tylko dla kolekcjonerów wszystkich świątecznych skarbów.","Um trono de prata gelada com detalhes azuis e cabeça de leão com safiras, só para quem completa todos os tesouros de Natal.","Mavi işlemeli buzlu gümüş bir taht, safir işli aslan başıyla; yalnızca tüm Noel hazinelerini toplayanlar için.","บัลลังก์เงินน้ำค้างแข็งลายฟ้า หัวสิงโตฝังไพลิน สร้างเพื่อผู้สะสมสมบัติคริสต์มาสครบทุกชิ้นเท่านั้น"]
THRONE_ITEM_DESC = ["使用后可获得家具：永冬王座。" + THRONE_DESC[0]] + [p + " " + d for p, d in zip(["Use to obtain the furnishing: Eternal Winter Throne.","Úsalo para obtener el mueble: Trono del Invierno Eterno.","Utilisez-le pour obtenir le meuble : Trône de l'Hiver éternel.","Gunakan untuk mendapatkan perabot: Takhta Musim Dingin Abadi.","Verwenden, um das Möbel zu erhalten: Thron des Ewigen Winters.","사용 시 가구 획득: 영원한 겨울의 왕좌.","使用後可獲得家具：永冬王座。","Используйте, чтобы получить мебель: Трон Вечной зимы.","Використайте, щоб отримати меблі: Трон Вічної зими.","使用すると家具「永冬の玉座」を獲得。","Usalo per ottenere l'arredo: Trono dell'Inverno Eterno.","Użyj, aby otrzymać mebel: Tron Wiecznej Zimy.","Use para obter a mobília: Trono do Inverno Eterno.","Kullanınca mobilya kazanılır: Ebedi Kış Tahtı.","ใช้เพื่อรับเฟอร์นิเจอร์: บัลลังก์ฤดูหนาวนิรันดร์"], THRONE_DESC[1:])]
THRONE_ITEM_DESC[6] = "使用後可獲得家具：永冬王座。" + THRONE_DESC[7]
SHOPDESC = ["用鉴赏星和钻石兑换节日鉴藏宝箱；持鉴赏证解锁专享5折与红色宝箱。","Exchange Connoisseur Stars and Diamonds for festival chests. Pass holders unlock 50% off deals and Red Chests.","Canjea Estrellas del Conocedor y diamantes por cofres festivos. Con el Pase desbloqueas ofertas al 50 % y Cofres Rojos.","Échangez Étoiles du Connaisseur et diamants contre des coffres festifs. Le Pass débloque -50 % et les Coffres Rouges.","Tukar Bintang Penilai dan berlian dengan peti festival. Pemegang Kartu membuka diskon 50% dan Peti Merah.","Tausche Kennersterne und Diamanten gegen Festtruhen. Passinhaber erhalten 50 % Rabatt und Rote Truhen.","감상가의 별과 다이아로 축제 상자를 교환하세요. 증서 보유 시 50% 할인과 빨강 상자가 해금됩니다.","用鑑賞星和鑽石兌換節日鑑藏寶箱；持鑑賞證解鎖專享5折與紅色寶箱。","Обменивайте звёзды Ценителя и алмазы на праздничные сундуки. С пропуском — скидка 50% и красные сундуки.","Обмінюйте зірки Поціновувача й діаманти на святкові скрині. З перепусткою — знижка 50% і червоні скрині.","目利きの星とダイヤで祭りの宝箱と交換。証を持つと50%オフと赤宝箱が解放。","Scambia Stelle dell'Intenditore e diamanti con scrigni festivi. Con il Pass sblocchi sconti del 50% e Scrigni Rossi.","Wymieniaj Gwiazdy Konesera i diamenty na świąteczne skrzynie. Posiadacze przepustki mają -50% i Czerwone Skrzynie.","Troque Estrelas do Apreciador e diamantes por baús festivos. Com o Passe, desbloqueie 50% de desconto e Baús Vermelhos.","Meraklı Yıldızları ve elmaslarla bayram sandıkları al. Kart sahipleri %50 indirim ve Kırmızı Sandıklara erişir.","แลกดาวผู้ชื่นชมและเพชรเป็นหีบเทศกาล ผู้ถือบัตรปลดล็อกส่วนลด 50% และหีบแดง"]
for v in [OBT, TITLE, TITLE_ITEM, TITLE_DESC, THRONE, THRONE_ITEM, THRONE_DESC, THRONE_ITEM_DESC, SHOPDESC]: assert len(v) == 16, v[0]
sub = next(l for l in t.raw if l.split("\t")[0] == "TXT_Item_Subtitle_82050").split("\t")
existing = {k for l in t.raw for k in l.split("\t")[0].split("|")}
for keys, langs in [("TXT_FurnitureDecorate_SourceDesc_31001111|TXT_Item_ObtainTips_151111|TXT_Item_ObtainTips_82062|TXT_PlayerTitle_ObtainDesc_334", OBT),
                    ("TXT_PlayerTitle_Name_334", TITLE), ("TXT_Item_Name_82062", TITLE_ITEM), ("TXT_Item_Desc_82062", TITLE_DESC),
                    ("TXT_Item_Subtitle_82062", sub[3:19]), ("TXT_FurnitureDecorate_Name_31001111", THRONE),
                    ("TXT_FurnitureDecorate_Desc_31001111", THRONE_DESC), ("TXT_Item_Name_151111", THRONE_ITEM), ("TXT_Item_Desc_151111", THRONE_ITEM_DESC)]:
    for k in keys.split("|"): assert k not in existing, k
    t.append_end(L(keys, list(langs)))
i = next(k for k, l in enumerate(t.raw) if l.split("\t")[0] == "TXT_ShopGroupCfg_ShopDesc_163")
cells = t.raw[i].split("\t"); cells[3:19] = SHOPDESC; t.raw[i] = "\t".join(cells); t.n += 1
rep[t.name] = t.write()
print(rep, "APPLIED" if APPLY else "DRY-RUN")
