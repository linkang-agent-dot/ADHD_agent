# -*- coding: utf-8 -*-
"""圣诞收藏册 1081003：从黑五册 1081002 克隆换皮（只追加行，不改任何已有行）。
用法: python -X utf8 build_xmas_cardbook.py <WT根目录> [--apply]
- 列一律按英文表头名定位（禁数列）；行按 ID 精确匹配；新增行原样拼接，不重排旧行。
- DK 先借黑五同位图占位（美术落地后只改 DK 列）；数值 100% 照抄。
- 换皮映射见 README「二、编号总表」。
"""
import sys, os, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from xmas_cardbook_text import (CARDS, GROUP_NAMES, GROUP_DESCS, ITEM_NAMES, BOOK_NAME, BOOK_DESC,
                                AO_DESC, PACK_NAME, PACK_DESC, CERT_NAME, CERT_DESC)

WT = Path(sys.argv[1]); APPLY = "--apply" in sys.argv
TSV = WT / "gdconfig/tsv"
top = os.popen(f'git -C "{WT}" rev-parse --show-toplevel').read().strip()
assert Path(top) == WT and "x3-project" not in top.replace("\\", "/").lower().split("/")[-1:], top

OLD_BOOK, NEW_BOOK = "1081002", "1081003"
ITEM = {230012: 230021, 230013: 230022, 230014: 230023, 230015: 230024, 230016: 230025, 230017: 230026}
RW = {826150: 827001, 826151: 827002, 826152: 827003, 826153: 827004,
      826147: 827005, 826148: 827006, 826149: 827007,
      **{826155 + i: 827011 + i for i in range(6)}, 826169: 827017,
      826165: 827021, 826178: 827022,
      826162: 827031, 826163: 827032, 826164: 827033,
      **{826182 + i: 827041 + i for i in range(6)}}
PACK = {2081001 + i: 2081101 + i for i in range(6)}
NEW_AO, OLD_AO = "10072301", "106113"
NEW_CHAIN, OLD_CHAIN = "922", "920"
NEW_CUSTOM = "2330003"
G_OLD = [str(11071017 + c) for c in range(6)]
G_NEW = [str(11071023 + c) for c in range(6)]
def card_old(c, i): return str(11232601 + c * 100 + i)
def card_new(c, i): return str(11233201 + c * 100 + i)

BF_GROUP_ZH = ["丰收晚宴", "秋收集市", "炉火团聚", "黑金集市", "黑金珍藏", "黑金之夜"]
def zh_comment(s):
    for k, g in enumerate(BF_GROUP_ZH):
        s = s.replace(g, GROUP_NAMES[k][0])
    for a, b in [("黑金王冠", "永冬女神冠冕"), ("11233009", "11233609"), ("黑金", "圣夜"), ("节日集卡册", "圣诞收藏册"), ("感恩鉴赏宝箱", "圣诞鉴藏宝箱"), ("鉴赏宝箱", "圣诞鉴藏宝箱"),
                 ("鉴赏自选宝箱", "圣诞鉴藏自选宝箱"), ("金秋鉴赏星", "圣诞鉴赏星"), ("黑金手册", "圣夜手册"),
                 ("黑金鉴赏证", "圣夜鉴赏证"), ("黑五续册", "圣诞续册"), ("感恩", "圣诞"), ("黑五", "圣诞")]:
        s = s.replace(a, b)
    return s

