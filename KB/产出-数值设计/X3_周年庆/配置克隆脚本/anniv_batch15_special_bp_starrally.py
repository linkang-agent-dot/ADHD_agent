# -*- coding: utf-8 -*-
"""周年庆 块A 批次15：特殊BP ×2 = 星光集结（ActvType 82 / BpFund）

用户 2026-08-25 拍板：
  「特殊BP是之前的那个星光BP」「星光BP 8000没问题，他只有一周的」「W2挂弹珠道具就行」
⇒ 数值照马戏 108201 / BpFund 820001 **1:1**（40级×200分、满级 8000、买级 100钻/级不动），
  只改**强消耗积分渠道**与节日专属化。

| | W2（弹珠期） | W4（寻宝期） |
|---|---|---|
| AO | **108202** | **108203** |
| ContentID / ActvBpFund | **820002** | **820003** |
| 通行证包 付一/付二 | **820021 / 820022** | **820031 / 820032** |
| 全服解锁包 | **820029** | **820039** |
| 等级奖励组 | **8203**（行 820301-820340） | **8204**（行 820401-820440） |
| 全服奖励组 | **8205**（行 820501-820510） | **8206**（行 820601-820610） |
| 强消耗积分任务 | **2210** 每消耗1个庆典弹珠 = **2分** | **2211** 周年寻宝用1张门票 = **40分** |

## 强消耗任务给分的锚（唯一有意义的口径 = 同样的钱推同样的进度）
马戏 `2209 寻宝门票 1207 = 40分`，1207 在寻宝礼包全档恒定 **0.2 张/$** ⇒ **8 分/$**。
- 庆典弹珠 1214 在弹弹乐礼包 231602/604/606/608/610 全档恒定 **4.0 颗/$**
  （$4.99→20 / $9.99→40 / $19.99→80 / $49.99→200 / $99.99→400）
  ⇒ 要维持 8 分/$ ⇒ **2 分/颗**。纯靠弹珠满级 = 4000 颗 = $1000，与马戏纯靠寻宝满级($1000)同量级。
- W4 周年寻宝券 1228 是 1207 的 1:1 克隆（batch14 照马戏建的礼包，同为 0.2 张/$）⇒ **沿用 40分/张**。
⚠️ 两个包族的钻石都是**按面值返满**（「买钻送活动」），所以「个每美元」两边同结构、可直接横比。

## 奖励轨：全部克隆成专属组，只换节日件
马戏轨里唯一的节日专属件 = `1207 马戏团寻宝券`，其余（钻石/材料票/加速/技能书/信物）全是通用件。
- W2 → `1214 庆典弹珠`，**按 0.2:4.0 的比价 ×20**（1 张 1207 ≈ 20 颗 1214，保住轨道价值）
- W4 → `1228 周年寻宝券`，**1:1**
脚本会 assert「除 1207 外不得出现其它节日段道具」，防止漏换。

⚠️ 依赖：弹珠活动本体（AO 101030 庆典弹弹乐 / ContentID 8501）还没挂进周年 hub 148。
   本BP 用 TaskType=440 钩的是**道具 1214 的消耗**，不绑活动 ID，所以不阻塞；
   但 W2 若最终不上弹珠，这条积分渠道就是死的。
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)

BASE_TASKS = "501|502|503|504|505|506|601|602"
FESTIVAL_ITEM_BANDS = [(1200, 1299), (82000, 82099), (180000, 180099)]  # 节日专属件段位


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)


def find(lines, rid, col=0):
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if len(f) > col and f[col] == rid:
            return i
    return -1


def tail_split(lines):
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


# 两期定义
INSTANCES = [
    dict(key="W2", ao="108202", content="820002",
         packs=("820021", "820022"), unlock="820039_PLACEHOLDER",
         lv_group="8203", lv_base=820301, srv_group="8205", srv_base=820501,
         rw_prefix={"82011": "82031", "82012": "82032", "82013": "82033",
                    "82021": "82041", "82022": "82042"},
         task_id="2210", task_type="440", task_p1="1214", task_score="2",
         task_desc="每消耗1个庆典弹珠",
         swap=("1207", "1214", 20),
         ao_note="26周年庆-星光集结W2(跨服·挂弹珠)", ao_name="周年星光集结",
         pack_names=("周年贵宾票", "周年至尊席位票", "周年喝彩礼包")),
    dict(key="W4", ao="108203", content="820003",
         packs=("820031", "820032"), unlock="820039",
         lv_group="8204", lv_base=820401, srv_group="8206", srv_base=820601,
         rw_prefix={"82011": "82051", "82012": "82052", "82013": "82053",
                    "82021": "82061", "82022": "82062"},
         task_id="2211", task_type="1420", task_p1="103103", task_score="40",
         task_desc="在周年寻宝中使用一张门票",
         swap=("1207", "1228", 1),
         ao_note="26周年庆-星光集结W4(跨服·挂寻宝)", ao_name="周年星光集结",
         pack_names=("周年贵宾票", "周年至尊席位票", "周年喝彩礼包")),
]
INSTANCES[0]["unlock"] = "820029"

report = []

# ---------- 0. 收集马戏源轨用到的全部 Reward 组 ----------
lv_src = [l.split("\t") for l in read(T("ActvBpFundReward__ActvBpFundReward.tsv"))[6:]
          if l.strip() and l.split("\t")[1] == "8201"]
srv_src = [l.split("\t") for l in read(T("ActvBpFundServerReward__ActvBpFundServerReward.tsv"))[6:]
           if l.strip() and l.split("\t")[1] == "8202"]
assert len(lv_src) == 40, "马戏等级轨不是 40 级: %d" % len(lv_src)
assert len(srv_src) == 10, "马戏全服轨不是 10 档: %d" % len(srv_src)

used_groups = set()
for f in lv_src:
    used_groups |= {f[4], f[5], f[6]}
for f in srv_src:
    used_groups |= {f[4], f[5]}

rw_lines = read(T("Reward__Reward.tsv"))
rw_lines, rw_tail = tail_split(rw_lines)
rw_by_group = {}
for ln in rw_lines:
    f = ln.split("\t")
    if len(f) > 5 and f[1].isdigit():
        rw_by_group.setdefault(f[1], []).append(f)

# 守 must-check「复用前必须 dump」：确认节日专属件只有 1207
found_festival = set()
for g in used_groups:
    for f in rw_by_group.get(g, []):
        iid = int(f[3])
        if any(a <= iid <= b for a, b in FESTIVAL_ITEM_BANDS):
            found_festival.add(f[3])
assert found_festival == {"1207"}, "源轨里的节日专属件不止 1207，请人工确认: %s" % sorted(found_festival)
report.append("源轨 dump 通过：%d 个 Reward 组里节日专属件只有 1207 马戏团寻宝券" % len(used_groups))

# ---------- 1. Reward：每期克隆一整套专属组 ----------
row_id = 16104000
new_rw = []
for inst in INSTANCES:
    old_item, new_item, mult = inst["swap"]
    gmap = {}
    for g in sorted(used_groups):
        pre = g[:5]
        assert pre in inst["rw_prefix"], "未知组前缀 %s" % pre
        ng = inst["rw_prefix"][pre] + g[5:]
        assert ng not in rw_by_group, "目标 Reward 组已存在 %s" % ng
        gmap[g] = ng
        for f0 in rw_by_group[g]:
            f = list(f0)
            f[0] = str(row_id)
            f[1] = ng
            if f[3] == old_item:
                f[3] = new_item
                f[5] = str(int(f[5]) * mult)
                f[4] = ""           # 备注列不可信，清掉免得留马戏名
            if len(f) > 14:
                f[14] = str(row_id)
            new_rw.append("\t".join(f))
            row_id += 1
    inst["gmap"] = gmap
rw_lines.extend(new_rw)
write(T("Reward__Reward.tsv"), rw_lines + rw_tail)
report.append("Reward OK: 两期各 %d 个专属组 / 共 %d 行（行 id 16104000+）" % (len(used_groups), len(new_rw)))

# ---------- 2. ActvBpFundReward：40 级 ×2 ----------
p = T("ActvBpFundReward__ActvBpFundReward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist = {l.split("\t")[0] for l in lines}
add = []
for inst in INSTANCES:
    rid = inst["lv_base"]
    for f0 in lv_src:
        f = list(f0)
        assert str(rid) not in exist, "BpFundReward 编号已存在 %d" % rid
        f[0] = str(rid)
        f[1] = inst["lv_group"]
        for c in (4, 5, 6):
            f[c] = inst["gmap"][f0[c]]
        add.append("\t".join(f))
        rid += 1
lines.extend(add)
write(p, lines + tail)
report.append("ActvBpFundReward OK: 组 8203/8204 各 40 级（200分/级·满级8000·买级100钻，与马戏同）")

# ---------- 3. ActvBpFundServerReward：10 档 ×2 ----------
p = T("ActvBpFundServerReward__ActvBpFundServerReward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist = {l.split("\t")[0] for l in lines}
add = []
for inst in INSTANCES:
    rid = inst["srv_base"]
    for f0 in srv_src:
        f = list(f0)
        assert str(rid) not in exist, "ServerReward 编号已存在 %d" % rid
        f[0] = str(rid)
        f[1] = inst["srv_group"]
        f[3] = inst["unlock"]
        f[4] = inst["gmap"][f0[4]]
        f[5] = inst["gmap"][f0[5]]
        add.append("\t".join(f))
        rid += 1
lines.extend(add)
write(p, lines + tail)
report.append("ActvBpFundServerReward OK: 组 8205/8206 各 10 档（1/10/50/…/700 人阈值不动）")

# ---------- 4. ActvScoreTask：两条强消耗积分任务 ----------
p = T("ActvScore__ActvScoreTask.tsv")
lines = read(p)
lines, tail = tail_split(lines)
width = len(lines[5].split("\t"))
anchor = find(lines, "2209")
assert anchor > 0, "缺马戏 ScoreTask 2209"
ins = []
for inst in INSTANCES:
    assert find(lines, inst["task_id"]) == -1, "ScoreTask 已存在 " + inst["task_id"]
    f = [""] * width
    f[0] = inst["task_id"]
    f[1] = inst["task_desc"]
    f[2] = inst["task_score"]
    f[4] = inst["task_type"]
    f[5] = inst["task_p1"]
    ins.append("\t".join(f))
lines[anchor + 1:anchor + 1] = ins
write(p, lines + tail)
report.append("ActvScoreTask OK: 2210 每消耗1个庆典弹珠=2分（锚 8分/$）· 2211 周年寻宝用票=40分（沿用马戏）")

# ---------- 5. Pack：两档通行证 + 全服解锁包 ×2 ----------
p = T("Pack__Pack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
SRC = ("820011", "820012", "820099")
for s in SRC:
    assert find(lines, s) > 0, "缺克隆源 Pack " + s
anchor = max(find(lines, s) for s in SRC)
ins = []
for inst in INSTANCES:
    targets = (inst["packs"][0], inst["packs"][1], inst["unlock"])
    for s, t, nm in zip(SRC, targets, inst["pack_names"]):
        assert find(lines, t) == -1, "Pack 已存在 " + t
        f = lines[find(lines, s)].split("\t")
        f = list(f)
        f[0] = t
        f[2] = "26周年庆-星光集结%s-%s" % (inst["key"], nm)
        if len(f) > 35:
            f[35] = nm
        ins.append("\t".join(f))
lines[anchor + 1:anchor + 1] = ins
write(p, lines + tail)
report.append("Pack OK: 820021/820022/820029(W2) + 820031/820032/820039(W4)，价位 $9.99/$19.99/$49.99 与马戏同")

# ---------- 6. ActvBpFund 主表 ----------
p = T("ActvBpFund__ActvBpFund.tsv")
lines = read(p)
lines, tail = tail_split(lines)
ins = []
for inst in INSTANCES:
    assert find(lines, inst["content"]) == -1, "ActvBpFund 已存在 " + inst["content"]
    ins.append("\t".join([inst["content"], "1",
                          "%s|%s" % inst["packs"],
                          inst["lv_group"], inst["srv_group"],
                          BASE_TASKS + "|" + inst["task_id"], "1"]))
lines.extend(ins)
write(p, lines + tail)
report.append("ActvBpFund OK: 820002(W2·钩1214) / 820003(W4·钩103103)")

# ---------- 7. ActvOnline ×2 ----------
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
src_i = find(lines, "108201")
assert src_i > 0, "缺马戏 AO 108201"
ins = []
for inst in INSTANCES:
    assert find(lines, inst["ao"]) == -1, "AO 已存在 " + inst["ao"]
    f = list(lines[src_i].split("\t"))
    f[0] = inst["ao"]
    f[1] = inst["ao_note"]
    f[2] = inst["ao_name"]
    f[3] = "投入周年庆典的每一分热情都会点亮通行证，免费/贵宾/至尊三档领奖，全服同庆解锁更多惊喜！"
    f[4] = inst["content"]
    f[7] = "0"                       # ActvType 82 在 TC 豁免表内（PostProcessData.py:1691 ACTV_TYPE_BP_FUND）
    f[17] = "101109"                 # MailID 必填，克隆源已有仍显式写死
    f[21] = "DK_icon_actv_anniv_star_rally"
    f[22] = "DK_img_Activity_anniv_star_rally_bg"
    f[38] = "148"                    # 周年主 hub
    ins.append("\t".join(f))
lines[src_i + 1:src_i + 1] = ins
write(p, lines)
report.append("ActvOnline OK: 108202/108203 → ActvGroup 148，TC=0（ACTV_TYPE_BP_FUND 豁免），MailID 101109")

print("== 周年庆 批次15（特殊BP ×2 · 星光集结）完成 ==")
for x in report:
    print("  +", x)
print("""
数值口径（未改马戏原值的部分）：
  40 级 × 200 分线性，满级 8000；买级 100 钻/级（买满 40 级 = 4000 钻）
  三轨 免费 / $9.99 / $19.99 —— 服务端位掩码，**两档不叠加**（ActivityMeta.BpFund.cs:159）
  全服集结 10 档，超值档需另买 $49.99 解锁包

⚠️ 仍待用户拍板（已报过一次，本批按马戏原值保留）：
  买级价 100 钻/级 vs 至尊轨每级价值 1712 钻 = 17 倍套利；
  且至尊轨光原始钻石就返 4700 钻 > 买满级的 4000 钻。要收就改 UpgradePrice。

⚠️ 美术待出：DK_icon_actv_anniv_star_rally(124×136) / DK_img_Activity_anniv_star_rally_bg
⚠️ 依赖：弹珠本体 AO 101030 尚未挂进 hub 148（本BP 钩道具 1214 消耗，不阻塞导表）
""")
