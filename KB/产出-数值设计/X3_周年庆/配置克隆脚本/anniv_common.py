# -*- coding: utf-8 -*-
"""周年庆换皮 公共工具（沿用马戏节 circus_batch* 的行级安全写法）

铁律（每条都是踩过的坑）：
  1. 只做「按原始文本行做字段替换再 join」，绝不 csv 全表重写（会改引号/空列，导表 gate 会 mismatch）。
  2. 写盘保 LF（newline="" + "\n".join）。
  3. 写前 assert 目标 ID 不存在；源行缺失直接抛。
  4. Reward 新组一律 append 到文件尾的**连续块**，seq 取全表真 max+1。
"""
import io, os, sys
sys.stdout.reconfigure(encoding="utf-8")

REPO = os.environ.get("X3_GDCONFIG_REPO", "C:/x3/gdconfig-anniv-blockB")
P = lambda f: REPO + "/tsv/" + f


def read(f):
    with io.open(P(f), "r", encoding="utf-8", newline="") as fh:
        return fh.read().split("\n")


def write(f, lines):
    with io.open(P(f), "w", encoding="utf-8", newline="") as fh:
        fh.write("\n".join(lines))


def find_idx(lines, rid, col=0):
    for i, ln in enumerate(lines):
        fl = ln.split("\t")
        if len(fl) > col and fl[col] == str(rid):
            return i
    raise AssertionError("源行缺失: %s (col%d)" % (rid, col))


def assert_absent(lines, ids, label, col=0):
    s = set(str(x) for x in ids)
    for ln in lines:
        fl = ln.split("\t")
        if len(fl) > col and fl[col] in s:
            raise AssertionError("%s 已存在: %s" % (label, fl[col]))


def reward_seq(lines):
    """Reward 表新行 id 起点 = 全表真 max+1"""
    mx = 0
    for ln in lines:
        fl = ln.split("\t")
        if fl and fl[0].isdigit():
            mx = max(mx, int(fl[0]))
    return mx + 1


def append_block(f, lines, out):
    """把 out（已 join 好的行）追加到文件尾，保留原尾部空行"""
    tail = lines.pop() if lines and lines[-1] == "" else None
    lines.extend(out)
    if tail is not None:
        lines.append(tail)
    write(f, lines)


def clone_reward_group(lines, src_g, dst_g, seq, item_map=None, note=None):
    """克隆 Reward 组；item_map={旧ItemID:(新ItemID,新中文名)}；返回 (新行list, 新seq)"""
    src = [ln.split("\t") for ln in lines
           if len(ln.split("\t")) > 1 and ln.split("\t")[1] == str(src_g)]
    assert src, "源组空: %s" % src_g
    out = []
    for r in src:
        r = list(r)
        old = r[0]
        r[0] = str(seq)
        r[1] = str(dst_g)
        if item_map and r[3] in item_map:
            nid, nname = item_map[r[3]]
            r[3] = nid
            if len(r) > 4 and r[4]:
                r[4] = nname
        for j in range(4, len(r)):
            if r[j] == old:
                r[j] = str(seq)
            elif note and ("深海" in r[j] or "马戏" in r[j] or "夏日" in r[j]):
                r[j] = note
        out.append("\t".join(r))
        seq += 1
    return out, seq


def new_reward_group(lines, tpl_row_id, dst_g, seq, items):
    """从零建一个 Reward 组（不是克隆现成组）。items = [(ItemID, 中文名, 数量), ...]

    ★ 存在的理由（2026-08-24 踩坑）：手搓「拿一行当模板复制 N 次」会让 N 行共用模板的
      `DisplayOrder` → 导表直接抛 `rewardID:xxx DisplayOrder 重复`（reward_def.py 硬校验）。
      `clone_reward_group` 之所以没事，是因为它靠「旧值 == 旧行id 就重写成新 seq」顺手带对了。
      本函数把这条规则显式化：**DisplayOrder 一律写成新行 id**（全表惯例，组内天然唯一）。
      连带满足 must-check「Reward 三铁律」：组内行 id 连续 + DropPara 必填 + DisplayOrder 唯一。
    """
    tpl = list(lines[find_idx(lines, tpl_row_id)].split("\t"))
    out = []
    for item_id, name, num in items:
        r = list(tpl)
        r[0] = str(seq)
        r[1] = str(dst_g)
        r[3] = str(item_id)
        if len(r) > 4:
            r[4] = name
        r[5] = str(num)
        if len(r) > 8 and not r[8]:
            r[8] = "10000"          # DropPara 必填（must-check 铁律②）
        if len(r) > 14:
            r[14] = str(seq)        # ★DisplayOrder = 行 id
        out.append("\t".join(r))
        seq += 1
    return out, seq


