# -*- coding: utf-8 -*-
"""圣诞双倍券（第 3 包）原位改：2026-12-09。
用法: python apply_double_coupon_xmas.py <worktree>/gdconfig [--dry-run]
1) 103740 / 103741 背景 bf_bg_18/19 → DK_img_Activity_Christmas_coupon_bg_2/3
2) 入口组 3740 边框 → 圣诞组 10024 的 5 列
3) 文案：TXT_ActvOnline_ActvDesc_103741、TXT_GiftCoupon_ShopDesc_3740 的「黑五专享」→「圣诞专享」（15 语种，禁词断言）
4) 地牢药水 3 包 3740017~019 → 股权币族（券SKU调整空间_20261130 续·结论 1）：
   017 ← 2014007 $1.99 股权币 25000 → 50000
   018 ← 2014006 $1.99 每日股契 股权币 1000 / 认购凭证 200 / 冒险阅历 2000 → 各 ×2
   019 ← 2014008 $4.99 股权币 100000 → 200000
   Reward 3740217~219 的 8 行（seq 3740349~356）重写为 5 行（349~353），分类 3 → 1（常用）
"""
import sys, os

TAB = "\t"
G = sys.argv[1]; DRY = "--dry-run" in sys.argv
T = lambda n: os.path.join(G, "tsv", n)
out = {}


def load(n):
    return open(T(n), "rb").read().decode("utf-8").split("\n")


def idx(L, key, col=0):
    h = [i for i, l in enumerate(L) if l.split(TAB)[col:col + 1] == [key]]
    assert len(h) == 1, (key, len(h)); return h[0]


def setc(f, c, old, new, tag):
    assert f[c] == old, (tag, c, f[c], old); f[c] = new


# 1) AO 背景
L = load("ActvOnline__ActvOnline.tsv")
for ao, old, new in [("103740", "DK_img_Activity_bf_bg_18", "DK_img_Activity_Christmas_coupon_bg_2"),
                     ("103741", "DK_img_Activity_bf_bg_19", "DK_img_Activity_Christmas_coupon_bg_3")]:
    i = idx(L, ao); f = L[i].split(TAB); setc(f, 22, old, new, ao); L[i] = TAB.join(f)
out["ActvOnline__ActvOnline.tsv"] = L

# 2) 入口组边框
L = load("ActvOnline__ActvGroup.tsv")
fr = L[idx(L, "10024")].split(TAB)[5:10]
i = idx(L, "3740"); f = L[i].split(TAB)
assert f[5] == "DK_img_Activity_anniv_entry_bar_top", f[5]
f[5:10] = fr; L[i] = TAB.join(f); out["ActvOnline__ActvGroup.tsv"] = L

# 3) 文案
REP = {"cn": ("黑五专享", "圣诞专享"), "en": ("Black Friday Exclusive", "Christmas Exclusive"),
       "sp": ("Exclusivo de Black Friday", "Exclusivo de Navidad"), "fr": ("Exclusivité Black Friday", "Exclusivité de Noël"),
       "id": ("Eksklusif Black Friday", "Eksklusif Natal"), "de": ("Black-Friday-Exklusiv", "Weihnachts-Exklusiv"),
       "kr": ("블랙 프라이데이 한정", "크리스마스 한정"), "zh": ("黑五專享", "聖誕專享"),
       "ru": ("Эксклюзив Чёрной пятницы", "Эксклюзив Рождества"), "ua": ("Ексклюзив Чорної п’ятниці", "Різдвяний ексклюзив"),
       "jp": ("ブラックフライデー限定", "クリスマス限定"), "it": ("Esclusiva Black Friday", "Esclusiva di Natale"),
       "pl": ("Wyłącznie w Black Friday", "Wyłącznie w Święta"), "po": ("Exclusivo da Black Friday", "Exclusivo de Natal"),
       "tr": ("Kara Cumaya Özel", "Noel'e Özel"), "th": ("พิเศษแบล็กฟรายเดย์", "พิเศษคริสต์มาส")}