class Table:
    def __init__(self, name, hdr_first=("Id", "ID")):
        self.path = TSV / f"{name}.tsv"; self.name = name
        self.raw = self.path.read_text(encoding="utf-8").split("\n")
        self.hidx = next(i for i, l in enumerate(self.raw) if l.split("\t")[0] in hdr_first)
        self.hdr = self.raw[self.hidx].split("\t")
        self.added = []  # (anchor_line_idx or None, line)
    def col(self, name):
        idx = [i for i, h in enumerate(self.hdr) if h == name]
        assert len(idx) == 1, (self.name, name, idx)
        return idx[0]
    def find(self, rid):
        hits = [i for i, l in enumerate(self.raw) if i > self.hidx and l.split("\t")[0] == str(rid)]
        assert len(hits) == 1, (self.name, rid, hits)
        return hits[0]
    def ids(self): return {l.split("\t")[0] for l in self.raw[self.hidx + 1:]}
    def rows_where(self, colname, val):
        c = self.col(colname)
        return [i for i, l in enumerate(self.raw) if i > self.hidx and len(l.split("\t")) > c and l.split("\t")[c] == str(val)]
    def clone(self, src_line_idx, sets, anchor=None, before=False):
        cells = self.raw[src_line_idx].split("\t")
        cells += [""] * (len(self.hdr) - len(cells))
        for k, v in sets.items():
            ci = k if isinstance(k, int) else self.col(k)
            v = str(v); assert "\t" not in v and "\n" not in v and not v.startswith('"'), (k, v)
            cells[ci] = v
        assert cells[0] not in self.ids() and cells[0] not in [a[1].split("\t")[0] for a in self.added], (self.name, cells[0])
        self.added.append(((src_line_idx if anchor is None else anchor), "\t".join(cells), before))
        return cells
    def write(self):
        out = list(self.raw); offset_after = {}
        # 同一锚点的多行保持添加顺序；从后往前插不扰动前面的索引
        groups = {}
        for anc, line, before in self.added:
            groups.setdefault((anc, before), []).append(line)
        for (anc, before) in sorted(groups, key=lambda k: k[0], reverse=True):
            lines = groups[(anc, before)]
            pos = anc if before else anc + 1
            out[pos:pos] = lines
        if APPLY:
            self.path.write_text("\n".join(out), encoding="utf-8", newline="\n")
        return len(self.added)

report = {}
# ---------- CardGallaryBook ----------
t = Table("CardGallaryBook__CardGallaryBook"); s = t.find(OLD_BOOK)
# 放在 1081002 之前：客户端 ResolveFestivalBookId 按配置顺序取第一本已激活节日册（见 README C1；仅缓解，不替代代码修复）
t.clone(s, {"Id": NEW_BOOK, "Comment": "节日集卡册·圣夜永冬（圣诞；DK借黑五占位待美术；整本奖827017占位待P4）",
            "GroupID": "[" + ",".join(G_NEW) + "]", "LcName": BOOK_NAME[0], "LcDesc": BOOK_DESC[0],
            "DisplayOrder": "99999997", "CardPackID": "[230021,230022,230025,230026]", "Rewards": RW[826169],
            "OpenReq": '{"Op":"and","Args":[{"Op":"ge","Typ":"actvstart","Id":%s,"Val":1}]}' % NEW_AO,
            "RecycleCoin": ITEM[230015]}, before=True)
report[t.name] = t.write()

# ---------- CardGallaryGroup ----------
t = Table("CardGallaryGroup__CardGallaryGroup")
last = t.find(G_OLD[-1])
for c in range(6):
    s = t.find(G_OLD[c])
    t.clone(s, {"Id": G_NEW[c], "Comment": GROUP_NAMES[c][0],
                "CardID": "[" + ",".join(card_new(c, i) for i in range(9)) + "]",
                "LcName": GROUP_NAMES[c][0], "LcDesc": GROUP_DESCS[c][0], "DisplayOrder": G_NEW[c],
                "RewardsFirst": RW[826155 + c], "RewardsFollow": RW[826182 + c],
                "RewardsFollowExtra": "[%d]" % RW[826182 + c]}, anchor=last)
report[t.name] = t.write()

# ---------- CardGallary ----------
t = Table("CardGallary__CardGallary"); last = t.find(card_old(5, 8))
cS, cBp = t.col("Star"), t.col("BpFirstGotRewards")
for c in range(6):
    for i in range(9):
        s = t.find(card_old(c, i)); src = t.raw[s].split("\t")
        nm = CARDS[c * 9 + i][0]; bp = src[cBp]
        bp_new = str(RW.get(int(bp), int(bp))) if bp else bp
        t.clone(s, {"Id": card_new(c, i), "Comment": GROUP_NAMES[c][0], "Comment2": nm, "Category": G_NEW[c],
                    "LcName": nm, "LcDesc": nm, "DisplayOrder": str(int(card_new(c, i)) + 6000),
                    "BpFirstGotRewards": bp_new}, anchor=last)
report[t.name] = t.write()

