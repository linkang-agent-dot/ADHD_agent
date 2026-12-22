import pathlib,json,re,subprocess,hashlib,datetime as dt
R=pathlib.Path(__file__).resolve().parent;repo=r'C:\x3-project';ref='888ec34f0f6d8d0eb9a42e67705430c504319b25'
(R/'response_source').mkdir(exist_ok=True)
paths=['client/Assets/TFWCore/Script/Common/MsgDispatcher.cs','client/Assets/TFWCore/Script/Common/Message/AsyncResponse.cs','server/ServerCommon/Modules/Entity/SessionEntity.cs','server/ServerCommon/ServerSwitch.cs','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs']
manifest=[]
for p in paths:
 b=subprocess.check_output(['git','show',ref+':'+p],cwd=repo);out=R/'response_source'/pathlib.Path(p).name;out.write_bytes(b)
 manifest.append({'ref':ref,'path':p,'snapshot':str(out.relative_to(R)),'sha256':hashlib.sha256(b).hexdigest(),'equals_4cdb':b==subprocess.check_output(['git','show','4cdbb11f1114365b904bd557a05d15209e4e597b:'+p],cwd=repo)})
def save(n,x):(R/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
save('response_source_manifest.json',manifest)
save('response_path.json',{'source_ref':ref,'framework_unchanged_from_4cdb':all(x['equals_4cdb'] for x in manifest[:4]),'incoming_requests':'MsgDispatcher.Log uses Info to print incoming receiver[ID].Meta->Req JSON','outgoing':'AsyncResponse Gate Reply and SessionEntity.SendMsgToClient call TraceSendToClient; cspb messages serialized as SendToClient[UID]->MsgName:JSON','production_boundary':'Release requires ENABLE_FRAMEWORK_VERBOSE_LOG; default only local/dev/beta true, gold false. No runtime switch was read or changed.','task_identity_payload':'TaskOpAck includes activityId/type/slot/op/errCode, not cfg or progress. Success calls UpdateClientActivityData; UpdateActivityDatasNtf.activities contains complete ActivityItemInfo including guildRegattaData.','control_result':'Actual old successful labels and known-positive one-minute window also timeout60s; no successful current response query.','not_attempted':'No production verbose flag change; no new GM; no platform API enumeration'})
folder=pathlib.Path.home()/'.claude'/'projects'/'C--Users-linkang'
files=sorted(folder.glob('*.jsonl'),key=lambda p:p.stat().st_mtime,reverse=True)[:12]
hist=pathlib.Path.home()/'.claude'/'history.jsonl'
if hist.exists():files.insert(0,hist)
rx=re.compile(r'服务器查询|server.?query|query-operate|FindRawAsync|(?:prod|gold).{0,25}mongo|mongo.{0,25}(?:prod|gold)',re.I)
hits=[];coverage=[]
for p in files:
 count=0
 with p.open(encoding='utf-8',errors='replace') as f:
  for i,line in enumerate(f,1):
   m=rx.search(line)
   if not m:continue
   count+=1
   # Only bounded context around the query phrase, never full tool/auth records.
   context=line[max(0,m.start()-80):m.end()+180]
   context=re.sub(r'eyJ[A-Za-z0-9_\-.]{30,}','[JWT_REDACTED]',context)
   context=re.sub(r'(?i)(token|password|secret|authorization)[\\"\s:=]+[^,\s}]{6,}',r'\1:[REDACTED]',context)
   hits.append({'file':p.name,'line':i,'match':m.group(0),'context':context})
 coverage.append({'file':str(p),'size':p.stat().st_size,'matches':count})
save('historical_query_search.json',{'searched_at':dt.datetime.now().astimezone().isoformat(),'scope':'Claude history plus latest12 main transcripts; related memory and KB/skills search separately found only historical prod Mongo unknown, beta supported. Not a universal absence claim.','coverage':coverage,'hits':hits})
print('response snapshots',len(manifest),'history files',len(files),'hits',len(hits))
for h in hits[:12]:print(h['file'],h['line'],h['match'],h['context'][:200])
