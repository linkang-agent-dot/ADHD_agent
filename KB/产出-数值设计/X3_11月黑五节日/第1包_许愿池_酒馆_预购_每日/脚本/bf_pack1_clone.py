# -*- coding: utf-8 -*-
"""11 月黑五 · 第 1 包：许愿池 / 最佳酒馆 / 每日礼包 P1 / 预购连锁（占位）—— 克隆万圣 df 现状（数值 1:1）。

克隆源（feature/festival-202611 基线 = dev_festival d2630d87ef4）：
  许愿池   AO 105016 · WishingPool 5016 · 奖池组 108（行 10800-10805）· 阶段组 103 共用 · 礼包 1002001 共用
  最佳酒馆 AO 10071707 · ContentID 725 · ScoreMulti 7251-7257 · ScoreGroup 72511-72574 · 阶段奖 786060-063 · 总榜 131/阶段榜 601-607 共用
  每日礼包 AO 103012 · ActvPack 3008 · Pack 800035-039 · 日包奖 40525 · 买满大奖 40625 · DailyReward 16205 共用
  预购连锁 AO 106910 · ChainPack 860 · Pack 19400-19403 · 奖励 15921900-903 · 规则 15035
新号 2026-10-16 跨 95 条分支（dev/qa/master/dev_festival*/近一月 feature/*）+ 本 worktree 并集查空。
万圣主题道具：1234 万圣夜钥匙 → 1242 黑五钥匙（1:1，P1 开箱同段）；1214 庆典弹珠（预购 D14 档）→ 1242 占位；81001 南瓜灯岬 → 保留占位（11 月主城皮未做）。
铁律：按原始文本行改字段再 join；保 LF；写前断言目标号不存在、源行必须存在；Reward 行 id 用本案专用段 16121000-16121099。
用法: python bf_pack1_clone.py
"""
import io, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\x3-wt-bf202611\gdconfig"
REPO = os.path.join(ROOT, "tsv")
P = lambda f: os.path.join(REPO, f)


def read(f):
    return io.open(P(f), encoding="utf-8", newline="").read().split("\n")


def write(f, L):
    io.open(P(f), "w", encoding="utf-8", newline="").write("\n".join(L))


def idx(L, key, col=0):
    hit = [i for i, ln in enumerate(L) if len(ln.split("\t")) > col and ln.split("\t")[col] == str(key)]
    assert len(hit) == 1, "源行 %s c%d 命中 %d" % (key, col, len(hit))
    return hit[0]


def absent(L, ids, label, col=0):
    s = set(str(x) for x in ids)
    bad = [ln.split("\t")[col] for ln in L if len(ln.split("\t")) > col and ln.split("\t")[col] in s]
    assert not bad, "%s 已存在: %s" % (label, bad[:5])


def row(L, key, col=0):
    return list(L[idx(L, key, col)].split("\t"))


def put(r, sets):
    for c, v in sets.items():
        assert c < len(r), "列越界 %d/%d" % (c, len(r))
        r[c] = str(v)
    return "\t".join(r)


def ins_after(L, i, rows):
    L[i + 1:i + 1] = rows


TXT = [("26万圣节", "26黑五节"), ("万圣夜钥匙", "黑五钥匙"), ("万圣主城皮肤", "黑五主城皮肤(占位)"), ("万圣预购", "黑五预购"),
       ("万圣三周", "黑五三周"), ("万圣每日礼包", "黑五每日礼包"), ("万圣酒馆", "黑五酒馆"), ("万圣许愿池", "黑五许愿池"),
       ("万圣节", "黑五节"), ("万圣", "黑五"), ("段1段3共用", "P1"), ("段1+段3共用", "P1")]


def txt(s):
    for a, b in TXT:
        s = s.replace(a, b)
    return s


# ---------------------------------------------------------------- 号段
HUB = "168"
KEY = "1242"
ITEM_MAP = {"1234": KEY, "1214": KEY}       # 1214 → 1242 仅预购 D14 档，占位
AO_WISH, AO_TAV, AO_DAILY, AO_PRE = "105017", "10071708", "103015", "106911"
WISH_CID, WISH_RG = "5017", "109"
TAV_CID = "727"
DAILY_CID = "3011"
PRE_CHAIN = "876"
RULE_PRE = "16075"
RW_SEQ0 = 16121000
GMAP = {"40525": "40528", "40625": "40628",
        "786060": "786064", "786061": "786065", "786062": "786066", "786063": "786067",
        "15921900": "15921904", "15921901": "15921905", "15921902": "15921906", "15921903": "15921907"}
