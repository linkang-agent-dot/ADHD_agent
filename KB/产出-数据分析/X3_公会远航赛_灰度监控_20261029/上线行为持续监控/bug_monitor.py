"""Read-only adapter around the existing AICS BUG scanner. Never runs its loop."""
import copy
import datetime as dt
import importlib.util
import io
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT=Path(__file__).resolve().parent
EXISTING=Path(r'C:\ADHD_agent\KB\方法论\tools\x3_bug_dingtalk_loop.py')
TZ=dt.timezone(dt.timedelta(hours=8))

def read(path,default):
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else copy.deepcopy(default)

def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.pending')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8');tmp.replace(path)

def cached():return read(ROOT/'bugs_state.json',{'records':[],'fetch_status':'not_collected'})

def plain(text):return re.sub(r'<[^>]*>',' ',text or '').strip()

def existing_module():
    spec=importlib.util.spec_from_file_location('regatta_existing_aics',EXISTING)
    mod=importlib.util.module_from_spec(spec)
    # Legacy CLI rewraps sys.stdout.buffer at import. pythonw has stdout=None;
    # isolate that CLI side effect while reusing its actual query functions.
    prior_stdout=sys.stdout
    temporary_stdout=io.TextIOWrapper(io.BytesIO(),encoding='utf-8')
    sys.stdout=temporary_stdout
    try:spec.loader.exec_module(mod)
    finally:
        legacy_stdout=sys.stdout;sys.stdout=prior_stdout
        if legacy_stdout is not temporary_stdout:
            try:legacy_stdout.detach()
            except (AttributeError,ValueError):pass
        temporary_stdout.close()
    mod.DRY=True;mod.log=lambda *args:None
    mod.FESTIVALS=[f for f in mod.FESTIVALS if f['name']=='远航赛']
    # Reuse its cached names without refreshing git refs or global loop state.
    words=read(mod.MODS_CACHE,{})
    mod.festival_modules=lambda key:set((words.get(key) or {}).get('names',[]))|{'公会远航赛','联盟总动员'}
    return mod

def legacy_state(mod):
    try:return mod.load(),None
    except (json.JSONDecodeError,OSError):
        # Disk exhaustion can truncate the legacy loop's non-atomic state.
        # Keep this monitor's independent history; never overwrite that source.
        return {'bugs':{}},'旧检索器状态不可读，历史跟进由本监控缓存保留'

