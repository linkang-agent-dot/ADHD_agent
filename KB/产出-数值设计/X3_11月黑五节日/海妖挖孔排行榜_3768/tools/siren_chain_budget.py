"""Exact bounded enumeration of chain-only supply; not a full gameplay budget."""
import json
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"数值改版_200_400_20261030"
j=json.loads((OUT/"全来源配置核账.json").read_text(encoding="utf-8"))
chain=j["chain"]
# Each next tier requires the prior tier fully purchased in the normal UI.
# Enumerate every daily stopping point. Free tiers are claimed when reachable.
opts=[];cost=points=shovels=0;steps=[]
for r in chain:
 for _ in range(r["buy_count"]):
  cost+=round(r["price_usd"]*100);points+=r["recharge_points"];shovels+=int(r["shovels"]);steps.append(r["id"])
  if r["price_usd"]>0:opts.append((cost,points,shovels,steps[:]))
 if r["price_usd"]==0:
  # Replace the paid stopping point by its reachable free claim; no price increase.
  if opts and opts[-1][0]==cost:opts.pop()
  opts.append((cost,points,shovels,steps[:]))

def solve(budget,days,full_bp,puzzle):
 bp=next(r for r in j["bp_unlock_packs"] if r["id"]=="208562")
 init_cost=round(bp["price_usd"]*100) if full_bp else 0
 init_points=bp["recharge_points"] if full_bp else 0
 init_sh=int(j["bp_super_entitlement_shovels_if_fully_completed"]) if full_bp else 0
 states={(init_cost,init_points):(init_sh,[])}
 for day in range(days):
  nxt={}
  for (c,p),(sh,path) in states.items():
   for oc,op,os,trace in opts:
    key=(c+oc,p+op)
    if key[0]>budget*100:continue
    val=sh+os
    if key not in nxt or val>nxt[key][0]:nxt[key]=(val,path+[trace])
  states=nxt
  assert states
 best=None
 for (c,p),(sh,path) in states.items():
  rebate=sum(int(x["shovels"]) for x in j["recharge"] if p>=x["points"])
  total=sh+rebate+puzzle
  candidate=(total,-c,c,p,sh,rebate,path)
  if best is None or candidate[:2]>best[:2]:best=candidate
 total,_,c,p,sh,rebate,path=best
 return {"budget_usd":budget,"days":days,"bp_fully_completed_super":full_bp,"puzzle_fully_claimed_shovels":puzzle,"spent_usd":c/100,"recharge_points":p,"external_shovels":total,"chain_and_bp_shovels":sh,"recharge_shovels":rebate,"daily_purchase_paths":path,"meaning":"maximum within enumerated chain+optional fully completed BP supply; excludes all achieve/anchors/level returns/atlas and is not total-game optimum or a stage threshold"}

puzzle_target=int(j["puzzle"]["requested_total"])
res=[solve(b,d,bp,pz) for b in [200,400] for d in [1,7] for bp in [False,True] for pz in [0,puzzle_target]]
(OUT/"直售链预算边界.json").write_text(json.dumps({"status":"PARTIAL_SUPPLY_MODEL_NOT_RELEASED","assumptions":["7-day window is a scenario, not a verified deployment date.","Normal UI requires prior tier bought to BuyCount before next tier; server gate only checks prior bought>0, so this enumeration does not use protocol bypass.","Existing recharge8503 active with unchanged reward ladder and all chain/BP paid packs whitelisted.","BP full completion and puzzle full completion are conditional scenarios, never unconditional D1 grants.","Excludes achievement unlock feedback, anchor packs, atlas, all level rewards and bonus-board/tool costs; cannot finalize 200/400-dollar stage thresholds."],"results":res},ensure_ascii=False,indent=2),encoding="utf-8")
for r in res:
 if r["days"]==7 and r["puzzle_fully_claimed_shovels"]==puzzle_target:print({k:v for k,v in r.items() if k not in ['daily_purchase_paths','meaning']})
