# -*- coding: utf-8 -*-
"""限时抢购 W1/W3 九档按投放内容命名（18 个 TXT_Pack_Name_*，16 语）。

命名构造沿用现成范例 TXT_Pack_Name_211143「航海罗盘礼包 / Navigator's Compass Pack」：
  = 道具名 + 「礼包」(小档) / 「豪礼」(同货币的 $99.99 大档，避免同名)
术语全部抄自道具名 i18n（TXT_Item_Name_1057/1022/7002/1226/52003/11004），
「礼包」「豪礼」各语言译法抄自 211143 与 TXT_Pack_Name_19018(雷娜豪礼)。
"""
import io, sys

R = sys.argv[1]
P = R + "/tsv/i18n/Text__Text.tsv"

# 16 语顺序: cn en sp fr id de kr zh ru ua jp it pl po tr th
NAMES = {
 # ---- 小档：道具名 + 礼包 ----
 "SPEED": ["通用加速礼包","Universal Speedup Pack","Paquete de Aceleración Universal","Pack d'Accélération Universelle",
           "Paket Akselerasi Umum","Universelles Beschleunigungspaket","범용 가속 패키지","通用加速禮包",
           "Набор универсальных ускорений","Набір універсальних прискорень","汎用加速パック",
           "Pacchetto Accelerazione Universale","Pakiet Przyspieszeń Ogólnych","Pacote de Aceleração Universal",
           "Evrensel Hızlandırma Paketi","แพ็คเร่งความเร็วทั่วไป"],
 "KEY_S": ["庆典钥匙礼包","Celebration Key Pack","Paquete de Llaves de Celebración","Pack de Clés de Célébration",
           "Paket Kunci Perayaan","Festschlüssel-Paket","축제의 열쇠 패키지","慶典鑰匙禮包",
           "Набор ключей праздника","Набір ключів свята","祝祭の鍵パック",
           "Pacchetto Chiavi della Festa","Pakiet Kluczy Święta","Pacote de Chaves da Celebração",
           "Kutlama Anahtarı Paketi","แพ็คกุญแจงานฉลอง"],
 "COMP_S":["航海罗盘礼包","Navigator's Compass Pack","Paquete de Brújulas de Navegación","Pack de Boussoles de Navigation",
           "Paket Kompas Navigasi","Navigationskompass-Paket","항해 나침반 패키지","航海羅盤禮包",
           "Набор морских компасов","Набір морських компасів","航海の羅針盤パック",
           "Pacchetto Bussole del Navigatore","Pakiet Kompasów Nawigatora","Pacote de Bússolas Náuticas",
           "Denizcinin Pusulası Paketi","แพ็คเข็มทิศนักเดินเรือ"],
 "ROSE_S":["永生玫瑰礼包","Eternal Rose Pack","Paquete de Rosas Eternas","Pack de Roses Éternelles",
           "Paket Mawar Abadi","Ewige-Rose-Paket","영원한 장미 패키지","永生玫瑰禮包",
           "Набор вечных роз","Набір вічних роз","永遠の薔薇パック",
           "Pacchetto Rose Eterne","Pakiet Wiecznych Róż","Pacote de Rosas Eternas",
           "Ebedi Gül Paketi","แพ็คกุหลาบนิรันดร์"],
 "WINE_S":["异国美酒礼包","Exotic Wine Pack","Paquete de Vinos Exóticos","Pack de Vins Exotiques",
           "Paket Anggur Eksotis","Exotischer-Wein-Paket","이국의 술 패키지","異國美酒禮包",
           "Набор экзотических вин","Набір екзотичних вин","異国の美酒パック",
           "Pacchetto Vini Esotici","Pakiet Egzotycznych Win","Pacote de Vinhos Exóticos",
           "Egzotik Şarap Paketi","แพ็คไวน์ต่างแดน"],
 "TOKEN_S":["传奇信物礼包","Legendary Token Pack","Paquete de Tokens Legendarios","Pack de Jetons Légendaires",
           "Paket Jimat Legenda","Legendäre-Token-Paket","전설 증표 패키지","傳奇信物禮包",
           "Набор легендарных токенов","Набір легендарних токенів","レジェンダリートークンパック",
           "Pacchetto Token Leggendari","Pakiet Legendarnych Żetonów","Pacote de Símbolos Lendários",
           "Efsanevi Nişane Paketi","แพ็คโทเคนตำนาน"],
 # ---- 大档($99.99)：道具名 + 豪礼 ----
 "KEY_L": ["庆典钥匙豪礼","Celebration Key Luxury Pack","Paquete de Lujo de Llaves de Celebración","Pack de Luxe de Clés de Célébration",
           "Hadiah Besar Kunci Perayaan","Festschlüssel-Luxuspaket","축제의 열쇠 호화 선물","慶典鑰匙豪禮",
           "Пакет роскоши ключей праздника","Пакет розкоші ключів свята","祝祭の鍵豪華パック",
           "Pacchetto Lusso Chiavi della Festa","Luksusowy Pakiet Kluczy Święta","Pacote Luxo de Chaves da Celebração",
           "Kutlama Anahtarı Lüks Paketi","ชุดสุดหรูกุญแจงานฉลอง"],
 "ROSE_L":["永生玫瑰豪礼","Eternal Rose Luxury Pack","Paquete de Lujo de Rosas Eternas","Pack de Luxe de Roses Éternelles",
           "Hadiah Besar Mawar Abadi","Ewige-Rose-Luxuspaket","영원한 장미 호화 선물","永生玫瑰豪禮",
           "Пакет роскоши вечных роз","Пакет розкоші вічних роз","永遠の薔薇豪華パック",
           "Pacchetto Lusso Rose Eterne","Luksusowy Pakiet Wiecznych Róż","Pacote Luxo de Rosas Eternas",
           "Ebedi Gül Lüks Paketi","ชุดสุดหรูกุหลาบนิรันดร์"],
 "COMP_L":["航海罗盘豪礼","Navigator's Compass Luxury Pack","Paquete de Lujo de Brújulas de Navegación","Pack de Luxe de Boussoles de Navigation",
           "Hadiah Besar Kompas Navigasi","Navigationskompass-Luxuspaket","항해 나침반 호화 선물","航海羅盤豪禮",
           "Пакет роскоши морских компасов","Пакет розкоші морських компасів","航海の羅針盤豪華パック",
           "Pacchetto Lusso Bussole del Navigatore","Luksusowy Pakiet Kompasów Nawigatora","Pacote Luxo de Bússolas Náuticas",
           "Denizcinin Pusulası Lüks Paketi","ชุดสุดหรูเข็มทิศนักเดินเรือ"],
}
# Pack -> 命名key（W1 / W3 各九档）
MAP = {
 # W1
 "211126":"SPEED", "211130":"KEY_S", "211131":"COMP_S", "211151":"ROSE_S", "211152":"WINE_S",
 "211132":"TOKEN_S","211133":"KEY_L", "211153":"ROSE_L", "211143":"COMP_L",
 # W3
 "211134":"SPEED", "211138":"KEY_S", "211139":"COMP_S", "211148":"ROSE_S", "211149":"WINE_S",
 "211140":"TOKEN_S","211141":"KEY_L", "211150":"ROSE_L", "211144":"COMP_L",
}
for k, v in NAMES.items():
    assert len(v) == 16, "%s 语言数 %d != 16" % (k, len(v))

