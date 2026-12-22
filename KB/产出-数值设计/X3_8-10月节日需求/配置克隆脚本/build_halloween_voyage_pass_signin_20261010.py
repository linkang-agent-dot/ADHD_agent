# -*- coding: utf-8 -*-
"""万圣：大富翁通行证 4 期 + 签到 1 期（用户 2026-10-10 拍板）。
通行证：克隆周年巡游通行证 W4（BPScore 2262 / 奖励树 169 / Pack 130076-77 / AO 102261），
  每期 20 级行照抄树 169 的奖励组，只有 Lv1 至尊轨指新组：
  P1 夜玫瑰 63461=罗盘×7+夜玫瑰[偷笑]15487 / P2 哈妮 63462=罗盘×7+哈妮[嘘~]15486 / P3 露娜 63463、P4 阿迪娜 63464=罗盘×7
  （树 169 的 Lv1 至尊组 63441 带海盗表情，不能复用）
签到：克隆周年签到 W3（AO 101409 / ActvLogin 1409），7 天，第1-6天万圣夜钥匙1234×1、第7天×3+南瓜灯[不给糖就捣蛋]15485。
号段 2026-10-10 在 dev/df/qa/master + 全部本地 feature 分支实查为空。
用法：python 本脚本 <worktree根>
"""
import io, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WT = sys.argv[1]

def load(rel):
    p = os.path.join(WT, "gdconfig", "tsv", rel)
    raw = io.open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl); tr = lines[-1] == ""
    if tr: lines = lines[:-1]
    hi = next(i for i, l in enumerate(lines[:200]) if l.split("\t")[0] == "ID")  # Pack 表头约 92 行
    return p, [l.split("\t") for l in lines], nl, tr, hi

def save(p, rows, nl, tr, label):
    io.open(p + ".tmp", "w", encoding="utf-8", newline="").write(nl.join("\t".join(r) for r in rows) + (nl if tr else ""))
    os.replace(p + ".tmp", p); print("  %-48s %s" % (os.path.basename(p), label))

def idx(rows, key, col=0):
    for i, r in enumerate(rows):
        if len(r) > col and r[col] == key: return i
    raise KeyError(key)

PERIODS = [  # (期, 角色, AO, CID, 奖励树, 高级包, 至尊包, Lv1至尊组, 表情item, 表情名)
    ("P1", "夜玫瑰", "102263", "2265", "171", "130101", "130102", "63461", "15487", "偷笑（表情）"),
    ("P2", "哈妮",   "102264", "2266", "172", "130103", "130104", "63462", "15486", "嘘~（表情）"),
    ("P3", "露娜",   "102265", "2267", "173", "130105", "130106", "63463", None, None),
    ("P4", "阿迪娜", "102266", "2268", "174", "130107", "130108", "63464", None, None),
]
KEY = "1234"  # 万圣夜钥匙

# ---------- 1. Reward ----------
p, rows, nl, tr, hi = load("Reward__Reward.tsv")
used_row = {r[0] for r in rows[hi+1:] if r}; used_grp = {r[1] for r in rows[hi+1:] if len(r) > 1}
ncol = len(rows[idx(rows, "16106140")])
for g in ["63461", "63462", "63463", "63464", "62905", "62906"]: assert g not in used_grp, "Reward组被占 " + g
def rrow(rid, grp, item, name, cnt, memo):
    assert rid not in used_row, "Reward行撞车 " + rid; used_row.add(rid)
    r = [""] * ncol; r[0], r[1], r[2], r[3], r[4], r[5], r[7], r[8], r[11], r[14] = rid, grp, "1", item, name, str(cnt), "1", "10000", memo, rid
    return r
rid = 16107220; new = []
for per, who, ao, cid, tree, pk9, pk19, g, emo, ename in PERIODS:
    new.append(rrow(str(rid), g, "1057", "航海罗盘", 7, f"26万圣-大富翁通行证{per}{who}-Lv1至尊")); rid += 1
    if emo: new.append(rrow(str(rid), g, emo, ename, 1, f"26万圣-大富翁通行证{per}{who}-Lv1至尊")); rid += 1
new.append(rrow(str(rid), "62905", KEY, "万圣夜钥匙", 1, "26万圣-签到第1-6天")); rid += 1
new.append(rrow(str(rid), "62906", KEY, "万圣夜钥匙", 3, "26万圣-签到第7天")); rid += 1
new.append(rrow(str(rid), "62906", "15485", "不给糖就捣蛋（表情）", 1, "26万圣-签到第7天")); rid += 1
assert rid - 1 <= 16107237
at = idx(rows, "16107196") + 1 if "16107196" in used_row else len(rows)
rows[at:at] = new
save(p, rows, nl, tr, f"+{len(new)} 行（16107220-{rid-1}）")

