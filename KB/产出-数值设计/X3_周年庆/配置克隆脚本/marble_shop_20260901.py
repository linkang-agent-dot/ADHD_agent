# -*- coding: utf-8 -*-
"""弹珠商店 2026-09-01 用户拍板批次（可复跑，带断言）
1) 高级商店 1662001 行军皮 15091 价 2500→10000、Sort 6→8
2) 1662002 主城 81111 Sort 5→7；四造型 Sort 4/3/2/1→5/4/3/2
3) 新增 1662007 庆典航迹 15093（去年周年航迹返场）2500 券 限购1
4) 新增 1662008 高级券兑弹珠币 1000/50 券 不限量
5) 普通商店 1661001 周年私誓纪念卡 180087 下架（IsOn=0）——纪念卡投放已 62 张精算闭环，商店多给会超发
"""
import csv, io, os, sys

REPO = sys.argv[1] if len(sys.argv) > 1 else r"C:\x3\gdconfig-marble-shop"
P = os.path.join(REPO, "tsv", "Shop__ShopItemCfg.tsv")

raw = open(P, encoding="utf-8", newline="").read()
rows = list(csv.reader(io.StringIO(raw), delimiter="\t", quotechar='"'))
width = len(rows[4])

idx = {r[0]: i for i, r in enumerate(rows) if r and r[0].isdigit()}
for need in ("1661001", "1662001", "1662002", "1662003", "1662004", "1662005", "1662006"):
    assert need in idx, f"缺行 {need}"
for dup in ("1662007", "1662008"):
    assert dup not in idx, f"{dup} 已存在，勿重复追加"

def setcol(rid, col, old, new):
    r = rows[idx[rid]]
    while len(r) <= col:
        r.append("")
    assert r[col] == old, f"{rid} col{col} 期望 {old!r} 实为 {r[col]!r}"
    r[col] = new
    print(f"  {rid} col{col}: {old} -> {new}")

# 1) 行军皮涨价 + 置顶
setcol("1662001", 14, "2500", "10000")
setcol("1662001", 4, "6", "8")
# 2) 腾出 Sort=6 给新航迹，其余顺移
setcol("1662002", 4, "5", "7")
setcol("1662003", 4, "4", "5")
setcol("1662004", 4, "3", "4")
setcol("1662005", 4, "2", "3")
setcol("1662006", 4, "1", "2")
# 5) 普通商店纪念卡下架
setcol("1661001", 3, "1", "0")

def newrow(rid, note, sort, item, buynum, price, buymax, limit):
    r = [""] * width
    r[0], r[1], r[2], r[3], r[4] = rid, "1662", note, "1", sort
    r[5], r[6], r[7], r[9] = "1", "1", "1", "1"
    r[10], r[13], r[14], r[15] = item, buynum, price, "1218"
    r[19] = buymax
    if limit:
        r[20] = limit
    if width > 26:
        r[26] = "{}"
    print(f"  新增 {rid} | {note} | item {item}×{buynum} | {price}券 | 上限{buymax} 限购{limit or '不限'}")
    return r

tail = [
    newrow("1662007", "弹弹乐-庆典航迹永久返场", "6", "15093", "1", "2500", "1", "1"),
    newrow("1662008", "弹弹乐-高级券兑弹珠币1000", "1", "1215", "1000", "50", "999999", ""),
]

out = io.StringIO(newline="")
w = csv.writer(out, delimiter="\t", quotechar='"', lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
for r in rows:
    w.writerow(r)
for r in tail:
    w.writerow(r)
open(P, "w", encoding="utf-8", newline="").write(out.getvalue())
print("[OK] 写盘完成:", P)
