"""Read-only, target-player evidence. Never sends customer messages or changes production."""
from pathlib import Path
import json,sys,datetime,re,urllib.request,urllib.parse,requests,urllib3
urllib3.disable_warnings()
ROOT=Path(__file__).parent
UID='2020305';SID='2240'
sys.path.insert(0,r'C:/ADHD_agent/KB/产出-数据分析/X3_万圣_勋章回收多发_20261026')
import aics_reply as A
HEADERS=dict(A.H,gameid='1090',regionid='201')
def save(name,data):
    (ROOT/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def ark(path,body=None):
    headers=HEADERS.copy()
    if body is None:headers.pop('content-type',None)
    req=urllib.request.Request(A.ARK+path,data=json.dumps(body).encode() if body is not None else None,headers=headers,method='POST' if body is not None else 'GET')
    with urllib.request.urlopen(req,timeout=35,context=A.ctx) as f:return json.load(f)
def jira_uid():
    a=json.loads((Path.home()/'.jira-auth.json').read_text(encoding='utf-8'))
    q='project in (X3NEW, AI) AND text ~ "2020305" ORDER BY created DESC'
    res=requests.get('https://jira.tap4fun.com/rest/api/2/search',auth=(a['user'],a['token']),params={'jql':q,'maxResults':100,'fields':'summary,description,created,updated,attachment,status,comment'},verify=False,timeout=35);res.raise_for_status();d=res.json();save('jira-player-search',d)
    for i in d.get('issues',[]):print(i['key'],i['fields']['created'],i['fields']['summary'])
    print('JIRA_TOTAL',d.get('total'))
def basic():
    d=ark('/game_info/2020305/basic?serverId=2240');save('player-basic-current',d)
    data=d.get('data') or {};print('BASIC_STATUS',d.get('success'),d.get('message'));print('BASIC_KEYS',list(data)[:20] if isinstance(data,dict) else type(data).__name__)
if __name__=='__main__':
    if sys.argv[1]=='jira':jira_uid()
    elif sys.argv[1]=='basic':basic()
