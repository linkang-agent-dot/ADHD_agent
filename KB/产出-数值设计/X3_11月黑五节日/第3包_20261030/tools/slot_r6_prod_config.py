# -*- coding: utf-8 -*-
"""
X3NEW-3791 老虎机 R6：把 QA_ONLY 测试配置按正式 ID 写进生产 TSV（奖励全部为占位，数值定稿后替换）。

用户 11-04 定：每日收集任务=新 ActvType 505 壳活动；兑换商店=兑换活动(13) 独立一行；配置现在就写正式表，
奖池/奖励沿 QA_ONLY 低量测试道具当占位。ID 已核 dev / dev_festival / dev_festival_11 / qa / !4876 五分支空闲。

用法：python slot_r6_prod_config.py <worktree>            # dry-run，只打印
      python slot_r6_prod_config.py <worktree> --apply    # 写盘（已存在目标 ID 时拒绝重复写）
"""
import csv, io, os, sys

QA = r"D:\CodexEvidence\bf-week3-20261102\QA_ONLY\tsv"
WT = sys.argv[1]
APPLY = "--apply" in sys.argv
TSV = os.path.join(WT, "gdconfig", "tsv")
SCHEMA = os.path.join(WT, "gdconfig", "schemas", "slot_machine")

AO_SLOT, AO_DAILY, AO_SHOP = 103791, 103792, 103793
CONTENT = 103791
RANK = 103791
GROUP = 168                     # 黑五节日组
QA_ID = 903791
# 奖励组：QA 903791..903798（结果/阶段/榜） -> 379101..379108；每日 903801..903806 -> 379109..379114
RWD = {903791 + i: 379101 + i for i in range(8)}
RWD.update({903801 + i: 379109 + i for i in range(6)})
PLACEHOLDER = ""  # 占位说明不进玩家可见文本，只记在交接文档


def read(path):
    raw = open(path, "rb").read()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))
    hi = next(i for i, r in enumerate(rows[:12]) if r and r[0] == "ID")
    return rows, hi, nl


def fmt(rows, nl):
    out = io.StringIO()
    w = csv.writer(out, delimiter="\t", lineterminator=nl, quoting=csv.QUOTE_MINIMAL)
    w.writerows(rows)
    return out.getvalue()


def qa_rows(name, pred):
    rows, hi, _ = read(os.path.join(QA, name))
    h = rows[hi]
    return h, [dict(zip(h, r)) for r in rows[hi + 1:] if r and pred(dict(zip(h, r)))]


def append(table, newrows, plan):
    """newrows: list[dict]，按生产表表头补齐；拒绝写已存在的 ID。"""
    path = os.path.join(TSV, table + ".tsv")
    rows, hi, nl = read(path)
    h = rows[hi]
    exist = {r[0] for r in rows[hi + 1:] if r}
    for d in newrows:
        unknown = [k for k in d if k not in h]
        assert not unknown, (table, unknown)
        assert str(d["ID"]) not in exist, (table, "ID already present", d["ID"])
        rows.append([str(d.get(c, "")) for c in h])
    plan.append((path, fmt(rows, nl), len(newrows)))


def create(table, schema, newrows, plan):
    path = os.path.join(TSV, table + ".tsv")
    assert not os.path.exists(path), ("already exists", path)
    srows, hi, nl = read(os.path.join(SCHEMA, schema))
    h = srows[hi]
    rows = srows[:hi + 1] + [[str(d.get(c, "")) for c in h] for d in newrows]
    plan.append((path, fmt(rows, "\n"), len(newrows)))


plan = []

# 1) 老虎机三张专属表（新建生产 TSV，表头取 schemas/slot_machine）
_, sm = qa_rows("ActvSlotMachine__ActvSlotMachine.tsv", lambda d: d["ID"] == str(QA_ID))
sm = [dict(d, ID=CONTENT, RewardGroup=CONTENT, DailyTaskContentID=CONTENT) for d in sm]
create("ActvSlotMachine__ActvSlotMachine", "ActvSlotMachine.tsv.schema", sm, plan)

_, res = qa_rows("ActvSlotMachineReward__ActvSlotMachineReward.tsv", lambda d: d["Group"] == str(QA_ID))
res = [dict(d, Group=CONTENT, RewardID=RWD[int(d["RewardID"])]) for d in res]
assert len(res) == 216
create("ActvSlotMachineReward__ActvSlotMachineReward", "ActvSlotMachineReward.tsv.schema", res, plan)

_, daily = qa_rows("ActvSlotMachineDailyTask__ActvSlotMachineDailyTask.tsv", lambda d: d["ContentID"] == str(QA_ID))
daily = [dict(d, ContentID=CONTENT, RewardID=RWD[int(d["RewardID"])]) for d in daily]
assert len(daily) == 6
create("ActvSlotMachineDailyTask__ActvSlotMachineDailyTask", "ActvSlotMachineDailyTask.tsv.schema", daily, plan)