# ---------- 2. BattlePassScoreReward：4 棵树，各 20 行照抄树 169 ----------
p, rows, nl, tr, hi = load("ActvBattlePassScore__BattlePassScoreReward.tsv")
used_g = {r[1] for r in rows[hi+1:] if len(r) > 1}; used_i = {r[0] for r in rows[hi+1:] if r}
tpl = sorted([r for r in rows[hi+1:] if len(r) > 1 and r[1] == "169"], key=lambda r: int(r[2]))  # 表里树169行序是乱的(16-20级在前)
assert len(tpl) == 20 and [r[2] for r in tpl] == [str(i) for i in range(1, 21)], "树169应为1-20级"
new = []
for per, who, ao, cid, tree, pk9, pk19, g, emo, ename in PERIODS:
    assert tree not in used_g, "奖励树被占 " + tree
    for k, src in enumerate(tpl, start=1):
        r = list(src); r[0] = str(int(tree) * 100 + k); assert r[0] not in used_i; r[1] = tree
        if k == 1: r[6] = g
        new.append(r)
rows.extend(new); save(p, rows, nl, tr, "新增树 171-174 各 20 行（Lv1 至尊轨换新组）")

# ---------- 3. BattlePassScore ----------
p, rows, nl, tr, hi = load("ActvBattlePassScore__BattlePassScore.tsv")
used = {r[0] for r in rows[hi+1:] if r}; t = rows[idx(rows, "2262")]; new = []
for per, who, ao, cid, tree, pk9, pk19, g, emo, ename in PERIODS:
    assert cid not in used; r = list(t); r[0], r[1], r[4], r[5] = cid, f"26万圣节-大富翁通行证-{per} {who}", f"{pk9}|{pk19}", tree; new.append(r)
at = idx(rows, "2264") + 1; rows[at:at] = new; save(p, rows, nl, tr, "新建 BP 2265-2268")

# ---------- 4. Pack ----------
p, rows, nl, tr, hi = load("Pack__Pack.tsv")
used = {r[0] for r in rows[hi+1:] if r}; t9 = rows[idx(rows, "130076")]; t19 = rows[idx(rows, "130077")]; new = []
for per, who, ao, cid, tree, pk9, pk19, g, emo, ename in PERIODS:
    for pid, tp, lv in ((pk9, t9, "高级"), (pk19, t19, "至尊")):
        assert pid not in used; r = list(tp); r[0], r[2] = pid, f"万圣大富翁-{lv}通行证-{per} {who}"; new.append(r)
at = idx(rows, "130085") + 1 if "130085" in used else idx(rows, "130077") + 1
rows[at:at] = new; save(p, rows, nl, tr, "新建 Pack 130101-130108")

# ---------- 5. ActvOnline：4 个通行证 AO + 签到 AO + 万圣累充白名单 ----------
p, rows, nl, tr, hi = load("ActvOnline__ActvOnline.tsv")
used = {r[0] for r in rows[hi+1:] if r}; H = rows[hi]; W = H.index("RechargePointPackWhitelist"); G = H.index("GroupId")
t = rows[idx(rows, "102261")]; new = []
for per, who, ao, cid, tree, pk9, pk19, g, emo, ename in PERIODS:
    assert ao not in used; r = list(t)
    r[0], r[1], r[3], r[4], r[G] = ao, f"26万圣节-大富翁通行证-{per} {who}(随大富翁{per}同窗;克隆周年W4 102261)", "参与万圣巡航，解锁通行证豪华奖励！", cid, "149"
    new.append(r)
s = list(rows[idx(rows, "101409")]); assert "101410" not in used
s[0], s[1], s[2], s[3], s[4], s[G] = "101410", "26万圣节-签到W1(第7天送南瓜灯表情)", "万圣签到", "活动期间每日登录，连续签到 7 天赢取万圣专属表情！", "1410", "149"
s[H.index("TopResource")] = KEY
new.append(s)
at = idx(rows, "102262") + 1; rows[at:at] = new
packs = [x for pr in PERIODS for x in (pr[5], pr[6])]
for aid in ("100614", "100660"):
    i = idx(rows, aid); wl = [x for x in rows[i][W].split("|") if x]
    add = [x for x in packs if x not in wl]; rows[i][W] = "|".join(wl + add)
    print(f"    白名单 {aid}: {len(wl)} → {len(wl)+len(add)}")
save(p, rows, nl, tr, "新建 AO 102263-66 + 签到 101410 + 白名单+8")

# ---------- 6. ActvLogin ----------
p, rows, nl, tr, hi = load("ActvLogin__ActvLogin.tsv")
used = {r[0] for r in rows[hi+1:] if r}; src = [r for r in rows[hi+1:] if len(r) > 1 and r[1] == "1409"]
assert len(src) == 7; new = []
for k, s in enumerate(src, start=1):
    r = list(s); r[0] = str(489 + k); assert r[0] not in used
    r[1], r[4], r[7] = "1410", "万圣夜钥匙", "62906" if k == 7 else "62905"
    r[-1] = f"26万圣签到W1-第{k}天" + ("(钥匙×3+南瓜灯表情)" if k == 7 else "")
    new.append(r)
at = idx(rows, "489") + 1; rows[at:at] = new; save(p, rows, nl, tr, "签到 CID1410 七天（行 490-496）")
print("DONE")
