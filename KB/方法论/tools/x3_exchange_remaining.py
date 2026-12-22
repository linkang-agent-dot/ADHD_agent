"""X3 兑换店：某玩家在某活动(ActvOnline AO号)各档已兑/剩余次数 + 勋章收支。
用途：会员「活动奖励补兑换」类客服单(CS-307409 范式)。
用法：python x3_exchange_remaining.py <uid> <AO号> [--ref origin/master] [--since 2026-11-01]
数据：配置=x3-project git show <ref> 的 ActvOnline/ActvExchange tsv；流水=Datain ods_user_asset
      reason_id='activity_exchange', reason_sub_id='{AO}_{兑换行ID}'；回收=item_op_activity_close_item_recycle。
"""
import argparse, csv, io, subprocess, sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

def load(ref, name):
    t = subprocess.run(["git", "-C", "C:/x3-project", "show", f"{ref}:gdconfig/tsv/{name}"],
                       capture_output=True).stdout.decode("utf-8")
    return list(csv.reader(io.StringIO(t), delimiter="\t"))

ap = argparse.ArgumentParser()
ap.add_argument("uid"); ap.add_argument("ao")
ap.add_argument("--ref", default="origin/master"); ap.add_argument("--since", default="2026-01-01")
a = ap.parse_args()

ao = next(r for r in load(a.ref, "ActvOnline__ActvOnline.tsv") if r and r[0] == a.ao)
content = ao[4]
rows = [r for r in load(a.ref, "ActvExchange__ActvExchange.tsv") if len(r) > 8 and r[1] == content]
cur = rows[0][6] if rows else ""
data = execute_sql(f"""SELECT reason_id, reason_sub_id, asset_id, change_type, sum(TRY_CAST(change_count AS bigint)) tot
FROM v1090.ods_user_asset WHERE user_id='{a.uid}' AND partition_date>='{a.since}'
AND (asset_id='Item_{cur}' OR starts_with(reason_sub_id, '{a.ao}_'))
GROUP BY 1,2,3,4""", "TRINO_HF")
got = {}
gain = spent = recyc = 0
for d in data:
    if d["asset_id"] == f"Item_{cur}":
        if d["reason_id"] == "item_op_activity_close_item_recycle": recyc += d["tot"]
        elif d["change_type"] == "1": gain += d["tot"]
        elif d["reason_id"] == "activity_exchange": spent += d["tot"]
    elif d["reason_id"] == "activity_exchange" and d["change_type"] == "1":
        got[d["reason_sub_id"].split("_")[1]] = d["tot"]
print(f"AO {a.ao} content {content} 货币 {cur}: 获得 {gain} 兑换花 {spent} 结余 {gain-spent} 回收 {recyc}")
print("行ID\t道具\t单价\t已兑/上限\t剩余\t剩余总价")
for r in rows:
    per, lim = int(r[5] or 1), int(r[8] or 0)
    used = got.get(r[0], 0) // per
    left = lim - used if lim else "∞"
    cost = left * int(r[7]) if lim else "-"
    print(f"{r[0]}\t{r[4]}\t{r[7]}\t{used}/{lim or '∞'}\t{left}\t{cost}")