PACK_DAILY = dict(zip(["800035", "800036", "800037", "800038", "800039"], ["800050", "800051", "800052", "800053", "800054"]))
PACK_PRE = dict(zip(["19400", "19401", "19402", "19403"], ["19404", "19405", "19406", "19407"]))
report = []

# ---------------------------------------------------------------- 1. RuleTips（预购规则文本带「万圣」，克隆一条）
f = "RuleTips__RuleTips.tsv"; L = read(f)
absent(L, [RULE_PRE], "RuleTips")
r = row(L, "15035"); r[0] = RULE_PRE
r[3] = r[3].replace("万圣预购礼包", "黑五预购礼包").replace("万圣主城皮肤", "黑五主城皮肤").replace("活动开启3天后领取第一批补给，7天后领取第二周补给，14天后领取第三周补给",
                                                                                  "活动开启3天后领取第一批补给，7天后领取第二周补给，14天后领取第三周补给")
assert "万圣" not in r[3]
ins_after(L, idx(L, "16074"), ["\t".join(r)])
write(f, L)
report.append("RuleTips +1：%s（预购）" % RULE_PRE)

# ---------------------------------------------------------------- 2. Reward
f = "Reward__Reward.tsv"; L = read(f)
absent(L, GMAP.values(), "Reward 组", col=1)
absent(L, range(RW_SEQ0, RW_SEQ0 + 100), "Reward 行 id 段")
seq = RW_SEQ0; out = []; ph = []
for s, d in GMAP.items():
    src = [ln.split("\t") for ln in L if len(ln.split("\t")) > 1 and ln.split("\t")[1] == s]
    assert src, "源奖励组空 %s" % s
    for r in src:
        r = list(r); r[0], r[1] = str(seq), d
        if r[3] in ITEM_MAP:
            if r[3] == "1214":
                ph.append("Reward 组 %s（预购 D14 档）1214 庆典弹珠×%s → 1242 黑五钥匙×%s 占位" % (d, r[5], r[5]))
            r[3] = ITEM_MAP[r[3]]
        if r[3] == "81001":
            ph.append("Reward 组 %s（预购 D0 档）81001 南瓜灯岬（万圣主城皮）占位，等 11 月主城皮道具" % d)
        if len(r) > 4 and r[4]:
            r[4] = txt(r[4])
        if len(r) > 14:
            r[14] = str(seq)
        out.append("\t".join(r)); seq += 1
tail = L.pop() if L and L[-1] == "" else None
L.extend(out)
if tail is not None:
    L.append(tail)
write(f, L)
report.append("Reward +%d 组 / %d 行（行 id %d-%d）" % (len(GMAP), len(out), RW_SEQ0, seq - 1))

# ---------------------------------------------------------------- 3. 许愿池
f = "ActvWishingPool__ActvWishingPool.tsv"; L = read(f)
absent(L, [WISH_CID], "WishingPool")
r = row(L, "5016"); assert r[2] == "108" and r[3] == "103" and r[5] == "1002001", r
ins_after(L, idx(L, "5016"), [put(r, {0: WISH_CID, 2: WISH_RG, 7: "DK_img_Activity_anniv_wishpool_fountain"})])
write(f, L)
f = "ActvWishingPool__ActvWishingPoolReward.tsv"; L = read(f)
absent(L, [str(10900 + i) for i in range(6)], "WishingPoolReward")
absent(L, [WISH_RG], "WishingPoolReward 组", col=1)
src = [ln.split("\t") for ln in L if len(ln.split("\t")) > 1 and ln.split("\t")[1] == "108"]
assert len(src) == 6
rows = []
for c in src:
    c = list(c); c[0] = str(int(c[0]) - 10800 + 10900); c[1] = WISH_RG
    if c[2] == "1234":
        c[2] = KEY; c[3] = "黑五钥匙"
    rows.append("\t".join(c))
