# -*- coding: utf-8 -*-
"""万圣福箱换皮 公共工具（沿用周年 anniv_common 的行级安全写法）

铁律：
  1. 按原始文本行做字段替换再 join，绝不 csv 全表重写（会改引号/空列）。
  2. 写盘保 LF（newline="" + "\n".join）。
  3. 写前 assert 目标 ID 不存在；源行缺失直接抛。
  4. Reward 新组 append 到文件尾的连续块，行 id 取全表真 max+1；DisplayOrder = 行 id。
真源：sparse worktree C:\\x3p-wt-hwbox（x3-project，分支 feature/halloween-luckybox-adina-20260924）。
"""
import io, os, sys
sys.stdout.reconfigure(encoding="utf-8")

REPO = os.environ.get("HW_REPO", r"C:\x3p-wt-hwbox\gdconfig")
assert "x3p-wt" in REPO or "x3-project" in REPO, "只许写 x3-project 的 worktree"
P = lambda f: os.path.join(REPO, "tsv", f)


def read(f):
    with io.open(P(f), "r", encoding="utf-8", newline="") as fh:
        return fh.read().split("\n")


def write(f, lines):
    with io.open(P(f), "w", encoding="utf-8", newline="") as fh:
        fh.write("\n".join(lines))


def rows_where(lines, col, val):
    out = []
    for i, ln in enumerate(lines):
        fl = ln.split("\t")
        if len(fl) > col and fl[col] == str(val):
            out.append(i)
    return out


def find_idx(lines, rid, col=0):
    hit = rows_where(lines, col, rid)
    assert hit, "源行缺失: %s (col%d)" % (rid, col)
    return hit[0]


def assert_absent(lines, ids, label, col=0):
    s = set(str(x) for x in ids)
    for ln in lines:
        fl = ln.split("\t")
        if len(fl) > col and fl[col] in s:
            raise AssertionError("%s 已存在: %s" % (label, fl[col]))


def max_id(lines, col=0):
    mx = 0
    for ln in lines:
        fl = ln.split("\t")
        if len(fl) > col and fl[col].isdigit():
            mx = max(mx, int(fl[col]))
    return mx


def insert_after(lines, anchor_idx, new_rows):
    lines[anchor_idx + 1:anchor_idx + 1] = new_rows


def append_tail(lines, new_rows):
    tail = lines.pop() if lines and lines[-1] == "" else None
    lines.extend(new_rows)
    if tail is not None:
        lines.append(tail)


def clone_row(lines, src_id, new_id, sets=None, col=0):
    """返回克隆后的行字符串；sets={列号: 新值}"""
    r = lines[find_idx(lines, src_id, col)].split("\t")
    r = list(r)
    r[col] = str(new_id)
    for c, v in (sets or {}).items():
        while len(r) <= c:
            r.append("")
        r[c] = str(v)
    return "\t".join(r)


def clone_reward_group(lines, src_g, dst_g, seq, item_map=None, note_map=None):
    """克隆 Reward 组（col1=RewardID）。item_map={旧ItemID:(新ItemID,新中文名)}；
    note_map=[(旧词,新词)] 作用于备注列 4/11；DisplayOrder(14) = 新行 id。返回 (新行, 新seq)"""
    src = [ln.split("\t") for ln in lines
           if len(ln.split("\t")) > 1 and ln.split("\t")[1] == str(src_g)]
    assert src, "源组空: %s" % src_g
    out = []
    for r in src:
        r = list(r)
        r[0] = str(seq)
        r[1] = str(dst_g)
        if item_map and r[3] in item_map:
            nid, nname = item_map[r[3]]
            r[3] = nid
            if len(r) > 4:
                r[4] = nname
        for c in (4, 11):
            if note_map and len(r) > c and r[c]:
                for a, b in note_map:
                    r[c] = r[c].replace(a, b)
        if len(r) > 8 and not r[8]:
            r[8] = "10000"
        if len(r) > 14:
            r[14] = str(seq)
        out.append("\t".join(r))
        seq += 1
    return out, seq


def assert_reward_group_sane(lines, groups):
    groups = set(str(g) for g in groups)
    buckets = {}
    for ln in lines:
        fl = ln.split("\t")
        if len(fl) > 14 and fl[1] in groups:
            buckets.setdefault(fl[1], []).append(fl)
    assert set(buckets) == groups, "组缺失: %s" % (groups - set(buckets))
    for g, rows in buckets.items():
        orders = [r[14] for r in rows]
        assert len(set(orders)) == len(orders), "组%s DisplayOrder 重复" % g
        ids = sorted(int(r[0]) for r in rows)
        assert ids == list(range(ids[0], ids[0] + len(ids))), "组%s 行id 不连续" % g
        assert all(r[8] for r in rows), "组%s DropPara 空" % g
    return True


# ---------- 万圣福箱池1 常量（号段 2026-09-24 三分支 dev/dev_festival/dev_festival_10 并集查空） ----------
KEY, MEDAL = "1234", "1235"                    # 万圣夜钥匙 / 万圣纪念勋章（对位 1226 / 1227）
HUB = "149"                                     # ActvGroup 万圣狂欢（对位 148）
SKIN_LEG, SKIN_SUP = "102203", "102204"         # 阿迪娜 传奇 / 至尊（对位 104302 / 104303）
IT_SKIN, IT_COMP, IT_FRAME = "5302203", "5302211", "5302212"   # 基础皮道具 / 至尊组件 / 头像框组件
IT_T_RAD, IT_T_GOLD, IT_T_SILV = "82024", "82025", "82026"      # 头衔道具 璀璨/黄金/白银（对位 82012/82014/82015）
T_RAD, T_GOLD, T_SILV = "114", "115", "116"     # PlayerTitle（对位 108/110/111）
FRAME = "10096"                                 # AvatarFrame（对位 10094）

ITEM_MAP = {
    "1226": (KEY, "万圣夜钥匙"),
    "1227": (MEDAL, "万圣纪念勋章"),
    "5304302": (IT_SKIN, "月蚀猎装·阿迪娜（基础皮肤·可穿）"),
    "5304311": (IT_COMP, "月蚀猎装·高级皮肤（至尊套装组件）"),
    "5304312": (IT_FRAME, "月蚀猎装·主题头像框"),
    "82012": (IT_T_RAD, "月蚀·璀璨冠（头衔）"),
    "82014": (IT_T_GOLD, "月蚀·黄金冠（头衔）"),
    "82015": (IT_T_SILV, "月蚀·白银冠（头衔）"),
}
NOTE_MAP = [("26周年庆", "26万圣节"), ("周年", "万圣"), ("鎏金纪年", "月蚀猎装"), ("凌霜", "阿迪娜"),
            ("星辉", "月蚀"), ("26马戏节活动", "26万圣节")]