def assert_reward_group_sane(lines, groups):
    """收工自查：组内 DisplayOrder 唯一 + 行 id 连续 + DropPara 非空"""
    buckets = {}
    for ln in lines:
        fl = ln.split("\t")
        if len(fl) > 14 and fl[1] in groups:
            buckets.setdefault(fl[1], []).append(fl)
    for g, rows in buckets.items():
        orders = [r[14] for r in rows]
        assert len(set(orders)) == len(orders), "组%s DisplayOrder 重复: %s" % (g, orders)
        ids = sorted(int(r[0]) for r in rows)
        assert ids == list(range(ids[0], ids[0] + len(ids))), "组%s 行id 不连续: %s" % (g, ids)
        empty = [r[0] for r in rows if len(r) > 8 and not r[8]]
        assert not empty, "组%s DropPara 空: %s" % (g, empty)
    return True


# ---------- i18n ----------
def i18n_load():
    lines = read("i18n/Text__Text.tsv")
    existing = set()
    for ln in lines:
        if ln:
            existing.update(ln.split("\t", 1)[0].split("|"))
    return lines, existing


def i18n_langs_of(lines, key):
    for ln in lines:
        if ln and key in ln.split("\t", 1)[0].split("|"):
            return ln.split("\t")[3:19]
    return None


class I18n(object):
    def __init__(self):
        self.lines, self.existing = i18n_load()
        self.rows = []

    def langs_of(self, key):
        # ★先查本批次待写队列，再查已落盘的行。
        #   2026-08-24 踩过：同一批次里刚 add 的 key 立刻被 langs_of 引用（活动名 → RuleTips 标题
        #   复用同一串 16 语），只查 self.lines 会返回 None → 下游 len(None) 崩，而且此时
        #   tsv 已经写了一半、i18n 一条没写，得手工补跑。
        for r in self.rows:
            if key in r.split("\t", 1)[0].split("|"):
                return r.split("\t")[3:19]
        return i18n_langs_of(self.lines, key)

    def add(self, key, l16):
        assert key not in self.existing, "i18n key 已存在: " + key
        assert len(l16) == 16, "必须 16 语: " + key
        self.rows.append("\t".join([key, "AI", ""] + list(l16) + [""] * 8))
        self.existing.add(key)

    def add2(self, key, cn, en):
        """只给 cn/en，其余 14 语留空 —— 收口走 x3-translation-automatic 补全"""
        self.add(key, [cn, en] + [""] * 14)

    def flush(self):
        if not self.rows:
            print("i18n: 0 key")
            return
        append_block("i18n/Text__Text.tsv", self.lines, self.rows)
        print("i18n OK: %d key" % len(self.rows))


# ---------- 周年庆常量 ----------
ANNIV = "周年"
# 核心货币（本 agent 分配，块A 必须沿用；见 _周年庆_ID台账.md）
IT_KEY   = "1226"   # 周年庆典券 = 福箱开箱钥匙（对位马戏 1209）
IT_MEDAL = "1227"   # 周年纪念勋章 = 集市兑换币（对位马戏 1210）
IT_HUNT  = "1228"   # 周年寻宝券 = 外圈内圈/挖孔燃料（对位马戏 1207）
IT_INVIT = "1229"   # 周年邀请函（对位马戏 1213）
GROUP    = "148"    # ActvGroup 周年狂欢 主 hub
# ⚠️ 2026-08-24 改号：原定 146，但 dev 合进 dev_festival(74da3fa8) 后 **146 = 「尼罗航行」**。
#    教训＝只在 dev_festival 上扫空闲不够，dev 会往回合并，两个分支都空才算空
#    （查号工具 KB\方法论\tools\x3_id_crossbranch_check.py）。147 归块A 做大富翁子 hub。

# Reward 里做道具替换用
MAP_KEY   = {"1209": (IT_KEY,   "周年庆典券")}
MAP_MEDAL = {"1210": (IT_MEDAL, "周年纪念勋章")}
MAP_HUNT  = {"1207": (IT_HUNT,  "周年寻宝券")}
MAP_ALL   = dict(MAP_KEY); MAP_ALL.update(MAP_MEDAL); MAP_ALL.update(MAP_HUNT)