ins_after(L, max(idx(L, x) for x in ("10805",)), rows)
write(f, L)
report.append("许愿池：WishingPool %s · 奖池组 %s（10900-10905，1234→1242）· 阶段组 103 / 礼包 1002001 共用" % (WISH_CID, WISH_RG))

# ---------------------------------------------------------------- 4. 最佳酒馆
f = "ActvScore__ActvScoreMulti.tsv"; L = read(f)
src_ids = [str(7251 + i) for i in range(7)]; new_ids = [str(7271 + i) for i in range(7)]
absent(L, new_ids, "ScoreMulti")
rows = []
for s, n in zip(src_ids, new_ids):
    r = row(L, s); assert r[2] == "725" and r[6] == s, r
    rows.append(put(r, {0: n, 1: "26黑五节-跨服酒馆", 2: TAV_CID, 6: n}))
ins_after(L, idx(L, "7257"), rows)
write(f, L)
f = "ActvScore__ActvScoreGroup.tsv"; L = read(f)
src = [ln.split("\t") for ln in L if len(ln.split("\t")) > 1 and ln.split("\t")[1] in src_ids]
assert len(src) == 28, len(src)
new = []
for c in src:
    c = list(c); c[0] = str(int(c[0]) + 200); c[1] = str(int(c[1]) + 20); c[3] = GMAP[c[3]]; c[4] = txt(c[4])
    new.append("\t".join(c))
absent(L, [x.split("\t")[0] for x in new], "ScoreGroup")
ins_after(L, idx(L, "72574"), new)
write(f, L)
report.append("最佳酒馆：ContentID %s · ScoreMulti %s-%s · ScoreGroup %s-%s · 阶段奖 786064-067（1234→1242）· 榜 131/601-607 共用" %
              (TAV_CID, new_ids[0], new_ids[-1], new[0].split("\t")[0], new[-1].split("\t")[0]))

# ---------------------------------------------------------------- 5. 每日礼包 + 预购 Pack / ActvPack / ChainPack
f = "Pack__Pack.tsv"; L = read(f)
absent(L, list(PACK_DAILY.values()) + list(PACK_PRE.values()), "Pack")
rows = []
for s, n in PACK_DAILY.items():
    r = row(L, s); assert r[13] == "40525", r[13]
    rows.append(put(r, {0: n, 2: txt(r[2]), 13: GMAP["40525"], 35: txt(r[35])}))
ins_after(L, idx(L, "800039"), rows)
rows = []
for s in ("19400", "19401", "19402", "19403"):
    r = row(L, s); g = r[13]; assert g in GMAP, g
    rows.append(put(r, {0: PACK_PRE[s], 2: txt(r[2]), 13: GMAP[g], 35: txt(r[35]), 36: txt(r[36])}))
ins_after(L, idx(L, "19403"), rows)
write(f, L)
f = "ActvPack__ActvPack.tsv"; L = read(f)
absent(L, [DAILY_CID], "ActvPack")
r = row(L, "3008"); assert r[2] == "800035|800036|800037|800038|800039" and r[3] == "40625"
ins_after(L, idx(L, "3008"), [put(r, {0: DAILY_CID, 2: "|".join(PACK_DAILY.values()), 3: GMAP["40625"]})])
write(f, L)
f = "Pack__ChainPack.tsv"; L = read(f)
absent(L, [PRE_CHAIN], "ChainPack")
r = row(L, "860"); assert r[4] == "19400|19403|19401|19402" and r[7] == "9|0|72|168|288", (r[4], r[7])
ins_after(L, idx(L, "860"), [put(r, {0: PRE_CHAIN, 1: "黑五预购连锁", 4: "|".join(PACK_PRE[x] for x in r[4].split("|")), 7: "9|0|72|168|336",
                                      9: "黑五预购连锁(11月第1包):ActvType88,mode9=活动开始后N小时逐档解锁;D0付费$99.99(主城皮占位)→D3/D7/D14免费(336h=11-20对齐段3)"})])
write(f, L)
report.append("每日礼包 P1：ActvPack %s · Pack %s · 日包奖 40528 / 买满 40628（1234→1242）" % (DAILY_CID, "-".join([min(PACK_DAILY.values()), max(PACK_DAILY.values())])))
report.append("预购：ChainPack %s（9|0|72|168|336）· Pack 19404-19407 · 奖励 15921904-907 · 规则 %s" % (PRE_CHAIN, RULE_PRE))

