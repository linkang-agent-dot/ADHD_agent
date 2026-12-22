"""Read a frozen exported-input snapshot; audit shovel sources without changing config."""
import collections
import csv
import hashlib
import json
from pathlib import Path

ROOT=Path(r"D:\X3Export\siren-route-mr-20261030T060053Z\input\tsv")
OUT=Path(__file__).resolve().parents[1]/"数值改版_200_400_20261030"
OUT.mkdir(exist_ok=True)
sources={}
def read(name):
 p=ROOT/name
 sources[name]=hashlib.sha256(p.read_bytes()).hexdigest()
 with p.open(encoding="utf-8-sig",newline="") as f:r=list(csv.reader(f,delimiter="\t"))
 return [dict(zip(r[5],x)) for x in r[6:] if x and x[0].strip()]
reward=collections.defaultdict(list)
for r in read("Reward__Reward.tsv"):reward[r["RewardID"]].append(r)
def shovel(rid):return sum(float(r["MinNum"] or 0) for r in reward[rid] if r["ItemID"]=="8501001")
prices={r["Id"]:r for r in read("Pack__PackPrice.tsv")}
packs={r["ID"]:r for r in read("Pack__Pack.tsv")}
def pack(pid):
 r=packs[pid];pr=prices.get(r["Price"],{})
 return {"id":pid,"price_usd":int(pr.get("Dollar") or 0)/100,"recharge_points":int(pr.get("Points") or 0),"shovels":shovel(r["Content"]),"buy_count":int(r["BuyCount"] or 0),"reward_group":r["Content"],"name":r["Name"],"comment":r.get("列1","")}
chain=next(r for r in read("Pack__ChainPack.tsv") if r["ID"]=="859")
chain=[pack(pid) for pid in chain["PackList"].split("|")]
ach=next(r for r in read("Pack__AchievePack.tsv") if r["ID"]=="121")
ach=[dict(pack(pid),required_completed_level=int(gate)) for pid,gate in zip(ach["PackList"].split("|"),ach["UnlockParameterList"].split("|"))]
tasks=read("ActvTask__ActvTask.tsv")
cum=[{"task_id":r["ID"],"points":int(r["Count"]),"nominal_usd":int(r["Count"])/10,"shovels":shovel(r["Reward"]),"reward_group":r["Reward"]} for r in tasks if r["ContentID"]=="8503"]
cum.sort(key=lambda r:r["points"])
bp=next(r for r in read("ActvBattlePassScore__BattlePassScore.tsv") if r["ID"]=="2263")
bpr=[r for r in read("ActvBattlePassScore__BattlePassScoreReward.tsv") if r["Group"]==bp["RewardGroup"]]
bpt={k:sum(shovel(r[k]) for r in bpr) for k in ["FreeReward","AdvanceReward","SuperReward"]}
levels=read("ActvDigKeys__ActvDigKeysLevel.tsv")
treasure_rows=read("ActvDigKeys__ActvDigKeysTreasure.tsv")
shapes={r["ID"]:[tuple(map(int,p.split(","))) for p in r["Shape"].split(";")] for r in treasure_rows}
treasures={k:len(v) for k,v in shapes.items()}
level_summary=[]
for r in levels:
 if r["LevelType"]!="1":continue
 n=int(r["BoardRows"])*int(r["BoardCols"])-len(json.loads(r["BlockedCells"] or "[]"))
 pool=json.loads(r["TreasurePool"] or "[]")
 # Normal boards expand every pool entry by Num; only reward boards draw one by weight.
 k=sum(treasures[str(e[0])]*int(e[1] or 1) for e in pool)
 exp=k*(n+1)/(k+1) if k else 0
 level_summary.append({"id":r["ID"],"level":int(r["Level"]),"cost_per_dig":int(r["CostNum"]),"blind_random_cost_proxy":exp*int(r["CostNum"]),"shovel_reward":shovel(r["RewardID"]),"reward_group":r["RewardID"],"rewards":[{"row_id":x["ID"],"item":x["ItemID"],"min":x["MinNum"],"max":x["MaxNum"]} for x in reward[r["RewardID"]]],"reward_window":r["RewardWindow"]})
