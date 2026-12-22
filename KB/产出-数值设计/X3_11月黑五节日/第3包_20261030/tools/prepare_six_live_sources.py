"""Read-only source recovery from an already exported, byte-exact live donor.

Writes a new evidence directory only. Never modifies owner inputs or live files.
"""
import csv
import datetime
import hashlib
import importlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT=Path(r"D:\X3Export\siren-route-mr-20261030T060053Z")
OLD=Path(r"D:\X3Export\bf-siren-rank-route-20261030T033228Z\input\tsv")
LIVE=Path(r"C:\x3-project\client\Assets\Res\Config\ProtoGen")
META={"ActvExchange":"ActvExchange__ActvExchange.tsv","CardGallary":"CardGallary__CardGallary.tsv","CardGallaryBook":"CardGallaryBook__CardGallaryBook.tsv","CardGallaryGroup":"CardGallaryGroup__CardGallaryGroup.tsv","Privilege":"Privilege__Privilege.tsv","ShopItemCfg":"Shop__ShopItemCfg.tsv"}
OUT=Path(__file__).resolve().parents[1]/"验收"/("六表live基线恢复_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
assert not OUT.exists()
OUT.mkdir()
sys.path.insert(0,str(ROOT/"official_export/python_pb"))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 with p.open(encoding="utf-8-sig",newline="") as f:r=list(csv.reader(f,delimiter="\t"))
 col=next(i for i,k in enumerate(r[5]) if k in ["ID","Id","id"])
 return r,col,{x[col]:x for x in r[6:] if len(x)>col and x[col]}
result={"status":"READ_ONLY_SOURCE_RECOVERY_NOT_FULL_SNAPSHOT","checked_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"donor_base":"4bdf476d5d3941cc32aeb75b86dc6dfc6e8497f6","donor_root":str(ROOT),"old_joint_input":str(OLD),"tables":[],"no_live_or_owner_input_mutations":True}
result.update({"allowed_tables":list(META),"forbid_full_mr_snapshot_replacement":True,"excluded_tables":["Pack","CustomCard","FurnitureDecorate"],"excluded_tables_owner":"album owner thread01a1862b-747f-7c50-8e7a-24bf9d0326cd","full_joint_input_ready":False,"scope":"Only six live-equivalent baseline source tables. Never replace full MR input/export. Full joint input remains incomplete until album owner handles remaining three and intended Nav4+10 deltas.","merge_policy":"Row packages are review aids, never blind concatenation. Recover schema and source order from donor TSV; re-export must match whole live PB including derived indexes. Preserve all other tables and current per-surface MD5."})
for table,name in META.items():
 src=ROOT/"input/tsv"/name;ex=ROOT/"official_export/ProtoGen"/(table+".bytes");lp=LIVE/(table+".bytes")
 assert ex.read_bytes()==lp.read_bytes(),(table,"current live differs from exported donor")
 cls=getattr(importlib.import_module(table+"_pb2"),"C"+table);p=cls();p.ParseFromString(lp.read_bytes())
 a,ia,ma=load(OLD/name);b,ib,mb=load(src)
 assert ia==ib,(table,"ID field moved")
 assert all(y[:len(x)]==x for x,y in zip(a[:6],b[:6])),(table,"metadata prefix mismatch")
 added=sorted(set(mb)-set(ma));removed=sorted(set(ma)-set(mb));changed=[]
 for k in sorted(set(ma)&set(mb)):
  n=max(len(a[5]),len(b[5]),len(ma[k]),len(mb[k]));ar=ma[k]+[""]*(n-len(ma[k]));br=mb[k]+[""]*(n-len(mb[k]))
  cells=[{"column":i,"field":b[5][i] if i<len(b[5]) else "","before":v,"after":w,"is_new_column":i>=len(a[5])} for i,(v,w) in enumerate(zip(ar,br)) if v!=w]
  if cells:changed.append({"id":k,"cells":cells})
 delta=OUT/name.replace(".tsv",".recovery.rows.tsv")
 with delta.open("w",encoding="utf-8",newline="") as f:
  wr=csv.writer(f,delimiter="\t",lineterminator="\n");wr.writerows(b[:6]);wr.writerows(mb[k] for k in added+[x["id"] for x in changed])
 gifts=Path(r"C:\x3p-wt-bf-week3-gifts-20261030\gdconfig\tsv")/name
 row={"table":table,"source_tsv":str(src),"source_sha256":sha(src),"source_matches_gifts":src.read_bytes()==gifts.read_bytes(),"exported_bytes":str(ex),"exported_sha256":sha(ex),"live_bytes":str(lp),"live_sha256":sha(lp),"complete_pb_rows":len(p.Configs),"raw_equal":True,"old_to_donor_added_ids":added,"old_to_donor_removed_ids":removed,"old_to_donor_changed":changed,"appended_metadata_fields":b[5][len(a[5]):],"delta_rows":str(delta)}
 assert not removed,(table,"donor removes input IDs",removed)
 result["tables"].append(row)
 (OUT/"RECOVERY_MANIFEST.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
 print(table,"added",len(added),"changed",len(changed),"new_columns",row["appended_metadata_fields"],flush=True)
result["status"]="SIX_EXPORTED_DONORS_EXACT_CLIENT_LIVE_MATCH_NOT_APPLIED"
(OUT/"RECOVERY_MANIFEST.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(OUT/"RECOVERY_MANIFEST.json")
