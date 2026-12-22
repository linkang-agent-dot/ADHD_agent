import json,re,os,requests,urllib3,datetime,subprocess
from pathlib import Path
urllib3.disable_warnings();p=Path(__file__).parent
ref=Path(r"C:\Users\linkang\.claude\projects\C--Users-linkang\memory\reference_jira.md").read_text(encoding="utf-8");m=re.search(r'curl -u "([^:"]+):([^\"]+)"',ref)
s=requests.Session();s.auth=(m.group(1),m.group(2));s.verify=False
keys=["X3NEW-3952","X3NEW-2620","X3NEW-2621","X3NEW-2623","X3NEW-2626","X3NEW-2684","X3NEW-3210","X3NEW-3565"]
for key in keys:
 r=s.get("https://jira.tap4fun.com/rest/api/2/issue/"+key,timeout=60);r.raise_for_status();d=r.json();(p/(key+"_full.json")).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
 f=d["fields"];print(key,f["status"]["name"],"assignee",(f.get("assignee") or {}).get("displayName"),"updated",f["updated"],"comments",f.get("comment",{}).get("total"))
 if key in ["X3NEW-2620","X3NEW-2684"]:
  for c in f.get("comment",{}).get("comments",[]):print("COMMENT",c["created"],c["author"]["displayName"],c["body"][:2000])
token=os.environ.get("GITLAB_TAP4FUN_TOKEN")
if token:
 g=requests.Session();g.headers["PRIVATE-TOKEN"]=token;g.verify=False
 for name,q in [("3952","3952"),("ticket","同游票"),("traveldate","TravelDate")]:
  r=g.get("https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project/merge_requests",params={"scope":"all","search":q,"per_page":100},timeout=60);r.raise_for_status();d=r.json();(p/("mr_"+name+".json")).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8");print("MR",name,len(d))
  for x in d:print(x["iid"],x["state"],x["title"],x.get("merged_at"))
else:print("GitLab token absent")
