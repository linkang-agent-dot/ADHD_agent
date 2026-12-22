# -*- coding: utf-8 -*-
"""黑五 W1+贯穿 审查修复（2026-11-11，用户：私密皮走单独累充，其余正常改）。按表头字段名定位，全部断言通过后统一写盘。
用法: python -X utf8 apply_fixes.py [--tuangou]   （--tuangou 时并入子代理的团购 14 语译文）"""
import csv, io, os, sys

TSV = r"D:\X3Worktrees\bf-w1review-20261111\gdconfig\tsv"
files = {}


def load(name):
    if name not in files:
        raw = open(f"{TSV}\\{name}.tsv", encoding="utf-8", newline="").read()
        files[name] = {"rows": list(csv.reader(io.StringIO(raw), delimiter="\t")),
                       "nl": "\r\n" if "\r\n" in raw[:5000] else "\n"}
    return files[name]["rows"]


def H(name):
    return load(name)[5]


def row(name, rid):
    m = [r for r in load(name)[6:] if r and r[0] == rid]
    assert len(m) == 1, (name, rid, len(m))
    return m[0]


def setf(name, rid, field, old, new):
    r = row(name, rid)
    i = H(name).index(field)
    while len(r) <= i:
        r.append("")
    assert r[i] == old, (name, rid, field, r[i], old)
    r[i] = new


def clone(name, src, newid, changes):
    assert not any(r and r[0] == newid for r in load(name)[6:]), (name, newid, "exists")
    r = list(row(name, src))
    r[0] = newid
    h = H(name)
    for f, v in changes.items():
        i = h.index(f) if isinstance(f, str) else f
        while len(r) <= i:
            r.append("")
        r[i] = v
    load(name).append(r)
    return r


AO = "ActvOnline__ActvOnline"
# 1 福箱钥匙回收 100钻 -> 1钻(R2100)
setf(AO, "101047", "ItemRecycle", "1242,2022", "1242,2100")
# 2 MailID
setf(AO, "150501", "MailID", "", "101109")
setf(AO, "106153", "MailID", "", "101109")
# 3 黑金至尊 2081007 全程卖：6014(售卖7天) -> 6001(永久)
setf("Pack__Pack", "2081007", "TimeCycleID", "6014", "6001")
setf("Pack__Pack", "2081007", "HeadShowTime", "6014", "6001")
# 4 私密皮单独累充 100657（克隆万圣 100661：单档 8000 积分=$800 → 艾琳娜私密皮 5304704）
wl = row(AO, "100652")[H(AO).index("RechargePointPackWhitelist")]
clone(AO, "100661", "100657", {
    "列1": "26黑五节-节日总累充·私密皮($800艾琳娜私密皮肤月下私语5304704;克隆万圣100661;用户11-11定走单独累充;全程,iGame控时;ActvImg暂用bf_bg_14待美术场景图)",
    "ActvName": "黑五挚礼", "ActvDesc": "累计充值，赢取艾琳娜私密皮肤！", "ContentID": "653",
    "ActvRule": "16074", "ActvIcon": "DK_img_Activity_bf_icon_3", "ActvImg": "DK_img_Activity_bf_bg_14",
    "TopResource": "1242", "Priority": "989", "GroupId": "168", "RechargePointPackWhitelist": wl})
clone("ActvTask__ActvTask", "65004", "65301", {2: "653", 5: "653", 8: "66059"})
r = clone("Reward__Reward", "16151071", "16190701", {1: "66059", 3: "5304704", 4: "月下私语·艾琳娜(私密皮肤)"})
for i, v in enumerate(r):
    if i > 0 and v == "16151071":
        r[i] = "16190701"
    elif "万圣" in v:
        r[i] = "26黑五-节日总累充·私密皮$800"
setf("Hero__HeroSkin", "104704", "IsHide", "1", "0")
# 5 获取途径
clone("ItemObtain__ItemObtain", "101133", "101920", {1: "26黑五-节日总累充·私密皮(艾琳娜月下私语)", 5: "100657", 6: "DK_img_Activity_bf_icon_3", 7: "黑五挚礼"})
clone("ItemObtain__ItemObtain", "101916", "101918", {1: "26黑五-巡航珍宝集市P1(夜行机车·艾琳娜返场)", 5: "101358"})
clone("ItemObtain__ItemObtain", "101916", "101919", {1: "26黑五-黑金至尊特惠礼包直购位(哈妮黑金)", 5: "106153", 6: "DK_Img_C_H_36_Skin03", 7: "黑金至尊特惠礼包"})
setf("Item__Item", "5304704", "ObtainID", "", "101920")
setf("Item__Item", "5304704", "ObtainTips", "暂无获取渠道", "通过活动获取")
setf("Item__Item", "5304701", "ObtainID", "100543", "101918|100543")
setf("Item__Item", "5303603", "ObtainID", "", "101919")
setf("Item__Item", "1058", "ObtainID", "100128", "101137|100128")
# 6 预购第三档已是 408h=17天：文案 14天→17天
for name, rid in (("RuleTips__RuleTips", "16075"), ("Pack__Pack", "19406")):
    r = row(name, rid)
    hits = [i for i, v in enumerate(r) if "14天后" in v]
    assert len(hits) == 1, (name, rid, hits)
    r[hits[0]] = r[hits[0]].replace("14天后", "17天后")

# ---- Text ----
T = load("i18n/Text__Text")


def trow(key):
    m = [r for r in T[6:] if r and key in r[0].split("|")]
    assert len(m) == 1, (key, len(m))
    return m[0]


