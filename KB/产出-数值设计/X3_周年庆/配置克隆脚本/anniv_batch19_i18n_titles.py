# -*- coding: utf-8 -*-
r"""周年庆 块A 批次19：头衔三档 + 拼图 的本地化（32 个 key × 16 语）

用户 2026-08-25：「各种本地化处理一下」

## key 命名实查（我先猜错过一处，务必按实查的来）
`Text__Text.tsv` 的 key = `TXT_<表名>_<列名>_<ID>`，列名取自表头 `TXT_` 前缀后的字段名：
| 内容 | 真实 key |
|---|---|
| 头衔名 | `TXT_PlayerTitle_Name_<id>` |
| 头衔获取描述 | `TXT_PlayerTitle_ObtainDesc_<id>` ← **不是 `_Desc_`**，我第一版猜错 |
| 道具名 | `TXT_Item_Name_<id>` |
| 道具描述 | `TXT_Item_Desc_<id>` |
| 道具获取途径 | `TXT_Item_ObtainTips_<id>` |
| 拼图名 | `TXT_ActvPuzzle_PuzzleName_<id>` |

⚠️ 108/109/82012/82013 **原本没有独立 key** —— 它们此前复用马戏的同中文打包行，
所以这次是 32 个 key 全新建，不是「改译文」。

## 表结构（27 列）
`key | 校对 | 备份 | cn en sp fr id de kr zh ru ua jp it pl po tr th | 8 个空列`
⚠️ **同中文的 key 会被打包进同一行、用 `|` 分隔**（全仓 4000+ 这种行）。
本批的中文两两不同，所以走「一 key 一行」新建；但**查重必须按 `|` 拆开逐 key 查**，
否则会把已存在的 key 当成不存在、重复插入。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
P = os.path.join(REPO, "tsv", "i18n", "Text__Text.tsv")

# 语言列顺序（表头第 4 列起）
LANGS = ["cn", "en", "sp", "fr", "id", "de", "kr", "zh", "ru", "ua", "jp", "it", "pl", "po", "tr", "th"]

# 三档词：凌霜=星辉系 / 柳柳=盛宴系
TIER = {
    "radiant": dict(cn="璀璨", en="Radiant", sp="Radiante", fr="Radieuse", id="Cemerlang", de="Strahlend",
                    kr="찬란한", zh="璀璨", ru="Сияющая", ua="Сяйна", jp="輝耀", it="Radiosa",
                    pl="Promienna", po="Radiante", tr="Işıltılı", th="เจิดจ้า"),
    "gold": dict(cn="黄金", en="Gold", sp="de Oro", fr="d'Or", id="Emas", de="Golden",
                 kr="황금", zh="黃金", ru="Золотая", ua="Золота", jp="黄金", it="d'Oro",
                 pl="Złota", po="de Ouro", tr="Altın", th="ทอง"),
    "silver": dict(cn="白银", en="Silver", sp="de Plata", fr="d'Argent", id="Perak", de="Silbern",
                   kr="백은", zh="白銀", ru="Серебряная", ua="Срібна", jp="白銀", it="d'Argento",
                   pl="Srebrna", po="de Prata", tr="Gümüş", th="เงิน"),
}
LINE = {
    "frost": dict(cn="星辉", en="Starlight", sp="Estelar", fr="Stellaire", id="Bintang", de="Sternenlicht",
                  kr="성휘", zh="星輝", ru="Звёздная", ua="Зоряна", jp="星輝", it="Stellare",
                  pl="Gwiezdna", po="Estelar", tr="Yıldız", th="แสงดาว"),
    "liuliu": dict(cn="盛宴", en="Gala", sp="de Gala", fr="de Gala", id="Pesta", de="Gala",
                   kr="향연", zh="盛宴", ru="Торжественная", ua="Урочиста", jp="盛宴", it="di Gala",
                   pl="Balowa", po="de Gala", tr="Gala", th="งานเลี้ยง"),
}
CROWN = dict(cn="冠", en="Crown", sp="Corona", fr="Couronne", id="Mahkota", de="Krone",
             kr="왕관", zh="冠", ru="корона", ua="корона", jp="冠", it="Corona",
             pl="Korona", po="Coroa", tr="Taç", th="มงกุฎ")

TITLES = [("108", "frost", "radiant"), ("110", "frost", "gold"), ("111", "frost", "silver"),
          ("109", "liuliu", "radiant"), ("112", "liuliu", "gold"), ("113", "liuliu", "silver")]
ITEMS = {"82012": ("frost", "radiant"), "82014": ("frost", "gold"), "82015": ("frost", "silver"),
         "82013": ("liuliu", "radiant"), "82016": ("liuliu", "gold"), "82017": ("liuliu", "silver")}

OBTAIN = dict(cn="周年福箱排行榜获取", en="From the Anniversary Fortune Box leaderboard",
              sp="Obtenible en la clasificación de la Caja de la Fortuna del Aniversario",
              fr="Obtenu au classement du Coffre de la Fortune d'anniversaire",
              id="Didapat dari peringkat Kotak Keberuntungan Anniversary",
              de="Aus der Rangliste der Jubiläums-Glücksbox",
              kr="주년 행운 상자 순위 보상", zh="週年福箱排行榜獲取",
              ru="Награда рейтинга Юбилейного сундука удачи",
              ua="Нагорода рейтингу Ювілейної скрині удачі",
              jp="周年フォーチュンボックスのランキング報酬",
              it="Dalla classifica della Cassa della Fortuna dell'Anniversario",
              pl="Z rankingu Jubileuszowej Skrzyni Szczęścia",
              po="Do ranking da Caixa da Sorte do Aniversário",
              tr="Yıl Dönümü Şans Sandığı sıralamasından",
              th="รับจากอันดับกล่องโชคลาภครบรอบ")
DESC_T = dict(cn="使用后可获得传说级头衔。周年庆典排行榜的荣耀印记，%s档。",
              en="Use to unlock a legendary title. A mark of glory from the Anniversary leaderboard - %s tier.",
              sp="Úsalo para obtener un título legendario. Marca de gloria de la clasificación del Aniversario: nivel %s.",
              fr="À utiliser pour obtenir un titre légendaire. Marque de gloire du classement d'anniversaire - palier %s.",
              id="Gunakan untuk mendapatkan gelar legendaris. Tanda kejayaan dari peringkat Anniversary - tingkat %s.",
              de="Verleiht einen legendären Titel. Ein Zeichen des Ruhms aus der Jubiläums-Rangliste - Stufe %s.",
              kr="사용하면 전설 등급 칭호를 얻습니다. 주년 순위의 영광의 증표 - %s 등급.",
              zh="使用後可獲得傳說級頭銜。週年慶典排行榜的榮耀印記，%s檔。",
              ru="Даёт легендарный титул. Знак славы из юбилейного рейтинга - уровень %s.",
              ua="Дає легендарний титул. Знак слави з ювілейного рейтингу - рівень %s.",
              jp="使用すると伝説級の称号を獲得。周年ランキングの栄光の証 - %s級。",
              it="Usalo per ottenere un titolo leggendario. Segno di gloria della classifica dell'Anniversario - livello %s.",
              pl="Użyj, aby zdobyć legendarny tytuł. Znak chwały z jubileuszowego rankingu - poziom %s.",
              po="Use para obter um título lendário. Marca de glória do ranking do Aniversário - nível %s.",
              tr="Kullanarak efsanevi bir unvan kazan. Yıl Dönümü sıralamasının şeref işareti - %s kademe.",
              th="ใช้เพื่อรับฉายาระดับตำนาน มอบเกียรติจากอันดับครบรอบ - ระดับ %s")
PUZZLE = dict(cn="周年巡航拼图", en="Anniversary Voyage Puzzle", sp="Rompecabezas del Crucero del Aniversario",
              fr="Puzzle de la Croisière d'anniversaire", id="Puzzle Pelayaran Anniversary",
              de="Jubiläums-Kreuzfahrt-Puzzle", kr="주년 항해 퍼즐", zh="週年巡航拼圖",
              ru="Пазл юбилейного круиза", ua="Пазл ювілейного круїзу", jp="周年クルーズパズル",
              it="Puzzle della Crociera dell'Anniversario", pl="Puzzle Jubileuszowego Rejsu",
              po="Quebra-cabeça do Cruzeiro do Aniversário", tr="Yıl Dönümü Seyahati Yapbozu",
              th="จิ๊กซอว์ล่องเรือครบรอบ")


# 词序分三组：CJK 连写 / 罗曼语族「冠+线+档」/ 其余「档+线+冠」
CJK = {"cn", "zh", "jp", "kr"}
ROMANCE = {"sp", "fr", "it", "po", "th"}       # 这些语的档位词是后置修饰（de Oro / d'Or）


def title_name(line, tier, lg):
    if lg in CJK:
        sep = "·" if lg in ("cn", "zh") else ""
        return "%s%s%s%s" % (LINE[line][lg], sep, TIER[tier][lg], CROWN[lg])
    if lg in ROMANCE:
        parts = [CROWN[lg], LINE[line][lg], TIER[tier][lg]]
    else:
        parts = [TIER[tier][lg], LINE[line][lg], CROWN[lg]]
    return " ".join(x for x in parts if x)


def main():
    lines = io.open(P, "r", encoding="utf-8", newline="").read().split("\n")
    width = len(lines[0].split("\t"))
    # 查重按 | 拆
    have = set()
    for l in lines:
        f = l.split("\t")
        if f and f[0]:
            have.update(x.strip() for x in f[0].split("|") if x.strip())

    rows = []

    def add(key, texts):
        assert key not in have, "key 已存在: " + key
        f = [""] * width
        f[0] = key
        for i, lg in enumerate(LANGS):
            f[3 + i] = texts[lg]
        rows.append("\t".join(f))
        have.add(key)

    tiercn = {"radiant": TIER["radiant"], "gold": TIER["gold"], "silver": TIER["silver"]}
    for pt, line, tier in TITLES:
        add("TXT_PlayerTitle_Name_%s" % pt, {lg: title_name(line, tier, lg) for lg in LANGS})
        add("TXT_PlayerTitle_ObtainDesc_%s" % pt, OBTAIN)
    for it, (line, tier) in ITEMS.items():
        add("TXT_Item_Name_%s" % it,
            {lg: title_name(line, tier, lg) + ("（头衔）" if lg in ("cn", "zh") else " (Title)"
                if lg == "en" else "") for lg in LANGS})
        add("TXT_Item_Desc_%s" % it, {lg: DESC_T[lg] % tiercn[tier][lg] for lg in LANGS})
        add("TXT_Item_ObtainTips_%s" % it, OBTAIN)
    for c in ("1833", "1834"):
        add("TXT_ActvPuzzle_PuzzleName_%s" % c, PUZZLE)

    while lines and lines[-1] == "":
        lines.pop()
    lines.extend(rows)
    tmp = P + ".tmp"
    io.open(tmp, "w", encoding="utf-8", newline="").write("\n".join(lines) + "\n")
    os.replace(tmp, P)
    print("== 批次19（头衔三档 + 拼图 本地化）完成 ==")
    print("  + 新建 %d 个 key × %d 语，全部一 key 一行" % (len(rows), len(LANGS)))
    print("  + 头衔名 6 · 头衔获取描述 6 · 道具名 6 · 道具描述 6 · 道具获取 6 · 拼图名 2")
    print("  + CJK 用「星辉·璀璨冠」式连写，拉丁语系用「Radiant Crown of Starlight」式")
    return 0


if __name__ == "__main__":
    sys.exit(main())
