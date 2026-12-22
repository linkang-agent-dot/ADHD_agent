import json,re,datetime,requests,urllib3
from pathlib import Path
urllib3.disable_warnings()
BASE=Path(__file__).parent
ref=Path(r"C:\Users\linkang\.claude\projects\C--Users-linkang\memory\reference_jira.md").read_text(encoding="utf-8")
m=re.search(r'curl -u "([^:"]+):([^\"]+)"',ref)
if not m: raise RuntimeError("Auth format not found")
s=requests.Session(); s.auth=(m.group(1),m.group(2)); s.verify=False
def get(path,params=None):
 r=s.get("https://jira.tap4fun.com/rest/api/2/"+path,params=params,timeout=90); r.raise_for_status(); return r.json()
def save(n,d):
 (BASE/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
issue=get("issue/X3NEW-3952",{"expand":"changelog"});save("X3NEW-3952_latest.json",issue)
print("3952",issue["fields"]["summary"],issue["fields"]["status"]["name"])
queries={"keyword":"project = X3NEW AND (text ~ \"TravelDate\" OR text ~ \"同游\" OR text ~ \"同游券\" OR text ~ \"同游票\" OR text ~ \"与她同游\") ORDER BY updated DESC", "recent":"project = X3NEW AND updated >= \"2026-09-01\" ORDER BY updated DESC"}
for name,q in queries.items():
 rows=[];start=0
 while True:
  d=get("search",{"jql":q,"startAt":start,"maxResults":100,"fields":"summary,description,status,assignee,fixVersions,issuelinks,comment,issuetype,resolution,updated,created,customfield_12916"})
  rows.extend(d["issues"]); start+=len(d["issues"])
  if start>=d["total"] or not d["issues"]:break
 save("search_"+name+".json",{"query":q,"total":d["total"],"issues":rows,"retrieved_at":datetime.datetime.now().isoformat()})
 matches=[]
 for x in rows:
  text=json.dumps(x["fields"],ensure_ascii=False)
  if name=="keyword" or any(k.lower() in text.lower() for k in ["同游","TravelDate","travel date","140033","3952"]):
   matches.append(x);print(x["key"],x["fields"]["status"]["name"],x["fields"]["summary"])
 save("matches_"+name+".json",matches)
 print(name,"total",len(rows),"matches",len(matches))