# ---------- CustomCard ----------
t = Table("CustomCard__CustomCard"); s = t.find("2330002")
t.clone(s, {"Id": NEW_CUSTOM, "ItemID": ITEM[230014], "ChoiceGroupId": NEW_BOOK})
report[t.name] = t.write()

# ---------- Item ----------
t = Table("Item__Item"); cU = t.col("UseParameter")
for old, new in ITEM.items():
    s = t.find(old); src = t.raw[s].split("\t")
    up = src[cU]
    if old == 230014: up_new = NEW_CUSTOM
    elif up: up_new = str(RW[int(up)])
    else: up_new = ""
    t.clone(s, {"ID": new, "Name": ITEM_NAMES[new][0], "UseParameter": up_new}, anchor=t.find(230017))
report[t.name] = t.write()

# ---------- Reward ----------
t = Table("Reward__Reward")
cRid, cType, cItem, cE2, cDO = t.col("RewardID"), t.col("ItemType"), t.col("ItemID"), t.col("ExtParams2"), t.col("DisplayOrder")
c_note1, c_note2 = t.col("列1"), t.col("列2")  # 中文备注列，按表头名
assert t.hdr[c_note1] not in ("MinNum",) and t.hdr[c_note2] not in ("ExtParams1",)
rowid = 16192001; anchor = len(t.raw) - 1
while anchor > 0 and not t.raw[anchor].strip(): anchor -= 1
order = [826150, 826151, 826152, 826153, 826147, 826148, 826149] + [826155 + i for i in range(6)] + [826169, 826165, 826178, 826162, 826163, 826164] + [826182 + i for i in range(6)]
for g in order:
    for s in t.rows_where("RewardID", g):
        src = t.raw[s].split("\t")
        it = src[cItem]
        if src[cType] == "3": it_new = str(RW[int(it)])
        elif it and int(it) in ITEM: it_new = str(ITEM[int(it)])
        else: it_new = it
        n1 = src[c_note1]
        if it and int(it) in ITEM: n1 = ITEM_NAMES[ITEM[int(it)]][0]
        sets = {"ID": rowid, "RewardID": RW[g], "ItemID": it_new,
                "ExtParams2": NEW_BOOK if src[cE2] == OLD_BOOK else src[cE2],
                "DisplayOrder": rowid if src[cDO] == src[0] else src[cDO],
                c_note1: n1, c_note2: zh_comment(src[c_note2]) + ("（占位待P4：圣诞铭牌/家具）" if g == 826169 else "")}
        t.clone(s, sets, anchor=anchor); rowid += 1
report[t.name] = t.write(); report["Reward_rows"] = f"16192001~{rowid-1}"

# ---------- Shop ----------
t = Table("Shop__ShopItemCfg"); c_n = t.col("列1"); assert t.hdr[c_n] not in ("IsOn",)
anc = t.find("1602004")
for a, b, n in [(1603001, 1603011, 7), (1602001, 1602011, 4)]:
    for k in range(n):
        s = t.find(a + k); src = t.raw[s].split("\t")
        t.clone(s, {"ID": b + k, "IsOn": 0, "ItemID": ITEM.get(int(src[t.col("ItemID")]), src[t.col("ItemID")]),
                    "ConsumeItem": ITEM.get(int(src[t.col("ConsumeItem")]), src[t.col("ConsumeItem")]),
                    c_n: zh_comment(src[c_n]) + "（圣诞；P3待定先IsOn=0）"}, anchor=anc)
report[t.name] = t.write()

# ---------- Pack ----------
t = Table("Pack__Pack"); c_n = t.col("列1")
anc = t.find(2081007)
for old, new in PACK.items():
    s = t.find(old); src = t.raw[s].split("\t")
    ct = src[t.col("Content")]
    sets = {"ID": new, c_n: zh_comment(src[c_n]) + ("（P1权益号待定，先IsOn=0）" if old == 2081006 else ""),
            "Content": RW[int(ct)] if ct else "",
            "Name": CERT_NAME[0] if old == 2081006 else PACK_NAME[0],
            "Desc": CERT_DESC[0] if old == 2081006 else (PACK_DESC[0] if old <= 2081003 else src[t.col("Desc")])}
    if old == 2081006: sets["IsOn"] = 0
    t.clone(s, sets, anchor=anc)
report[t.name] = t.write()

