import sys
sys.dont_write_bytecode=True
import pathlib,json,re,datetime as dt,collections,hashlib
R=pathlib.Path(__file__).parent;TZ=dt.timezone(dt.timedelta(hours=8))
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
def plain(x):return re.sub(r'\s+',' ',re.sub('<[^>]*>',' ',x or '')).strip()
def when(x):return dt.datetime.fromtimestamp(x/1000,TZ).isoformat() if isinstance(x,(int,float)) else None
s=read(R/'shortlist.json');jira_path=R.parent/'jira_index'/'index.json';jira=read(jira_path)['issues'] if jira_path.exists() else []
all_records=[]
for entry in s['selected']:
 tid=entry['ticketId'];f=R/'messages'/(tid+'.json');meta=entry['metadata'];dv=meta.get('deviceInfo') or {}
 if not f.exists():continue
 raw=read(f);msgs=raw['messages'];players=[];attachments=[];remarks=[]
 for m in msgs:
  sender=m.get('sender');player=sender not in ['SYSTEM','CUSTOMER','AI',None]
  if player and (m.get('messageType')=='CHAT_MESSAGE' or m.get('files')):
   players.append({'messageId':m.get('id'),'at_bjt':when(m.get('createdAt')),'createdAt_epoch_ms':m.get('createdAt'),'sender':sender,'messageType':m.get('messageType'),'original':m.get('content'),'plain_original':plain(m.get('content')),'official_translations':m.get('translateDetails') or [],'files':m.get('files') or []})
   for a in m.get('files') or []:attachments.append({'messageId':m.get('id'),'at_bjt':when(m.get('createdAt')),'file':a,'visual_reviewed_this_inventory':False})
  if m.get('messageType')=='REMARK' and sender in ['AI','SYSTEM']:
   remarks.append({'messageId':m.get('id'),'at_bjt':when(m.get('createdAt')),'sender':sender,'content':m.get('content'),'plain':plain(m.get('content'))})
 alltext=' '.join(str(m.get('content') or '') for m in msgs)
 ai=sorted(set(re.findall(r'\bAI-\d+\b',alltext)));mentioned_x3=sorted(set(re.findall(r'\bX3NEW-\d+\b',alltext)))
 links=[]
 for j in jira:
  exact=tid in (j.get('aics_ticket_ids') or []);prefix=any(tid.startswith(x) for x in j.get('session_prefixes') or [] if len(x)>=12);ai_match=bool(set(ai)&set(j.get('ai_keys') or []))
  if exact or prefix or ai_match or j['key'] in mentioned_x3:
   links.append({'key':j['key'],'summary':j.get('summary'),'status':j.get('status'),'status_category':j.get('status_category'),'assignee':j.get('assignee'),'url':j.get('url'),'match_basis':(['exact_ticket'] if exact else [])+(['session_prefix'] if prefix else [])+(['AI_key'] if ai_match else [])+(['AICS_text_mentions_key'] if j['key'] in mentioned_x3 else []),'production_recovered_not_verified':True,'latest_comments':j.get('latest_comments3') or j.get('latest_comments') or [],'git_links':j.get('git_links') or []})
 rec={'ticketId':tid,'ai_keys':ai,'user_id':dv.get('userId') or dv.get('characterId'),'server_id':dv.get('serverId'),'game_lang':dv.get('gameLang'),'store_version':dv.get('storeVersion'),'created_at_bjt':when(meta.get('createdAt')),'updated_at_bjt':when(meta.get('updatedAt')),'createdAt_epoch_ms':meta.get('createdAt'),'updatedAt_epoch_ms':meta.get('updatedAt'),'ticket_status':meta.get('status'),'ticket_end_at_bjt':when(meta.get('ticketEndTime')),'customerProcessing':meta.get('customerProcessing'),'inService':meta.get('inService'),'tags':[{'firstLevelTag':t.get('firstLevelTag'),'secondLevelTag':t.get('secondLevelTag')} for t in meta.get('tags') or []],'selection_reasons':entry['reasons'],'known8_main_issue_excluded':entry['known8'],'candidate_kind':'known8_secondary_issue_review_only' if entry['known8'] else 'new_inventory_candidate_not_confirmed_bug','player_messages':players,'attachments':attachments,'AI_summary_separate':[r for r in remarks if 'AI总结' in r['plain'] or 'AI-' in r['plain'] or '【' in r['plain']],'other_AI_remarks_separate':[r for r in remarks if not ('AI总结' in r['plain'] or 'AI-' in r['plain'] or '【' in r['plain'])],'linked_X3NEW':links,'X3NEW_mentions_unvalidated':mentioned_x3,'aics_url':'https://igame.tap4fun.com/#/aics/all?ticketId='+tid+'&gameId=1090','raw_messages_file':str(f.relative_to(R)),'raw_message_count':len(msgs),'queried_at':raw['queried_at'],'diagnosis':'NOT_DIAGNOSED_IN_INVENTORY'}
 all_records.append(rec)
