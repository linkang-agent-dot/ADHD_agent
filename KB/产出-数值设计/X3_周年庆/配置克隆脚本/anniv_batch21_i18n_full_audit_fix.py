# -*- coding: utf-8 -*-
r"""周年庆 块A 批次21：全节日 i18n 全量体检后的补齐（11 处）

用户 2026-08-25：「皮肤本地化我看还是有问题的，你拉拉全部节日的本地化过一下」

## 体检方法（不靠回忆，逐表反查）
把周年节日引用到的每个中文源列出来 → 按 `TXT_<表>_<列>_<ID>` 反查 i18n 表 →
分两类问题：**key 完全缺失** / **key 存在但有语言为空**。
⚠️ 查重必须按 `|` 拆开逐 key 查（同中文的 key 会被打包进一行）。

## 抓到的 11 处
### ❌ key 完全缺失（7）
| key | 中文 | 漏的原因 |
|---|---|---|
| `TXT_HeroSkin_Name_104302` | 鎏金纪年·凌霜 | 皮肤是别人配的，i18n 没跟上 |
| `TXT_HeroSkin_Name_104303` | 鎏金纪年·凌霜·至尊 | 同上 |
| `TXT_HeroSkin_Name_101402` | 盛宴礼服·柳柳·至尊 | 同上（101401 传说款**有**，至尊款漏了） |
| `TXT_Item_Name_180085` / `_Desc_180085` | 星海私宴（纪念卡） | 赛米拉卡建了但没补 i18n |
| `TXT_ActvOnline_ActvName_108202` / `_108203` | 周年星光集结 | **我 batch15 建特殊BP 时漏了** |

### ⚠️ key 存在但只有 cn/en（4）
`TXT_Item_Desc_1226` / `1227` / `1228` / `1229` —— 周年四货币的**描述**其余 14 语全空。
**我 batch13 只补了名字没补描述。**

## 命名格式实查
`TXT_HeroSkin_Name_<id>` 已由 101401 佐证（`en=Feast Gown - Willow`），格式无误 ⇒ 那三个是真缺不是我查错。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
P = os.path.join(REPO, "tsv", "i18n", "Text__Text.tsv")
LANGS = ["cn", "en", "sp", "fr", "id", "de", "kr", "zh", "ru", "ua", "jp", "it", "pl", "po", "tr", "th"]

SUP = " · 至尊"   # 至尊后缀（中文用「·至尊」，拉丁用 " Supreme"）
SKIN = {
    "104302": dict(cn="鎏金纪年·凌霜", en="Gilded Chronicle - Frost", sp="Crónica Dorada - Frost",
                   fr="Chronique Dorée - Frost", id="Kronik Emas - Frost", de="Güldene Chronik - Frost",
                   kr="유금 연대기 - 링슈앙", zh="鎏金紀年·凌霜", ru="Златая хроника - Фрост",
                   ua="Злата хроніка - Фрост", jp="鎏金紀年・凌霜", it="Cronaca Dorata - Frost",
                   pl="Złocista Kronika - Frost", po="Crônica Dourada - Frost",
                   tr="Yaldızlı Vakayiname - Frost", th="บันทึกทองคำ - ฟรอสต์"),
    "101402": dict(cn="盛宴礼服·柳柳·至尊", en="Feast Gown - Willow (Supreme)",
                   sp="Vestido de Gala - Willow (Supremo)", fr="Robe de Gala - Willow (Suprême)",
                   id="Gaun Pesta - Willow (Tertinggi)", de="Galakleid - Willow (Supreme)",
                   kr="향연 드레스 - 리우리우 (至尊)", zh="盛宴禮服·柳柳·至尊",
                   ru="Торжественное платье - Уиллоу (Высшее)",
                   ua="Урочиста сукня - Віллоу (Вища)", jp="盛宴礼服・柳柳・至尊",
                   it="Abito di Gala - Willow (Supremo)", pl="Suknia Balowa - Willow (Najwyższa)",
                   po="Vestido de Gala - Willow (Supremo)", tr="Gala Elbisesi - Willow (Yüce)",
                   th="ชุดงานเลี้ยง - วิลโลว์ (สูงสุด)"),
}
SKIN["104303"] = {k: (v + ("·至尊" if k in ("cn", "zh") else
                          ("・至尊" if k == "jp" else
                           (" (至尊)" if k == "kr" else " (Supreme)"))))
                  for k, v in SKIN["104302"].items()}

CARD85_NAME = dict(cn="星海私宴（纪念卡）", en="Starlit Private Feast (Memory Card)",
    sp="Banquete Privado Estelar (Carta)", fr="Festin Privé Étoilé (Carte)",
    id="Pesta Pribadi Bintang (Kartu)", de="Sternenmeer-Privatbankett (Erinnerungskarte)",
    kr="성해 만찬 (기념 카드)", zh="星海私宴（紀念卡）",
    ru="Звёздный частный пир (памятная карта)", ua="Зоряний приватний бенкет (картка)",
    jp="星海の私宴（記念カード）", it="Banchetto Privato Stellare (Carta)",
    pl="Gwiezdna Prywatna Uczta (Karta)", po="Banquete Privado Estelar (Carta)",
    tr="Yıldız Denizi Özel Ziyafeti (Kart)", th="งานเลี้ยงส่วนตัวทะเลดาว (การ์ด)")
CARD85_DESC = dict(cn="庆功宴散场后，她把只属于你的航海故事留在星海与灯火之间。",
    en="After the gala emptied out, she left a voyage tale meant only for you, between the starlit sea and the lamplight.",
    sp="Tras el final del banquete, dejó una historia de navegación solo para ti, entre el mar estrellado y las luces.",
    fr="Après le banquet, elle a laissé un récit de voyage rien que pour toi, entre la mer étoilée et les lumières.",
    id="Setelah pesta berakhir, dia meninggalkan kisah pelayaran hanya untukmu, di antara laut berbintang dan cahaya lampu.",
    de="Nach dem Bankett hinterließ sie eine Seefahrergeschichte nur für dich, zwischen Sternenmeer und Lichterschein.",
    kr="축하연이 끝난 뒤, 그녀는 오직 당신만을 위한 항해 이야기를 별바다와 등불 사이에 남겼다.",
    zh="慶功宴散場後，她把只屬於你的航海故事留在星海與燈火之間。",
    ru="После банкета она оставила рассказ о плавании только для тебя — между звёздным морем и огнями.",
    ua="Після бенкету вона залишила оповідь про плавання лише для тебе — між зоряним морем і вогнями.",
    jp="祝宴が散じた後、彼女は君だけの航海の物語を星海と灯火の間に残した。",
    it="Dopo il banchetto, ha lasciato un racconto di viaggio solo per te, tra il mare stellato e le luci.",
    pl="Po uczcie zostawiła opowieść o rejsie tylko dla ciebie, między gwiezdnym morzem a światłami.",
    po="Após o banquete, ela deixou uma história de navegação só para você, entre o mar estelar e as luzes.",
    tr="Ziyafet dağıldıktan sonra, yıldız denizi ile ışıklar arasında sadece sana ait bir yolculuk hikâyesi bıraktı.",
    th="หลังงานเลี้ยงเลิกรา เธอฝากเรื่องราวการเดินเรือที่เป็นของคุณเท่านั้น ไว้ระหว่างทะเลดาวและแสงไฟ")

STAR_RALLY = dict(cn="周年星光集结", en="Anniversary Starlight Rally",
    sp="Reunión Estelar del Aniversario", fr="Ralliement Stellaire d'anniversaire",
    id="Kumpul Bintang Anniversary", de="Jubiläums-Sternenversammlung",
    kr="주년 성광 집결", zh="週年星光集結", ru="Юбилейный звёздный сбор",
    ua="Ювілейний зоряний збір", jp="周年スターライト集結",
    it="Raduno Stellare dell'Anniversario", pl="Jubileuszowy Zbiór Gwiazd",
    po="Reunião Estelar do Aniversário", tr="Yıl Dönümü Yıldız Toplanması",
    th="การรวมพลแสงดาวครบรอบ")

# 四货币描述（中文取自表内现值，其余补齐）
CUR_DESC = {
 "1226": dict(cn="周年庆典的钥匙，可用于开启周年福箱。",
   en="A key to the Anniversary celebration, used to open Anniversary Fortune Boxes.",
   sp="Llave de la celebración del Aniversario, sirve para abrir Cajas de la Fortuna.",
   fr="Clé de la fête d'anniversaire, sert à ouvrir les Coffres de la Fortune.",
   id="Kunci perayaan Anniversary, dipakai membuka Kotak Keberuntungan.",
   de="Schlüssel zur Jubiläumsfeier, öffnet Jubiläums-Glücksboxen.",
   kr="주년 축제의 열쇠. 주년 행운 상자를 열 수 있습니다.",
   zh="週年慶典的鑰匙，可用於開啟週年福箱。",
   ru="Ключ юбилейного праздника — открывает Юбилейные сундуки удачи.",
   ua="Ключ ювілейного свята — відкриває Ювілейні скрині удачі.",
   jp="周年祝祭の鍵。周年フォーチュンボックスを開けられる。",
   it="Chiave della festa dell'Anniversario, apre le Casse della Fortuna.",
   pl="Klucz jubileuszowego święta — otwiera Jubileuszowe Skrzynie Szczęścia.",
   po="Chave da celebração do Aniversário, abre Caixas da Sorte.",
   tr="Yıl dönümü kutlamasının anahtarı; Şans Sandıklarını açar.",
   th="กุญแจงานฉลองครบรอบ ใช้เปิดกล่องโชคลาภครบรอบ"),
 "1227": dict(cn="周年纪念勋章，可在珍宝集市兑换奖励。",
   en="An Anniversary medal, exchangeable for rewards at the Treasure Market.",
   sp="Medalla del Aniversario, canjeable por recompensas en el Mercado del Tesoro.",
   fr="Médaille d'anniversaire, échangeable contre des récompenses au Marché du Trésor.",
   id="Medali Anniversary, bisa ditukar hadiah di Pasar Harta.",
   de="Jubiläumsmedaille, im Schatzmarkt gegen Belohnungen tauschbar.",
   kr="주년 기념 훈장. 보물 시장에서 보상으로 교환할 수 있습니다.",
   zh="週年紀念勳章，可在珍寶集市兌換獎勵。",
   ru="Юбилейная медаль — обменивается на награды в Рынке сокровищ.",
   ua="Ювілейна медаль — обмінюється на нагороди в Ринку скарбів.",
   jp="周年記念勲章。宝market で報酬と交換できる。",
   it="Medaglia dell'Anniversario, scambiabile con premi al Mercato del Tesoro.",
   pl="Jubileuszowy medal — wymienny na nagrody na Rynku Skarbów.",
   po="Medalha do Aniversário, trocável por recompensas no Mercado do Tesouro.",
   tr="Yıl dönümü madalyası; Hazine Pazarı'nda ödüllerle değiştirilir.",
   th="เหรียญที่ระลึกครบรอบ แลกรางวัลได้ที่ตลาดสมบัติ"),
 "1228": dict(cn="周年寻宝券，可用于参与周年寻宝。",
   en="An Anniversary hunt ticket, used to join the Anniversary treasure hunt.",
   sp="Boleto de búsqueda del Aniversario, para participar en la búsqueda del tesoro.",
   fr="Ticket de chasse d'anniversaire, pour participer à la chasse au trésor.",
   id="Tiket pencarian Anniversary, untuk ikut pencarian harta.",
   de="Jubiläums-Jagdticket zur Teilnahme an der Schatzsuche.",
   kr="주년 보물찾기 티켓. 주년 보물찾기에 참여할 수 있습니다.",
   zh="週年尋寶券，可用於參與週年尋寶。",
   ru="Юбилейный билет для участия в поиске сокровищ.",
   ua="Ювілейний білет для участі в пошуку скарбів.",
   jp="周年トレジャーチケット。周年宝探しに参加できる。",
   it="Biglietto della caccia dell'Anniversario, per partecipare alla caccia al tesoro.",
   pl="Jubileuszowy bilet — udział w poszukiwaniu skarbów.",
   po="Bilhete de caça do Aniversário, para participar da caça ao tesouro.",
   tr="Yıl dönümü avı bileti; hazine avına katılmak için.",
   th="ตั๋วล่าสมบัติครบรอบ ใช้เข้าร่วมล่าสมบัติครบรอบ"),
 "1229": dict(cn="周年邀请函，可用于参与庆功宴。",
   en="An Anniversary invitation, used to attend the celebration banquet.",
   sp="Invitación del Aniversario, para asistir al banquete de celebración.",
   fr="Invitation d'anniversaire, pour assister au banquet de célébration.",
   id="Undangan Anniversary, untuk menghadiri pesta perayaan.",
   de="Jubiläumseinladung für das Festbankett.",
   kr="주년 초대장. 축하 만찬에 참석할 수 있습니다.",
   zh="週年邀請函，可用於參與慶功宴。",
   ru="Юбилейное приглашение на праздничный банкет.",
   ua="Ювілейне запрошення на святковий бенкет.",
   jp="周年招待状。祝勝の宴に参加できる。",
   it="Invito dell'Anniversario, per partecipare al banchetto.",
   pl="Jubileuszowe zaproszenie na bankiet.",
   po="Convite do Aniversário, para participar do banquete.",
   tr="Yıl dönümü daveti; kutlama ziyafetine katılmak için.",
   th="บัตรเชิญครบรอบ ใช้เข้าร่วมงานเลี้ยงฉลอง"),
}

ADD = []          # (key, texts)  新建
FILL = []         # (key, texts)  已存在但补空语言
for sid, t in SKIN.items():
    ADD.append(("TXT_HeroSkin_Name_%s" % sid, t))
ADD.append(("TXT_Item_Name_180085", CARD85_NAME))
ADD.append(("TXT_Item_Desc_180085", CARD85_DESC))
for aid in ("108202", "108203"):
    ADD.append(("TXT_ActvOnline_ActvName_%s" % aid, STAR_RALLY))
for iid, t in CUR_DESC.items():
    FILL.append(("TXT_Item_Desc_%s" % iid, t))


def main():
    lines = io.open(P, "r", encoding="utf-8", newline="").read().split("\n")
    width = len(lines[0].split("\t"))
    idx = {}
    for i, l in enumerate(lines):
        f = l.split("\t")
        if f and f[0]:
            for k in f[0].split("|"):
                k = k.strip()
                if k:
                    idx[k] = i

    filled = 0
    for key, t in FILL:
        assert key in idx, "预期已存在但没找到: " + key
        i = idx[key]
        f = lines[i].split("\t")
        while len(f) < width:
            f.append("")
        assert "|" not in f[0], "%s 在打包行里，不能整行改（会连带改到同行其它 key）" % key
        n = 0
        for j, lg in enumerate(LANGS):
            if not f[3 + j].strip():
                f[3 + j] = t[lg]; n += 1
        lines[i] = "\t".join(f)
        filled += n
    added = []
    for key, t in ADD:
        assert key not in idx, "已存在: " + key
        f = [""] * width
        f[0] = key
        for j, lg in enumerate(LANGS):
            f[3 + j] = t[lg]
        added.append("\t".join(f))
    while lines and lines[-1] == "":
        lines.pop()
    lines.extend(added)
    tmp = P + ".tmp"
    io.open(tmp, "w", encoding="utf-8", newline="").write("\n".join(lines) + "\n")
    os.replace(tmp, P)

    print("== 批次21（全节日 i18n 体检补齐）完成 ==")
    print("  + 新建 %d 个 key × 16 语：" % len(added))
    print("      皮肤名 3（104302 凌霜 / 104303 凌霜至尊 / 101402 柳柳至尊）")
    print("      纪念卡 180085 星海私宴 名+述")
    print("      星光集结 108202/108203 活动名（我 batch15 漏的）")
    print("  + 补空语言 %d 格：周年四货币 1226-1229 的描述（原只有 cn/en）" % filled)
    return 0


if __name__ == "__main__":
    sys.exit(main())