# ---------- ChainPack ----------
t = Table("Pack__ChainPack"); s = t.find(OLD_CHAIN)
t.clone(s, {"ID": NEW_CHAIN, "Name": PACK_NAME[0], "PackList": "2081101|2081102|2081103",
            "CustomParameters": "5|2081104|0|0|1|120|2081105",
            "备注": "圣诞收藏册每日礼包：克隆920；组合模式三档独立+一键全买2081104；持权益120换2081105（权益号随P1待定）"})
report[t.name] = t.write()

# ---------- ActvOnline ----------
t = Table("ActvOnline__ActvOnline"); s = t.find(OLD_AO)
t.clone(s, {"ID": NEW_AO, "列1": "26圣诞-圣诞收藏册-页签入口（克隆106113；册1081003解锁宿主；TC0 iGame控时未提单；GroupId待第1包!6135合入后填10024；鉴赏证绑定待P1；鉴赏星230024结束回收）",
            "ActvName": BOOK_NAME[0], "ActvDesc": AO_DESC[0], "ContentID": NEW_CHAIN, "ChainPackID": NEW_CHAIN,
            "GroupId": "", "ActivityBoundPacks": "",  # P1 定后补 2081106 并把该包 IsOn 改 1（IsOn=0 的包被导表依赖检查视为不存在）
            "ItemRecycle": "230024,82062012"},
        anchor=len([l for l in t.raw]) - 1 if False else s)
report[t.name] = t.write()

# ---------- Text ----------
t = Table("i18n/Text__Text", hdr_first=("键值",))
def bf_row(key):
    hits = [l for l in t.raw if key in l.split("\t")[0].split("|")]
    return hits[-1].split("\t")
NF = len(bf_row("TXT_Item_Name_230015"))
new_text = []
def add(keys, langs, src=None):
    cells = [keys, "AI", ""] + (list(langs) if langs else src[3:19])
    cells += [""] * (NF - len(cells)); assert len(cells) == NF and len(cells[3:19]) == 16
    for v in cells: assert "\t" not in v and "\n" not in v, v
    new_text.append("\t".join(cells))
for new in ITEM: pass
for old, new in ITEM.items():
    add(f"TXT_Item_Name_{new}", ITEM_NAMES[new])
    add(f"TXT_Item_Desc_{new}", None, bf_row(f"TXT_Item_Desc_{old}"))
for c in range(6):
    for i in range(9):
        cid = card_new(c, i); add(f"TXT_CardGallary_LcName_{cid}|TXT_CardGallary_LcDesc_{cid}", CARDS[c * 9 + i])
    add(f"TXT_CardGallaryGroup_LcName_{G_NEW[c]}", GROUP_NAMES[c]); add(f"TXT_CardGallaryGroup_LcDesc_{G_NEW[c]}", GROUP_DESCS[c])
add(f"TXT_ActvOnline_ActvName_{NEW_AO}|TXT_CardGallaryBook_LcName_{NEW_BOOK}", BOOK_NAME)
add(f"TXT_CardGallaryBook_LcDesc_{NEW_BOOK}", BOOK_DESC)
add(f"TXT_ActvOnline_ActvDesc_{NEW_AO}", AO_DESC)
add(f"TXT_ChainPack_Name_{NEW_CHAIN}|" + "|".join(f"TXT_Pack_Name_{2081101 + k}" for k in range(5)), PACK_NAME)
add("|".join(f"TXT_Pack_Desc_{2081101 + k}" for k in range(3)), PACK_DESC)
add("TXT_Pack_Desc_2081104|TXT_Pack_Desc_2081105", None, bf_row("TXT_Pack_Desc_2081004"))
add("TXT_Pack_Name_2081106", CERT_NAME); add("TXT_Pack_Desc_2081106", CERT_DESC)
existing = {k for l in t.raw for k in l.split("\t")[0].split("|")}
for l in new_text:
    for k in l.split("\t")[0].split("|"): assert k not in existing, k
end = len(t.raw) - 1
while end > 0 and not t.raw[end].strip(): end -= 1
for l in new_text: t.added.append((end, l, False))
report[t.name] = t.write()

print(json.dumps(report, ensure_ascii=False, indent=1)); print("APPLIED" if APPLY else "DRY-RUN")