def _refresh():
    now=dt.datetime.now(TZ).isoformat();old=cached()
    folder=ROOT/'bug_snapshots'/dt.datetime.now(TZ).strftime('%Y%m%d_%H%M%S');folder.mkdir(parents=True,exist_ok=True)
    followups=read(ROOT/'config/bug_followups.json',{})
    result=copy.deepcopy(old);result.update(attempted_at=now,source_adapter=str(EXISTING),snapshot=str(folder))
    try:
        mod=existing_module()
        auth=read(Path.home()/'.igame-auth.json',{})
        if str(auth.get('gameId','1090'))!='1090':raise RuntimeError('AICS context is not X3')
        loopstate,source_warning=legacy_state(mod)
        candidates={k:v for k,v in loopstate.get('bugs',{}).items() if k.startswith('AICS-') and v.get('festival')=='远航赛'}
        audit=[];ticket_meta={};messages={};original_ark=mod.ark
        def captured_ark(path,body=None):
            if path!='/ticket/all/page' and not path.startswith('/ticket-chat/ticket-message-all?ticketId='):
                raise ValueError('Only read-only AICS list/message routes allowed')
            data=original_ark(path,body)
            audit.append({'path':path,'body':body,'rows':len(data or [])})
            if path=='/ticket/all/page':
                for t in data or []:
                    dv=t.get('deviceInfo') or {}
                    ticket_meta[t['id']]={k:t.get(k) for k in ['id','status','createdAt','updatedAt']}
                    ticket_meta[t['id']].update(user_id=str(dv.get('userId') or dv.get('characterId') or ''),server_id=str(dv.get('serverId') or ''),version=dv.get('storeVersion',''))
            else:messages[path.split('ticketId=')[1]]=data or []
            return data
        mod.ark=captured_ark
        # New shadow state means enumerate matches, not consume global seen flags.
        candidates.update(mod.aics_bugs({'aics_seen':[]}))
        jira=mod.jira_open_bugs()
        ja=read(Path.home()/'.jira-auth.json',{})
        previous={x['id']:x for x in old.get('records',[])}
        for x in previous.values():candidates.setdefault(x['id'],x.get('source_record',{}))
        records=[]
        for key,source in sorted(candidates.items()):
            tid=key.removeprefix('AICS-');meta=ticket_meta.get(tid,{})
            prev=previous.get(key,{})
            linked=[k for k,v in jira.items() if v.get('aics_sid') and tid.startswith(v['aics_sid'])]
            linked=sorted(set(linked+prev.get('jira_keys',[])+followups.get(key,{}).get('jira_keys',[])))
            statuses=[]
            for jk in linked:
                response=mod.requests.get(mod.JIRA+'/rest/api/2/issue/'+jk,auth=(ja['user'],ja['token']),verify=False,timeout=30,params={'fields':'summary,status,assignee,updated,resolution'})
                response.raise_for_status();f=response.json()['fields']
                statuses.append({'key':jk,'summary':f.get('summary',''),'status':(f.get('status') or {}).get('name',''),'assignee':(f.get('assignee') or {}).get('displayName',''),'updated':f.get('updated'),'url':mod.JIRA+'/browse/'+jk})
            summary=plain(source.get('summary') or prev.get('summary') or '待核实玩家反馈')
            cs_text=plain(source.get('cs_text') or '')
            player=re.search(r'玩家\s+(\d+)',cs_text);server=re.search(r'服\s+(\d+)',cs_text)
            rec={'id':key,'ticket_id':tid,'summary':summary,'aics_status':meta.get('status') or prev.get('aics_status') or '未回读','user_id':meta.get('user_id') or prev.get('user_id') or (player.group(1) if player else ''),'server_id':meta.get('server_id') or prev.get('server_id') or (server.group(1) if server else ''),'version':meta.get('version') or prev.get('version',''),'jira_keys':linked,'jira':statuses,'aics_url':'https://igame.tap4fun.com/#/aics/all?ticketId='+quote(tid)+'&gameId=1090','source_record':source,'source_stage':source.get('stage',''),'source_text':cs_text[:2400],'followup':followups.get(key,{})}
            if tid in messages:
                rec['player_quotes']=[plain(m.get('content',''))[:700] for m in messages[tid] if str(m.get('sender','')).upper() in ['PLAYER','USER'] and m.get('content')][-3:]
            else:rec['player_quotes']=prev.get('player_quotes',[])
            records.append(rec)
        result.update(records=records,collected_at=now,last_success_at=now,fetch_status='ok',error=None,scan={'source':'现有AICS检索器 aics_bugs / jira_open_bugs','page_limit':3,'page_size':100,'recent_hours':36,'scanned_rows':sum(x['rows'] for x in audit if x['path']=='/ticket/all/page'),'coverage':'本轮沿用现有近36小时/最多300工单检索，并合入已有远航赛跟进存量；不是全历史穷尽检索','global_loop_state_modified':False,'outbound_messages_sent':False},jira_unmatched=[{'key':k,**v} for k,v in jira.items() if not any(k in r['jira_keys'] for r in records)])
        result['source_warnings']=[source_warning] if source_warning else []
        result['scan']['legacy_state_fallback']=bool(source_warning)
        if source_warning:result['scan']['coverage']+='；'+source_warning
        save(folder/'aics_query_audit.json',{'queried_at':now,'requests':audit,'ticket_meta':ticket_meta})
        for tid,msgs in messages.items():
            if any(r['ticket_id']==tid for r in records):save(folder/('messages_'+tid+'.json'),msgs)
    except Exception as exc:
        # Never turn a failed source into zero bugs or block the BI monitor.
        result.update(fetch_status='error',error='AICS/Jira读取失败：'+type(exc).__name__+'；保留上次条目',records=old.get('records',[]))
    for r in result.get('records',[]):
        f=copy.deepcopy(followups.get(r['id'],r.get('followup',{})))
        if f.get('verified_online') and not Path(f.get('evidence_file','')).is_file():
            f['verified_online']=False;f['phase']='待验证'
            f['next_step']='缺少可读取的线上验证证据，保留待验证状态。'
        r['followup']=f
    save(folder/'bugs_state.json',result);save(ROOT/'bugs_state.json',result)
    return result

def refresh():
    import msvcrt
    handle=(ROOT/'.bug-run.lock').open('a+b')
    if handle.seek(0,2)==0:handle.write(b'0');handle.flush()
    handle.seek(0)
    try:msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:
        handle.close();return cached()
    try:return _refresh()
    finally:
        handle.seek(0);msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1);handle.close()

if __name__=='__main__':
    value=refresh();print(json.dumps({'status':value['fetch_status'],'records':len(value.get('records',[])),'collected_at':value.get('collected_at'),'snapshot':value['snapshot']},ensure_ascii=False))