# ---------------------------------------------------------------- 6. ActvOnline 四行（挂 hub 168）
f = "ActvOnline__ActvOnline.tsv"; L = read(f)
absent(L, [AO_WISH, AO_TAV, AO_DAILY, AO_PRE], "ActvOnline")
r = row(L, "105016"); assert (r[4], r[33], r[38]) == ("5016", "1234", "149")
L.insert(idx(L, "105016") + 1, put(r, {0: AO_WISH, 1: "26黑五节-许愿池(跨服;P1 D0-D6;奖池组109=黑五钥匙1242)", 2: "许愿池",
                                        3: "在黑五许愿池许下心愿！每日可许愿3次，连续许愿额外赠礼！", 4: WISH_CID,
                                        21: "DK_img_Activity_anniversary_icon_6", 22: "DK_img_Activity_anniv_wishpool_bg", 33: KEY, 38: HUB}))
r = row(L, "10071707"); assert (r[4], r[33], r[38], r[20]) == ("725", "1234", "149", "131")
L.insert(idx(L, "10071707") + 1, put(r, {0: AO_TAV, 1: "26黑五节-黑五酒馆(跨服,D0-D9=11-06~11-15)", 2: "黑五酒馆",
                                          3: "参与黑五节活动，为你的酒馆赢得声誉！", 4: TAV_CID,
                                          21: "DK_img_Activity_Thanksgiving_icon_4", 22: "DK_img_Activity_Thanksgiving_bg_7", 33: KEY, 38: HUB}))
r = row(L, "103012"); assert (r[4], r[38], r[42]) == ("3008", "149", "16205")
L.insert(idx(L, "103012") + 1, put(r, {0: AO_DAILY, 1: "26黑五节-每日礼包P1(D0-D6=11-06~11-12)", 2: "黑五每日礼包",
                                        3: "黑五期间每日超值礼包，买满5日更有豪华大奖！", 4: DAILY_CID,
                                        21: "DK_img_Activity_Thanksgiving_icon_1", 22: "DK_img_Activity_Thanksgiving_bg_4", 38: HUB}))
r = row(L, "106910"); assert (r[4], r[13], r[31], r[38]) == ("860", "15035", "860", "149")
L.insert(idx(L, "106910") + 1, put(r, {0: AO_PRE, 1: "26黑五节-预购连锁(ActvType88;全程D0-D20;占位:D0主城皮=万圣81001待换)", 2: "黑五预购",
                                        3: "预购即得黑五主城皮肤，之后按天领取补给！", 4: PRE_CHAIN, 13: RULE_PRE, 31: PRE_CHAIN, 38: HUB}))
# 累充白名单（P1 累充 AO 100652 c49）：补本包付费包 + 跨节日共用的许愿礼包 1002001
i = idx(L, "100652"); c = L[i].split("\t")
wl = c[49].split("|"); add = [x for x in ["19404"] + list(PACK_DAILY.values()) + ["1002001"] if x not in wl]
c[49] = "|".join(wl + add); L[i] = "\t".join(c)
write(f, L)
report.append("ActvOnline +4：许愿池 %s / 酒馆 %s / 每日 %s / 预购 %s（Group %s，TC=0 同克隆源）· 累充 100652 白名单 +%d：%s" %
              (AO_WISH, AO_TAV, AO_DAILY, AO_PRE, HUB, len(add), add))

# ---------------------------------------------------------------- 7. 导表 TC=0 豁免（ActvType 29 每日礼包）
pp = os.path.join(ROOT, "Tools", "table_exporter", "PostProcessData.py")
s = io.open(pp, encoding="utf-8", newline="").read()
old = "103012, 103013, 103014, 103902"
assert s.count(old) == 1 and "103015" not in s
s = s.replace(old, "103012, 103013, 103014, 103015, 103902")
s = s.replace("#   （103904/103905 有 ActvGroupSchedule", "# 103015 黑五每日礼包 P1（ActvType=29）：走 iGame 部署、TC=0。\n\t#   （103904/103905 有 ActvGroupSchedule", 1)
io.open(pp, "w", encoding="utf-8", newline="").write(s)
report.append("PostProcessData SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS +103015")

print("\n".join(report))
print("占位：\n  " + "\n  ".join(ph))
