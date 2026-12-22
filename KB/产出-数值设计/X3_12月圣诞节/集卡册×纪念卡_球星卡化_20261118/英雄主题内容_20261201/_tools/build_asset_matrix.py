# -*- coding: utf-8 -*-
"""英雄 × 资产矩阵（只读）。读 origin/dev_festival 的 HeroSkin / Hero / MemorialCard / HeroClubInteract / Path_*.asset + 视频树 + 英雄拥有率。
用法：python -X utf8 build_asset_matrix.py  → 同目录上一级写 资产矩阵_英雄x资产_20261201.csv 与 _matrix.json
"""
import csv, json, os, re, subprocess, collections
REPO = r"C:\x3-project"; REF = "origin/dev_festival"
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWN = r"C:\ADHD_agent\KB\产出-数据分析\X3_英雄拥有率_20261014\hero_ownership.json"

def show(p):
    return subprocess.run(["git", "-C", REPO, "show", f"{REF}:{p}"], capture_output=True).stdout.decode("utf-8", "replace")
def tsv(name):
    rows = list(csv.reader(show(f"gdconfig/tsv/{name}.tsv").splitlines(), delimiter="\t"))
    hdr = rows[5]; return [dict(zip(hdr, r + [""] * (len(hdr) - len(r)))) for r in rows[6:] if r and r[0]]
ls = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", REF, "client/Assets/Res/Config/DisplayKey/"], capture_output=True, text=True).stdout.split()
dk = {}
for f in ls:
    if re.search(r"Path_.*\.asset$", f):
        for k, p in re.findall(r"key: (\S+)\s+objPath: (\S+)", show(f)):
            dk[k] = p
videos = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", REF, "client/Assets/Res/Video"], capture_output=True, text=True).stdout.split()
INTER = {m.group(1) for v in videos for m in [re.search(r"_(\d{6})Z?_interact", v)] if m}
club = collections.Counter(m.group(1) for v in videos for m in [re.search(r"RoleF(\d+_[0-9A-Za-z]+)_", v)] if m)

heroes = [h for h in tsv("Hero__Hero") if h["ID"].isdigit() and 1001 <= int(h["ID"]) <= 1060 and h["Name"]]
skins = tsv("Hero__HeroSkin")
own = {int(r["h"].split("_")[1]) - 49000: r for r in json.load(open(OWN, encoding="utf-8"))["rows"] if r["h"].startswith("Item_500")}
mc = tsv("MemorialCard__MemorialCard")
FOLDER2HERO = {"Adina": 1022, "Amina": 1020, "Celeste": 1044, "Cleopatra": 1023, "Crystal": 1008, "Elina": 1047, "Elysia": 1040,
               "Frost": 1043, "Hani": 1036, "Hopkins": 1034, "Liuliu": 1014, "Luna": 1045, "Marina": 1033, "Nightrose": 1042, "Samira": 1017}
cards = collections.defaultdict(list)
for c in mc:
    p = dk.get(c["DK_ImageBig"], "")
    m = re.search(r"MemorialCardUpgrade/(\w+)/", p)
    if m and m.group(1) in FOLDER2HERO:
        cards[FOLDER2HERO[m.group(1)]].append(f'{c["ID"]}{c["Name"]}' + ("[动]" if c["DK_Dynamic1"] else ""))
WINTER = re.compile(r"圣诞|雪|冬|霜|凛|极夜|永冬|糖杖")
rows = []
for h in heroes:
    hid = int(h["ID"]); mine = [s for s in skins if s["Group"] == str(hid) and s["ID"] != str(hid)]
    def lab(s): return s["CollectTxt"]
    def fmt(lst): return "；".join(f'{s["ID"]}{s["Name"]}' for s in lst)
    xmas = [s for s in mine if WINTER.search(s["Name"].replace(h["Name"], "")) or re.search(r"圣诞|凛冬", s["备注"])]
    priv = [s for s in mine if lab(s) == "私密"]
    sup = [s for s in mine if lab(s) == "至尊"]
    leg = [s for s in mine if lab(s) == "传说" and "海誓" not in s["备注"]]
    sbs = [s for s in mine if s["DK_Video"]]
    inter = [s for s in mine if s["ID"] in INTER]
    clubv = {k: v for k, v in club.items() if k.startswith(f"{hid}_")}
    o = own.get(hid, {})
    rows.append({
        "英雄ID": hid, "英雄": h["Name"], "品质": h["Quality"], "兵种": h["Soldier"],
        "拥有人数(近30天登录)": o.get("n", ""), "拥有人数(付费)": o.get("np", ""),
        "原皮立绘": dk.get(f"DK_Role_F_{hid-1000}", "").split("/")[-1],
        "皮肤总数": len(mine),
        "圣诞/冬季皮": fmt(xmas), "私密皮": fmt(priv), "至尊皮": fmt(sup), "传说皮(非海誓)": fmt(leg),
        "带三层互动视频的皮(共饮/耳语/亲昵)": fmt([s for s in inter if s["ID"] != str(hid)]),
        "俱乐部视频套数(按皮)": len(clubv),
        "SBS/入场视频皮数": len(sbs),
        "已出纪念卡(新版卡面)": "；".join(cards.get(hid, [])),
    })
rows.sort(key=lambda r: -(r["拥有人数(付费)"] or 0))
fn = os.path.join(OUT, "资产矩阵_英雄x资产_20261201.csv")
with open(fn, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
json.dump(rows, open(os.path.join(OUT, "_tools", "_matrix.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(fn, len(rows))
for r in rows:
    print(r["英雄ID"], r["英雄"], r["拥有人数(付费)"], r["皮肤总数"], "|X", r["圣诞/冬季皮"][:40], "|P", r["私密皮"], "|S", r["至尊皮"][:50], "|I", r["带三层互动视频的皮(共饮/耳语/亲昵)"][:60], "|C", r["已出纪念卡(新版卡面)"])