# 2) Reward：14 行占位（QA 90379101..08 / 90379201..06）
_, rw = qa_rows("Reward__Reward.tsv", lambda d: d["ID"].startswith("90379") and len(d["ID"]) == 8)
new_rw = []
for d in rw:
    qid = int(d["ID"])
    nid = 37910100 + (qid - 90379100) if qid < 90379200 else 37910108 + (qid - 90379200)
    new_rw.append(dict(d, ID=nid, RewardID=RWD[int(d["RewardID"])]))
assert sorted(x["ID"] for x in new_rw) == list(range(37910101, 37910115)), sorted(x["ID"] for x in new_rw)
append("Reward__Reward", new_rw, plan)

# 3) ActvTask：9 档累计阶段
_, tk = qa_rows("ActvTask__ActvTask.tsv", lambda d: d.get("ContentID") == str(QA_ID))
new_tk = [dict(d, ID=37910100 + (int(d["ID"]) - 90379100), ContentID=CONTENT,
               Reward=RWD.get(int(d["Reward"]), d["Reward"]) if d.get("Reward", "").isdigit() else d.get("Reward", ""))
          for d in tk]
assert len(new_tk) == 9
append("ActvTask__ActvTask", new_tk, plan)

# 4) 排行：RankCfg 1 行 + 8 个不重叠名次档（QA 后 3 行与前档重叠，丢弃）
_, rk = qa_rows("Rank__RankCfg.tsv", lambda d: d["ID"] == str(QA_ID))
rk = [dict(d, ID=RANK, RankName="星璃老虎机积分榜" + PLACEHOLDER, RankRewardTitle="排行奖励" + PLACEHOLDER) for d in rk]
append("Rank__RankCfg", rk, plan)
_, slots = qa_rows("Rank__RankRewardSlotCfg.tsv", lambda d: d["RankType"] == str(QA_ID))
slots = [d for d in slots if int(d["ID"]) <= 90379108]
new_slots = [dict(d, ID=37910100 + (int(d["ID"]) - 90379100), RankType=RANK, RewardID=RWD[int(d["RewardID"])]) for d in slots]
append("Rank__RankRewardSlotCfg", new_slots, plan)

# 5) ActvOnline：本体 504 + 每日壳 505 + 兑换 13，均挂黑五组 168
_, ao = qa_rows("ActvOnline__ActvOnline.tsv", lambda d: d["ID"] == str(QA_ID))
base = dict(ao[0])
slot = dict(base, ID=AO_SLOT, ContentID=CONTENT, RankID=RANK, GroupId=GROUP, ExchangeActvID=AO_SHOP,
            ActvName="星璃老虎机（暂名）", ActvDesc="转动老虎机，赢取星璃至尊皮肤！" + PLACEHOLDER)
blank = {k: "" for k in base}
common = {k: base[k] for k in ("IsOn", "TimeController", "PlayerLv", "MailID", "CloseType", "Calendar", "ForbidRestartOpen", "FullBg")}
daily_ao = dict(blank, **common, ID=AO_DAILY, ContentID=CONTENT, ActvType=505, GroupId=GROUP, MainEntrance="2",
                ActvIcon=base["ActvIcon"], ActvImg=base["ActvImg"], Priority="999",
                ActvName="每日收集任务", ActvDesc="每日收集指定图案，领取奖励。")
shop_ao = dict(blank, **common, ID=AO_SHOP, ContentID=CONTENT, ActvType=13, GroupId=GROUP, MainEntrance="2",
               ActvIcon=base["ActvIcon"], ActvImg=base["ActvImg"], Priority="998", UIOverride="UISlotMachineShop",
               ActvName="兑换商店", ActvDesc="使用老虎机兑换币兑换奖励。" + PLACEHOLDER)
append("ActvOnline__ActvOnline", [slot, daily_ao, shop_ao], plan)

# 6) ActvExchange：3 行占位货架（ContentID = 本体 ContentID，ResolveRelatedShopData 按它关联）
shop = [dict(ID=3791001 + i, ContentID=CONTENT, ItemType=1, ChangeItem=it, ChangeItemNum=1,
             NeedItem=8501001, NeedItemNum=1, Limit=10, Sort=100 - i) for i, it in enumerate((19001, 19002, 52003))]
append("ActvExchange__ActvExchange", shop, plan)

for path, text, n in plan:
    print(f"[{'WRITE' if APPLY else 'DRY'}] {os.path.relpath(path, WT)}  +{n} rows")
    if APPLY:
        open(path, "w", encoding="utf-8", newline="").write(text)
print("[OK] done" if APPLY else "[OK] dry-run only; add --apply to write")