lines = io.open(P, "r", encoding="utf-8", newline="").read().split("\n")
tplrow = None
edited = set()
# ① 改已存在的 key
for i, ln in enumerate(lines):
    if not ln:
        continue
    c = ln.split("\t")
    keys = [x.strip() for x in c[0].split("|")]
    hit = [k for k in keys if k.startswith("TXT_Pack_Name_") and k[len("TXT_Pack_Name_"):] in MAP]
    if not hit:
        continue
    if len(keys) > 1:
        print("  ⚠ 跳过多键行(需人工): %s" % c[0][:70]); continue
    pid = hit[0][len("TXT_Pack_Name_"):]
    if tplrow is None:
        tplrow = list(c)
    vals = NAMES[MAP[pid]]
    for j, v in enumerate(vals):
        if 3 + j < len(c):
            c[3 + j] = v
    lines[i] = "\t".join(c)
    edited.add(pid)
    print("  [改] %-8s -> %s" % (pid, vals[0]))
# ② 新建缺失的 key
assert tplrow is not None, "没找到模板行"
miss = [p for p in MAP if p not in edited]
add = []
for pid in sorted(miss):
    r = list(tplrow)
    r[0] = "TXT_Pack_Name_" + pid
    if len(r) > 1: r[1] = "AI"
    if len(r) > 2: r[2] = ""
    vals = NAMES[MAP[pid]]
    for j, v in enumerate(vals):
        if 3 + j < len(r): r[3 + j] = v
    add.append("\t".join(r))
    print("  [新] %-8s -> %s" % (pid, vals[0]))
while lines and lines[-1] == "":
    lines.pop()
lines += add + [""]
io.open(P, "w", encoding="utf-8", newline="").write("\n".join(lines))
print("  改 %d 个 / 新建 %d 个 / 合计 %d" % (len(edited), len(add), len(MAP)))