pages=[read(p) for p in sorted(R.glob('page_[0-9][0-9].json'))];rows=[r for p in pages for r in p['rows']];uni={r['id']:r for r in rows};cut=dt.datetime.fromisoformat(s['recent_since']).timestamp()*1000
coverage={'scope':'X3 production game1090 region201; no festival/module filter; read-only metadata plus shortlisted original conversations','recent_since_bjt':s['recent_since'],'list_pages':len(pages),'page_size':100,'metadata_rows':len(rows),'unique_tickets':len(uni),'duplicate_rows':len(rows)-len(uni),'max_pages_reached':len(pages)==10,'last_page_full':len(pages[-1]['rows'])==100,'list_request_contract':{'path':'POST /ark/ticket/all/page','body':{'pageIndex':'1..10','pageSize':100,'waitTimeAsc':False}},'list_order_observation':'createdAt and updatedAt non-monotonic in pages1..9; no old-createdAt early stop; page10 sorted updatedAt but endpoint not a guaranteed stable full-history sort','list_oldest_created_bjt':when(min(r.get('createdAt') or 10**15 for r in rows)),'list_oldest_updated_bjt':when(min(r.get('updatedAt') or 10**15 for r in rows)),'list_newest_updated_bjt':when(max(r.get('updatedAt') or 0 for r in rows)),'unique_recent_updated_tickets':sum((r.get('updatedAt') or r.get('createdAt') or 0)>=cut for r in uni.values()),'selected_tickets':len(s['selected']),'readback_succeeded':len(all_records),'new_candidates':sum(not r['known8_main_issue_excluded'] for r in all_records),'known8_secondary_reviews':sum(r['known8_main_issue_excluded'] for r in all_records),'known8_complete_ticket_ids':s['known8_ids'],'message_concurrency_max':4,'tag_or_visible_message_shortlist_only':True,'remaining_blind_spots':['Not all historical X3 tickets: hard cap10pages1000 metadata; page11+ not scanned.','List mutates during pagination; duplicates recorded and missing/moved entries possible.','Original messages only fetched for objective shortlisted tickets, not all1000.','No BUG tag and no visible last-player anomaly keyword can be missed.','Closed tickets older than72h excluded unless one ofknown8 secondary review.','Attachments preserved as metadata/URLs; not visually reviewed in this inventory; no claims based on AI image description.','AICS completed/solved status does not establish defect fixed.','Jira matches are associations; Jira status/comments do not prove production fix.'],'jira_index_source':str(jira_path),'business_mutations':0,'outbound_messages':0,'global_loop_started':False,'global_state_modified':False}
save('coverage.json',coverage)
save('candidates.json',{'coverage':coverage,'candidates':all_records})
compact=[]
for r in all_records:
 summaries=[x['plain'] for x in r['AI_summary_separate'] if 'AI总结' in x['plain']]
 compact.append({'ticketId':r['ticketId'],'AI':r['ai_keys'],'uid':r['user_id'],'server':r['server_id'],'status':r['ticket_status'],'known8':r['known8_main_issue_excluded'],'jira':[{k:x[k] for k in ['key','status','summary']} for x in r['linked_X3NEW']],'AI_summary_not_primary':summaries[:2],'first_player_originals':[p['plain_original'] for p in r['player_messages'][:3]],'player_translations':[x.get('translateContent') for p in r['player_messages'][:3] for x in p['official_translations'] if x.get('lang') in ['cn','zh','zh-CN']],'attachments':len(r['attachments'])})
save('review_digest.json',compact)
save('evidence_manifest.json',[{'file':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(R.glob('page_*.json'))+sorted((R/'messages').glob('*.json'))])
print(json.dumps(coverage,ensure_ascii=False,indent=2))
