"""Build a reviewable level-cost candidate; never writes the game repository."""
import csv
import difflib
import hashlib
import io
import json
from pathlib import Path

CASE=Path(__file__).resolve().parents[1]
OUT=CASE/"数值改版_200_400_20261030"
src=Path(r"D:\X3Export\siren-route-mr-20261030T060053Z\input\tsv\ActvDigKeys__ActvDigKeysLevel.tsv")
audit=json.loads((OUT/"全来源配置核账.json").read_text(encoding="utf-8"))
raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()==audit["source_sha256"][src.name]
before=list(csv.reader(io.StringIO(raw.decode("utf-8-sig")),delimiter="\t"))
after=[r[:] for r in before]
h={k:i for i,k in enumerate(before[5]) if k}
edits=[]
for row in after[6:]:
 if not row or row[h["LevelType"]]!="1":continue
 lv=int(row[h["Level"]])
 if 16<=lv<=20:old,new=2,1
 elif 36<=lv<=40:old,new=4,3
 else:continue
 assert row[h["CostNum"]]==str(old)
 row[h["CostNum"]]=str(new)
 edits.append({"id":row[h["ID"]],"level":lv,"old":old,"new":new})
assert len(edits)==10
changed=[]
for a,b in zip(before,after):
 assert len(a)==len(b)
 for k,(v,w) in enumerate(zip(a,b)):
  if v!=w:
   assert k==h["CostNum"] and a[0] in {r["id"] for r in edits}
   changed.append((a[0],k,v,w))
assert len(changed)==10
line_end="\r\n" if b"\r\n" in raw else "\n"
buf=io.StringIO(newline="")
csv.writer(buf,delimiter="\t",lineterminator=line_end).writerows(after)
new_raw=buf.getvalue().encode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8")
(OUT/"ActvDigKeysLevel_V1_待审.tsv").write_bytes(new_raw)
patch="".join(difflib.unified_diff(raw.decode("utf-8-sig").splitlines(True),new_raw.decode("utf-8-sig").splitlines(True),fromfile="a/gdconfig/tsv/"+src.name,tofile="b/gdconfig/tsv/"+src.name))
(OUT/"关卡耗铲_V1_待审.patch").write_text(patch,encoding="utf-8",newline="")
bylv={r["level"]:r for r in audit["main_levels"]}
old_total=sum(r["blind_random_cost_proxy"] for r in bylv.values())
saving=sum(bylv[r["level"]]["blind_random_cost_proxy"]*(r["old"]-r["new"])/r["old"] for r in edits)
proof={"status":"WITHDRAWN_FROM_RECOMMENDATION_NOT_APPLIED","withdrawal_reason":"Historical local sensitivity only; user requires whole difficulty curve linked to new shovel sources. Do not promote this to the formal retune.","baseline":audit["config_base"],"before_sha256":hashlib.sha256(raw).hexdigest(),"candidate_sha256":hashlib.sha256(new_raw).hexdigest(),"changed_cells":changed,"row_count_before":len(before),"row_count_after":len(after),"rewards_unchanged":True,"stage_thresholds_changed":False,"main_board_blind_random_cost_proxy":{"before":old_total,"after":old_total-saving,"saving":saving,"saving_ratio":saving/old_total},"limitations":["Cost proxy omits tools and bonus boards, not a simulation or guaranteed spend.","ActvDigKeys108501/108502 both use content8501; must check version scope before applying shared level table.","Stage200/400 USD mapping is a working direction; pending full-source price model and recharge scope.","No Unity/runtime/official export proof for this candidate yet."]}
(OUT/"关卡候选逐格验证.json").write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(proof["main_board_blind_random_cost_proxy"],ensure_ascii=False))