FORBID = ["黑五", "Black Friday", "Black-Friday", "블랙", "ブラックフライデー", "Чёрн", "Чорн", "Kara Cuma", "แบล็กฟรายเดย์"]
L = load("i18n/Text__Text.tsv"); langs = L[0].split(TAB)[3:]
for k in ["TXT_ActvOnline_ActvDesc_103741", "TXT_GiftCoupon_ShopDesc_3740"]:
    i = idx(L, k); f = L[i].split(TAB)
    for j, lg in enumerate(langs):
        c = 3 + j
        if lg not in REP or c >= len(f) or not f[c]:
            continue
        a, b = REP[lg]; assert a in f[c], (k, lg, f[c][:40]); f[c] = f[c].replace(a, b)
        assert not [w for w in FORBID if w in f[c]], (k, lg, f[c])
    L[i] = TAB.join(f); print("[Text]", k, f[3], "|", f[4])
out["i18n/Text__Text.tsv"] = L

# 4) 换包
L = load("Pack__Pack.tsv")
NEWP = {"3740017": ("101", "2014007", "股权币礼包"), "3740018": ("102", "2014006", "每日股契礼包"),
        "3740019": ("103", "2014008", "股权币礼包")}
for pid, (op, srcp, name) in NEWP.items():
    i = idx(L, pid); f = L[i].split(TAB); s = L[idx(L, srcp)].split(TAB)
    setc(f, 7, op, s[7], pid); setc(f, 35, "地牢药水包", name, pid)
    assert f[27].startswith("DK_icon_item_dungeon"), f[27]
    for c in (27, 30, 31, 40):   # 图标/主底/底框/公会礼物照原包
        f[c] = s[c] if c < len(s) else ""
    L[i] = TAB.join(f); print("[Pack]", pid, "price", f[7], name, "icon/bg", f[27], f[30], f[31], "gg", f[40])
out["Pack__Pack.tsv"] = L

L = load("Reward__Reward.tsv")
old_seq = [str(x) for x in range(3740349, 3740357)]
pos = [idx(L, s) for s in old_seq]
assert pos == list(range(pos[0], pos[0] + 8)), "8 行不连续"
for p in pos:
    assert L[p].split(TAB)[1] in ("3740217", "3740218", "3740219"), L[p][:40]
src = {k: L[idx(L, k)].split(TAB) for k in ["16001103", "16001122", "16001123", "16001124", "16001056"]}
plan = [("3740217", "16001103"), ("3740218", "16001122"), ("3740218", "16001123"), ("3740218", "16001124"), ("3740219", "16001056")]
rows = []
for n, (rid, s) in enumerate(plan):
    f = list(src[s]); f[0] = str(3740349 + n); f[1] = rid
    f[5] = str(int(f[5]) * 2)
    if f[6]:
        f[6] = str(int(f[6]) * 2)
    f[4] = "圣诞双倍券 ×2（原 %s）" % s
    rows.append(TAB.join(f))
L[pos[0]:pos[0] + 8] = rows
out["Reward__Reward.tsv"] = L
for r in rows: print("[Reward]", r.split(TAB)[:7])

L = load("ActvGiftCouponPack__ActvGiftCouponPack.tsv")
NEWG = {"3740017": ("4903005", "2014007", "5303902"), "3740018": ("4903006", "2014006", "5303902|5303904"),
        "3740019": ("4903007", "2014008", "5303902")}
for pid, (oo, no, core) in NEWG.items():
    i = idx(L, pid); f = L[i].split(TAB)
    setc(f, 1, oo, no, pid); setc(f, 4, "3", "1", pid); setc(f, 6, "0", "5", pid); f[7] = core
    # 「常用」页签按 RecommendedOrder>0 取（UIActvGiftCouponShop.GetTiers），不设则哪个页签都不显示
    L[i] = TAB.join(f); print("[GCP]", f[:9])
out["ActvGiftCouponPack__ActvGiftCouponPack.tsv"] = L

L = load("ActvGiftCouponRDefault__ActvGiftCouponRDefault.tsv")
for rid, old, new in [("37", "3740019", "3740017"), ("40", "3740018", "3740019")]:   # 小R默认$1.99股权币，中/大/超R默认$4.99
    i = idx(L, rid); f = L[i].split(TAB); assert f[1] == "10", f; setc(f, 3, old, new, "RDefault" + rid); L[i] = TAB.join(f)
out["ActvGiftCouponRDefault__ActvGiftCouponRDefault.tsv"] = L

if DRY:
    print("[DRY-RUN]"); sys.exit(0)
for n, L in out.items():
    open(T(n), "wb").write("\n".join(L).encode("utf-8"))
print("✅ 写盘", len(out))
