# -*- coding: utf-8 -*-
"""
X3NEW-3791 老虎机 R6：建「星璃老虎机币」占位道具 3791001，把老虎机五处从挖孔打捞铲 8501001 切过去，
切断与 106031 深渊加冕/挖孔进度的串分（leader 11-04 转用户定：「老虎机速做正式数值」，代币按提议做）。

五处：①ActvSlotMachine.CostItem ②累计阶段 ActvTask(37910101..09) 计数道具 ③ActvExchange(3791001..03).NeedItem
      ④ActvOnline.TopResource(103791 本体 / 103793 兑换) ⑤ActvOnline.ItemRecycle(103791：3791001,2100=道具回收返还1钻/个（用户11-04：兑换道具回收统一1钻）)
数量、售价、回收价都是占位，等数值窗口方案定稿后替换。ID 已核 dev/dev_festival/dev_festival_11/qa/!4876 五分支空闲。

用法：python slot_r6_token.py <worktree> [--apply]
"""
import csv, io, os, sys

WT = sys.argv[1]
APPLY = "--apply" in sys.argv
TSV = os.path.join(WT, "gdconfig", "tsv")
OLD, TOKEN, RECYCLE_RWD = "8501001", "3791001", "2100"


def read(path):
    raw = open(path, "rb").read()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))
    return rows, nl


def hdr(rows, key="ID"):
    hi = next(i for i, r in enumerate(rows[:14]) if r and r[0] == key)
    return hi, rows[hi]


def fmt(rows, nl):
    out = io.StringIO()
    csv.writer(out, delimiter="\t", lineterminator=nl, quoting=csv.QUOTE_MINIMAL).writerows(rows)
    return out.getvalue()


plan = []


def edit(table, fn):
    path = os.path.join(TSV, table)
    rows, nl = read(path)
    n = fn(rows)
    plan.append((path, fmt(rows, nl), n))


def set_cells(ids, changes, expect=None):
    def fn(rows):
        hi, h = hdr(rows)
        n = 0
        for r in rows[hi + 1:]:
            if r and r[0] in ids:
                for col, val in changes.items():
                    j = h.index(col)
                    if expect is not None and col in expect:
                        assert r[j] == expect[col], (r[0], col, r[j])
                    r[j] = val
                n += 1
        assert n == len(ids), (ids, n)
        return n
    return fn


def task_fn(rows):
    hi, h = hdr(rows)
    n = 0
    for r in rows[hi + 1:]:
        if r and r[0].startswith("379101") and len(r[0]) == 8:
            idx = [j for j, v in enumerate(r) if v == OLD]
            assert len(idx) == 1, (r[0], idx)
            r[idx[0]] = TOKEN
            n += 1
    assert n == 9, n
    return n


def item_fn(rows):
    hi, h = hdr(rows)
    assert TOKEN not in {r[0] for r in rows[hi + 1:] if r}
    d = {"ID": TOKEN, "Name": "星璃老虎机币", "Desc": "星璃老虎机专用代币，用于转动老虎机；也可在兑换商店兑换奖励。活动结束后回收。",
         "Type": "1", "UseType": "0", "IsCount": "1", "DK_Icon": "DK_icon_global_luckycoin",
         "DK_Background": "DK_Bg_CM_Item4", "Order": "9999"}
    row = [""] * len(h)
    for k, v in d.items():
        row[h.index(k)] = v
    # 插在 8501001 后面，方便横看同族活动代币
    pos = next(i for i, r in enumerate(rows) if r and r[0] == OLD) + 1
    rows.insert(pos, row)
    return 1


def text_fn(rows):
    keys = {r[0]: r for r in rows if r}
    h = rows[0]
    new = {
        "TXT_Item_Name_" + TOKEN: ("星璃老虎机币", "Celeste Slot Token", "星璃老虎機幣"),
        "TXT_Item_Desc_" + TOKEN: ("星璃老虎机专用代币，用于转动老虎机；也可在兑换商店兑换奖励。活动结束后回收。",
                                    "A token for Celeste Slots. Use it to spin, or trade it in the Exchange Shop. Reclaimed when the event ends.",
                                    "星璃老虎機專用代幣，用於轉動老虎機；也可在兌換商店兌換獎勵。活動結束後回收。"),
    }
    zh = h.index("zh") if "zh" in h else None
    assert zh is not None, h[:12]
    anchor = next(i for i, r in enumerate(rows) if r and r[0] == "TXT_RankCfg_RankRewardTitle_103791") + 1
    n = 0
    for k, (cn, en, tw) in new.items():
        assert k not in keys, k
        row = [""] * len(h)
        row[0], row[h.index("cn")], row[h.index("en")], row[zh] = k, cn, en, tw
        rows.insert(anchor + n, row)
        n += 1
    # 兑换活动描述跟着改名
    r = keys["TXT_ActvOnline_ActvDesc_103793"]
    r[h.index("cn")] = "使用星璃老虎机币兑换奖励。"
    r[h.index("en")] = "Use Celeste Slot Tokens to exchange for rewards."
    r[zh] = "使用星璃老虎機幣兌換獎勵。"
    return n + 1


edit("Item__Item.tsv", item_fn)
edit(os.path.join("i18n", "Text__Text.tsv"), text_fn)
edit("ActvSlotMachine__ActvSlotMachine.tsv", set_cells({"103791"}, {"CostItem": TOKEN}, {"CostItem": OLD}))
edit("ActvTask__ActvTask.tsv", task_fn)
edit("ActvExchange__ActvExchange.tsv", set_cells({"3791001", "3791002", "3791003"}, {"NeedItem": TOKEN}, {"NeedItem": OLD}))


def ao_fn(rows):
    hi, h = hdr(rows)
    n = 0
    for r in rows[hi + 1:]:
        if not r:
            continue
        if r[0] == "103791":
            r[h.index("TopResource")] = TOKEN
            r[h.index("ItemRecycle")] = f"{TOKEN},{RECYCLE_RWD}"
            n += 1
        elif r[0] == "103793":
            r[h.index("TopResource")] = TOKEN
            r[h.index("ActvDesc")] = "使用星璃老虎机币兑换奖励。"
            n += 1
    assert n == 2
    return n


edit("ActvOnline__ActvOnline.tsv", ao_fn)

for path, text, n in plan:
    print(f"[{'WRITE' if APPLY else 'DRY'}] {os.path.relpath(path, WT)}  {n} rows")
    if APPLY:
        open(path, "w", encoding="utf-8", newline="").write(text)
print("[OK] done" if APPLY else "[OK] dry-run only")
