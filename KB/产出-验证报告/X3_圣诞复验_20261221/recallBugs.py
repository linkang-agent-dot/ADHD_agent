from pathlib import Path
import json,re,datetime,collections,os
h=Path.home()
keys=r'典藏返场|惊喜藏品屋|PayGachaRerun|大富翁|MonsterMonopoly|圣夜号|圣夜航迹|夜蕾炮姬|101711|104011|圣诞特惠|圣诞狂欢特惠|冬日公主|赛米拉.{0,8}互动|圣诞巡航'
bug=r'BUG|修复|漏|闪退|不对|缺失|卡死|丢失|卡住|不动|重复|回退|无法|黑屏|白块|不显示|失败|异常|没了|不出|没出|问题|报错|变形|未通过|不生效|太大|超时|挡住|错位|打不开|白屏|穿帮|不播'
unsafe=r'token|password|secret|auth|cookie|bearer|https?://|(?:eyJ|glpat-)|[A-Za-z0-9+/]{48,}'
files=[p for p in (h/'.codex/sessions/2026/12').glob('*/*.jsonl') if int(p.parent.name)>=14]+[p for p in (h/'.claude/projects').glob('*/*.jsonl') if p.stat().st_mtime>=datetime.datetime(2026,12,14).timestamp()]
print('files',len(files),sum(p.stat().st_size for p in files)//1000000,flush=True)
out=[]
for p in sorted(files,key=lambda p:p.stat().st_mtime,reverse=True):
 codex='.codex' in str(p)
 msgs=[]
 with p.open('rb') as f:
  for line in f:
   if len(line)>1800000 or (codex and b'"type":"event_msg"' not in line):continue
   try:d=json.loads(line)
   except:continue
   if codex:
    a=d.get('payload',{})
    if a.get('type') not in ['user_message','agent_message']:continue
    user=a['type']=='user_message';v=a.get('message','')
    if not user and a.get('phase')=='commentary':continue
   else:
    if d.get('type') not in ['user','assistant'] or d.get('isMeta'):continue
    a=d.get('message',{});user=d['type']=='user';v=a.get('content','')
    if isinstance(v,list):v=' '.join(k.get('text','') for k in v if k.get('type')=='text')
   if not isinstance(v,str) or len(v)>5000 or not v or v.startswith(('<','# AGENTS','[CODEX')):continue
   msgs.append((str(d.get('timestamp',''))[:16],user,v))
 if any('再看看其他对话里面BUG的记录' in v or '我们先准备把客户端的内容往dev' in v for _,_,v in msgs):continue
 tag=''
 for stamp,u,v in msgs:
  hits=re.findall(keys,v,re.I)
  if hits:tag=hits[0]
  if not tag or (not u and not hits):continue
  for l in v.splitlines():
   if not re.search(bug,l,re.I) or re.search(unsafe,l,re.I) or (not u and not re.search(keys,l,re.I) and len(v)>600):continue
   out.append([stamp,'U' if u else 'A',p.stem[-9:],tag,l[:180]])
Path('relevant-bugs.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
print(len(out),collections.Counter(x[3] for x in out).most_common(15))