level_summary.sort(key=lambda r:r["level"])
assert len(level_summary)==100
ao=next(r for r in read("ActvOnline__ActvOnline.tsv") if r["ID"]=="101040")
whitelist=set(ao["RechargePointPackWhitelist"].split("|"))
used_pids={r["id"] for r in chain+ach if r["price_usd"]>0}|{"208561","208562"}
summary={"status":"READ_ONLY_INPUT_AUDIT_NOT_FINAL_DESIGN","config_base":"4bdf476d5d3941cc32aeb75b86dc6dfc6e8497f6","source_sha256":sources,"stage_target_usd":{"seven_day":200,"permanent":400,"mapping":"working interpretation of user direction"},"puzzle":{"current_source_total":55,"requested_total":50,"delta":-5,"change":"final reward shovel10->5; source owner updating MR4705"},"chain":chain,"achieve":ach,"recharge":cum,"bp_shovel_totals":bpt,"bp_super_entitlement_shovels_if_fully_completed":bpt["SuperReward"]+2*bpt["FreeReward"],"whitelist_missing_local_pack_ids":sorted(used_pids-whitelist),"main_levels":level_summary,"caveats":["Historical cumulative rewards already existed; do not add the same300 shovels twice to historical consumption.","Recharge uses PackPrice.Points, not exact paid USD x10.","BP full entitlement is not available on day1; tasks must reach level.","Blind-random main-board cost is only a proxy, omits tools, partial boards, bonus-board costs and player strategy; not a guaranteed clearance budget.","Formal stage shovel thresholds and new recharge scope remain unapproved."]}
summary["puzzle"]={"live_last_verified_total":55,"prior_source_total":50,"requested_total":40,"delta_from_prior_source":-10,"business_status":"USER_FINAL","distribution":{"cells":{"count":25,"each":1,"total":25},"lines":{"count":10,"each":1,"total":10},"full_clear":{"count":1,"each":5,"total":5}},"change":"User final: line1 and full-clear5, preserving25 cell rewards1 =>40; supersedes30 and all empty-reward/diamond-redistribution options. Source owner updating existing reward group only; no main/live changes"}
summary["bp_unlock_packs"]=[pack("208561"),pack("208562")]
level_ids={r["ID"]:r for r in levels}
windows=[]
for r in levels:
 if r["LevelType"]!="1" or not r["RewardWindow"]:continue
 end,candidates=json.loads(r["RewardWindow"])
 entry=cost=completion=0.0
 denom=sum(max(1,x[1]) for x in candidates)
 for bid,bw in candidates:
  b=level_ids[str(bid)];q=max(1,bw)/denom
  pool=json.loads(b["TreasurePool"])
  wsum=sum(max(1,e[4]) for e in pool)
  for e in pool:
   ss=shapes[str(e[0])];k=len(ss)
   height=max(x[0] for x in ss)-min(x[0] for x in ss)+1
   width=max(x[1] for x in ss)-min(x[1] for x in ss)+1
   # Reward board contracts to max rotated bounds, unlike configured 3x3.
   n=max(height,width)**2 if e[2] else height*width
   cost+=q*max(1,e[4])/wsum*k*(n+1)/(k+1)*int(b["CostNum"])
  entry+=q*shovel(b["FreeRewardID"])
  completion+=q*shovel(b["RewardID"])
 windows.append({"start":int(r["Level"]),"end":end,"expected_cost_no_tools_or_hints":cost,"entry_shovels":entry,"completion_shovels":completion})
windows.sort(key=lambda x:x["start"])
assert all(a["end"]<b["start"] for a,b in zip(windows,windows[1:])),"overlapping windows require persistent-window resolver"
milestones=[]
for stop in [1,7,10,16,20,30,40,50,60,70,80,90,100]:
 main_cost=sum(x["blind_random_cost_proxy"] for x in level_summary if x["level"]<=stop)
 main_return=sum(x["shovel_reward"] for x in level_summary if x["level"]<=stop)
 bonus_cost=bonus_entry=bonus_completion=0.0
 for w in windows:
  probability=max(0,min(1,(stop-w["start"]+1)/(w["end"]-w["start"]+1)))
  bonus_cost+=probability*w["expected_cost_no_tools_or_hints"]
  bonus_entry+=probability*w["entry_shovels"]
  bonus_completion+=probability*w["completion_shovels"]
 milestones.append({"completed_main_level":stop,"main_gross_cost_proxy":main_cost,"bonus_gross_cost_proxy":bonus_cost,"main_return_so_far":main_return,"bonus_entry_return_so_far":bonus_entry,"bonus_completion_return_so_far":bonus_completion,"net_external_shovel_requirement_proxy":main_cost+bonus_cost-main_return-bonus_entry-bonus_completion})
summary["ordered_returns_no_tools_or_hints"]={"windows":windows,"milestones":milestones,"warning":"Expected-value diagnostic only; no upfront600, includes weighted bonus selection/shape contraction/bonus cost/entry return by stage. Tools, hints, player strategy, atlas, partial-board budget constraints and purchase feedback still need full simulation and runtime calibration."}
puzzle_receipt=OUT/"拼图50铲_源交接回读.json"
if puzzle_receipt.exists():summary["puzzle"]["historical_50_source_submission"]=json.loads(puzzle_receipt.read_text(encoding="utf-8"))
final_puzzle_receipt=OUT/"拼图40铲_源交接回读.json"
if final_puzzle_receipt.exists():
 summary["puzzle"]["final40_source_submission"]=json.loads(final_puzzle_receipt.read_text(encoding="utf-8"))
 summary["puzzle"]["source_status"]="SOURCE_SUBMITTED_REMOTE_VERIFIED_RUNTIME_PENDING"
 summary["puzzle"]["change"]="User-final40:25cells*1+10lines*1+full5; source bd9fe041/MR4705 submitted, target unmerged and final40 runtime unverified. No empty-reward compatibility or diamond redistribution."
(OUT/"全来源配置核账.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"chain_round":{k:sum(x[k] for x in chain) for k in ["price_usd","shovels","recharge_points"]},"cum_at_200":sum(x["shovels"] for x in cum if x["points"]<=2000),"cum_at_400":sum(x["shovels"] for x in cum if x["points"]<=4000),"bp":bpt,"missing_whitelist":summary["whitelist_missing_local_pack_ids"],"levels":len(level_summary)},ensure_ascii=False))