def assert_new(key):
    assert not any(r and key in r[0].split("|") for r in T[6:]), ("key exists", key)


def addkey(key, to_key):
    assert_new(key)
    trow(to_key)[0] += "|" + key


def movekey(key, to_key):
    r = trow(key)
    ks = r[0].split("|")
    ks.remove(key)
    assert ks, key
    r[0] = "|".join(ks)
    trow(to_key)[0] += "|" + key


tmpl_len = len(trow("TXT_ActvOnline_ActvName_100661"))


def newrow(keys, langs):
    for k in keys.split("|"):
        assert_new(k)
    assert len(langs) == 16
    r = [""] * tmpl_len
    r[0] = keys
    r[1] = "AI"
    r[3:19] = langs
    T.append(r)


NAME = ["黑五挚礼", "Black Friday Treasured Gifts", "Regalos Preciados del Black Friday", "Présents Précieux du Black Friday",
        "Hadiah Berharga Black Friday", "Black-Friday-Kostbarkeiten", "블랙 프라이데이 특별 선물", "黑五摯禮",
        "Дары Чёрной пятницы", "Дари Чорної п'ятниці", "ブラックフライデー特別ギフト", "Doni Preziosi del Black Friday",
        "Skarby Black Friday", "Presentes Preciosos da Black Friday", "Kara Cuma Özel Hediyeleri", "ของขวัญล้ำค่าแบล็กฟรายเดย์"]
DESC = ["累计充值，赢取艾琳娜私密皮肤！", "Accumulate top-ups to win Elena's Intimate skin!",
        "¡Acumula recargas para ganar el aspecto Íntimo de Elena!", "Cumulez les recharges pour gagner l'apparence Intime d'Elena !",
        "Kumpulkan isi ulang untuk memenangkan skin Intim Elena!", "Sammle Aufladungen, um Elenas Intim-Skin zu gewinnen!",
        "누적 충전하고 에리나의 은밀 스킨을 획득하세요!", "累計儲值，贏取艾琳娜私密皮膚！",
        "Накапливайте пополнения и получите облик Елены «Интимный»!", "Накопичуйте поповнення та отримайте образ Елени «Інтимний»!",
        "累計チャージでエレナのプライベートスキンを手に入れよう！", "Accumula ricariche per vincere la skin Intimo di Elena!",
        "Zbieraj doładowania, aby zdobyć skórkę Eleny: Intymny!", "Acumule recargas para ganhar a skin Íntimo da Elena!",
        "Yüklemeleri biriktir ve Elena'nın Mahrem kostümünü kazan!", "สะสมยอดเติมเงินเพื่อรับสกินส่วนตัวของเอเลน่า!"]
newrow("TXT_ActvOnline_ActvName_100657|TXT_ItemObtain_ObtainName_101920", NAME)
newrow("TXT_ActvOnline_ActvDesc_100657", DESC)
addkey("TXT_ItemObtain_ObtainDesc_101920", "TXT_ItemObtain_ObtainDesc_101133")
addkey("TXT_ItemObtain_ObtainName_101918", "TXT_ItemObtain_ObtainName_101916")
addkey("TXT_ItemObtain_ObtainDesc_101918", "TXT_ItemObtain_ObtainDesc_101916")
addkey("TXT_ItemObtain_ObtainName_101919", "TXT_ActvOnline_ActvName_106153")
addkey("TXT_ItemObtain_ObtainDesc_101919", "TXT_ItemObtain_ObtainDesc_101916")
movekey("TXT_Item_ObtainTips_5304704", "TXT_Item_ObtainTips_5304204")
for k in ("TXT_RuleTips_Content_16075", "TXT_Pack_Desc_19406"):
    r = trow(k)
    assert len(r[0].split("|")) == 1
    for i in range(3, 19):
        assert r[i].count("14") == 1, (k, i)
        r[i] = r[i].replace("14", "17")
trow("TXT_Item_Desc_1242")[10] = trow("TXT_Item_Desc_1242")[10].replace("啓", "啟")
for k in ("TXT_Item_Name_180098", "TXT_Item_Desc_180098"):
    trow(k)[10] = trow(k)[10].replace("裏", "裡")
for k in ("TXT_Item_Desc_1242", "TXT_Item_Name_180098", "TXT_Item_Desc_180098"):
    trow(k)[10].encode("big5")

TR = r"C:\Users\linkang\AppData\Local\Temp\claude\0f011dc563f1abbd\dbc7bf31-9f84-477f-a6cf-affccd90e311\scratchpad\tuangou_tr.tsv"
if "--tuangou" in sys.argv:
    tr = list(csv.reader(open(TR, encoding="utf-8"), delimiter="\t"))
    assert tr[0] == ["key", "sp", "fr", "id", "de", "kr", "zh", "ru", "ua", "jp", "it", "pl", "po", "tr", "th"], tr[0]
    for t in tr[1:]:
        m = [r for r in T[6:] if r and r[0] == t[0]]
        assert len(m) == 1, t[0]
        r = m[0]
        while len(r) < 19:
            r.append("")
        assert r[3] and all(not v.strip() for v in r[5:19]), t[0]
        assert all(v.strip() for v in t[1:15]), t[0]
        r[5:19] = t[1:15]
        r[1] = r[1] or "AI"
    print("tuangou rows", len(tr) - 1)

for name, f in files.items():
    buf = io.StringIO()
    csv.writer(buf, delimiter="\t", lineterminator=f["nl"]).writerows(f["rows"])
    open(f"{TSV}\\{name}.tsv", "w", encoding="utf-8", newline="").write(buf.getvalue())
print("written", list(files))
