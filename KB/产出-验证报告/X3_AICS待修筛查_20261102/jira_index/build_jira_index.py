import json,re,requests,datetime,urllib3,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings();P=Path(__file__).parent
a=json.loads((Path.home()/".jira-auth.json").read_text("utf-8"));s=requests.Session();s.auth=(a["user"],a["token"]);s.verify=False
def get(path,params=None):
 r=s.get("https://jira.tap4fun.com/rest/api/2/"+path,params=params,timeout=90);r.raise_for_status();return r.json()
def save(n,d):(P/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
meta=get("project/X3NEW");save("project_metadata.json",meta)
types=[t for t in meta.get("issueTypes",[]) if re.search(r"bug|缺陷|故障",t["name"],re.I)]
if not types:raise RuntimeError("No actual bug type metadata")
save("bug_types.json",types);print("bug_types",[(t["id"],t["name"]) for t in types],flush=True)
q='project = X3NEW AND issuetype in ('+','.join(t["id"] for t in types)+') AND (created >= "2026-10-19" OR statusCategory != Done) ORDER BY updated DESC'
rows=[];start=0
fields="summary,description,status,assignee,fixVersions,issuelinks,comment,issuetype,resolution,updated,created,labels,priority,customfield_12916,customfield_10205"
while True:
 d=get("search",{"jql":q,"startAt":start,"maxResults":100,"fields":fields});save("page_%04d.json"%start,d);rows.extend(d["issues"]);start+=len(d["issues"]);print("fetched",start,"total",d["total"],flush=True)
 if start>=d["total"] or not d["issues"]:break
# Fetch actual last comments where search embedded page truncates.
def complete_last(x):
 co=x["fields"].get("comment",{});total=co.get("total",0);provided=co.get("comments",[])
 if total>len(provided):
  d=get("issue/"+x["key"]+"/comment",{"startAt":max(0,total-3),"maxResults":3});save(x["key"]+"_latest_comments.json",d);x["fields"]["comment"]={"total":total,"comments":d["comments"]}
 return x
with ThreadPoolExecutor(max_workers=4) as pool: rows=list(pool.map(complete_last,rows))
exclude={"X3NEW-3947","X3NEW-3952","X3NEW-3953"};out=[]
for x in rows:
 f=x["fields"];co=sorted(f.get("comment",{}).get("comments",[]),key=lambda z:z.get("created",""))[-3:];text=f["summary"]+' '+str(f.get("description") or '')+' '+' '.join(c["body"] for c in co)
 ais=sorted(set(re.findall(r'\bAI[-_ ]?(\d{3,6})\b',text,re.I)));ai=["AI-"+z for z in ais]
 tickets=sorted(set(re.findall(r'(?<![0-9a-f])[0-9a-f]{24}(?![0-9a-f])',text,re.I)))
 sessions=sorted(set(re.findall(r'session[ :：=]+([0-9a-f]{12,24})',text,re.I)))
 uids=sorted(set(re.findall(r'(?:user_id|userId|uid|玩家(?:ID|id)?)[ \t:：=·]*["\']?(\d{5,12})',text,re.I)))
 servers=sorted(set(re.findall(r'(?:server_id|serverId|server|服)[ \t:：=·]*["\']?(\d{2,5})',text,re.I)))
 urls=sorted(set(re.findall(r'https?://[^\s\]<>"\')]+',text)))
 refs=[u for u in urls if 'git.tap4fun.com' in u and any(k in u for k in ['/merge_requests/','/commit/'])]
 latest=[{"created":c["created"],"author":c["author"].get("displayName"),"body":c["body"]} for c in co]
 done=f["status"].get("statusCategory",{}).get("key")=="done"
 report_claims=[]
 for c in latest:
  for line in c["body"].splitlines():
   if re.search(r'已修|已解决|已合|已并|合入|合并|待验|验证通过|已上线|热更|MR|commit|修复',line,re.I):report_claims.append({"at":c["created"],"author":c["author"],"text":line[:1500]})
 if exclude.__contains__(x["key"]):stage="excluded_known_regatta_main_issue"
 elif done:stage="jira_done_online_recovery_not_inferred"
 elif f["status"]["name"] in ["待验证","等待审核","等待PD审核","待PD审核"]:stage="pending_verification_or_review"
 else:stage="open_or_in_progress_needs_followup"
 entry={"key":x["key"],"url":"https://jira.tap4fun.com/browse/"+x["key"],"summary":f["summary"],"description":f.get("description"),"status":f["status"]["name"],"status_category":f["status"].get("statusCategory",{}).get("key"),"resolution":(f.get("resolution") or {}).get("name"),"assignee":(f.get("assignee") or {}).get("displayName"),"assignee_name":(f.get("assignee") or {}).get("name"),"created":f["created"],"updated":f["updated"],"fix_versions":[v["name"] for v in f.get("fixVersions",[])],"issue_type":f["issuetype"]["name"],"ai_keys":ai,"aics_ticket_ids":tickets,"session_prefixes":sessions,"user_ids":uids,"server_ids":servers,"function":re.sub(r'^【线上问题】','',f["summary"]),"latest_comments":latest,"repair_claims_in_comments":report_claims,"git_links":refs,"issue_links":f.get("issuelinks",[]),"stage":stage,"online_recovery":"not_inferred_from_jira_state","has_aics_reference":bool(ai or tickets or sessions)}
 out.append(entry)
save("index.json",{"scope":{"project":"X3NEW","jql":q,"since_bjt":"2026-10-19","retrieved_at_bjt":datetime.datetime.now().isoformat(),"bug_types":[{"id":t["id"],"name":t["name"]} for t in types],"excluded_main_issues":sorted(exclude),"notes":"All modules, no assignee/FESTIVALS filters. Jira status/comment claims are not production recovery evidence."},"total":len(out),"issues":out})
print("DONE",len(out),"aics_refs",sum(z["has_aics_reference"] for z in out),"open",sum(z["stage"]=="open_or_in_progress_needs_followup" for z in out),flush=True)
