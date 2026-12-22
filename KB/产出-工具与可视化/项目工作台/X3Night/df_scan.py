from objects import *
from isogit import sync
from collections import defaultdict,Counter,deque
import csv,json
from functools import lru_cache
def scan(ref,out):
 assert re.fullmatch('[a-f0-9]{40}',ref)
 out=Path(out);out.mkdir(exist_ok=True,parents=True)
 if ref not in available():sync(ref)
 t=tree(ref)
 src={p:b.decode('utf-8-sig') for p,b in blobs({p:k for p,k in t.items() if p==MARK or p.startswith(BASE) and p.endswith(('.cs','.txt'))})}
 cs=src[BASE+'AssetBundleCollect.cs']
 assert 'SeparateOnDemandVideoFolders.Contains(normalizedFolder)' in cs and 'MainPromotionGate.FindViolations' in cs
 split=set(re.findall('"([^"]+)"',cs.split('HashSet<string> SeparateOnDemandVideoFolders')[1].split('};')[0]))
 force=tuple(v+'/' for k,v in re.findall('const string (\\w+_PATH) = "([^"]+)";',cs) if k+',' in cs.split('CannotEditBuildMarkFolders')[1].split('};')[0])
 def paths(p):return [l.strip() for l in src[p].splitlines() if l.strip() and not l.strip().startswith('#')]
 allowed=paths(BASE+'LegacyAllowedMainPromotions.txt')
 assert len(set(allowed))==len(allowed) and all(l.startswith('Assets/Res/') and not re.search(r'[*?\\]|/$',l) for l in allowed)
 allowed=set(allowed)
 layout={q for p in src if p.endswith('OnDemand.txt') for q in paths(p) if q.startswith('Assets/Res/')}
 exts=('.prefab','.mat','.controller','.anim','.asset','.playable','.unity','.overridecontroller','.spriteatlas','.spriteatlasv2','.mask','.rendertexture')
 video=('.mov','.mp4','.webm','.avi','.m4v','.ogv')
 ids={};deps={};sizes={};opaque=[];scanned=Counter()
 def wanted(p):return p.startswith(('Assets/Res/','Assets/Resources/')) and (p.lower().endswith(('.meta',)+exts) or p.startswith('Assets/Res/Video/') and p.lower().endswith(video))
 for p,b in blobs({p:k for p,k in t.items() if wanted(p)}):
  if p.endswith('.meta'):
   m=re.search(rb'(?m)^guid: ([a-f0-9]{32})',b)
   if m:ids[m[1].decode()]=p[:-5]
  elif p.lower().endswith(video):
   m=re.search(rb'(?m)^size (\d+)',b[:180]) if b.startswith(b'version https://git-lfs') else None
   sizes[p]=int(m[1]) if m else len(b)
  elif b.lstrip(b'\xef\xbb\xbf').startswith((b'%YAML',b'--- !u!')):
   scanned[Path(p).suffix]+=1
   deps[p]={};start=0;n=1
   for m in re.finditer(rb'\bguid: ([a-f0-9]{32})',b):
    n+=b.count(b'\n',start,m.start());start=m.start();deps[p].setdefault(m[1].decode(),n)
  else:opaque.append(p)
 marks={ids.get(g,g):int(m) for g,m in re.findall(r'- guid: ([a-f0-9]{32})\s+markType: (\d+)',src[MARK])}
 assert marks and split
 @lru_cache(None)
 def route(p):
  if p.startswith(force):return 0,'强制 INSTALL'
  if p in layout:return 1,'按需清单'
  if p.lower().endswith(('.png','.jpg','.jpeg','.tga')) and (p.startswith(tuple('Assets/Res/UI/Spirits/'+x for x in ['Role/SeaVow/','Role/SeaVowEnvelope/','Role/HeroClubBg/','Personalise/AvatarFrame/Img_Player_AvatarFrame_seavow_'])) or ('_Skin' in p and p.startswith(('Assets/Res/UI/Spirits/Role/Character Portraits/','Assets/Res/UI/Spirits/Role/HeroCard/'))) or (p.startswith('Assets/Res/UI/Spirits/Club/images/mask/') and p.endswith('90_mask.png'))):return 1,'原生布局自动按需'
  d=p.rpartition('/')[0]
  while d:
   if d in marks:return marks[d],d
   d=d.rpartition('/')[0]
  return (0,'Resources') if p.startswith('Assets/Resources/') else (1,'默认 DOWNLOAD')
 folders=defaultdict(list)
 for p in sizes:folders[p.rsplit('/',1)[0]].append(p)
 journey=set(re.findall('"(Assets/Res/Video/[^\"]+)"',src[BASE+'AssetBundleCollect.HealingJourney.cs'].split('string[] HealingJourneyVideoFolders')[1].split('};')[0]))
 videos=[]
 for f,files in sorted(folders.items()):
  m,r=route(files[0])
  kind=('驻包' if not m else '逐段拆分' if f in split else '特殊收集' if f in ('Assets/Res/Video/DownloadVideo/HealBathVideo','Assets/Res/Video/HeroClubVideo','Assets/Res/Video/HeroClubPuzzleVideo') or f in journey else '多段可能合包' if len(files)>1 else '单文件')
  videos.append([f,len(files),round(sum(sizes[p] for p in files)/2**20,2),round(max(sizes[p] for p in files)/2**20,2),kind,r])
 refs=defaultdict(list);adj=defaultdict(list)
 for p,items in deps.items():
  for g,line in items.items():
   q=ids.get(g,'')
   if q.startswith('Assets/Res/') and q in t:
    if p.endswith('.prefab') and route(q)[0]:refs[q].append([p,line,route(p)[0]])
    adj[p].append(q)
 seen={p:None for p in deps if not route(p)[0]};todo=deque(sorted(seen))
 while todo:
  p=todo.popleft()
  for q in sorted(adj[p]):
   if q not in seen:seen[q]=p;todo.append(q)
 risks=[]
 for p in sorted(seen):
  if route(p)[0] and p not in allowed:
   path=[p]
   while seen[path[-1]]:path.append(seen[path[-1]])
   risks.append([p,route(p)[1],' -> '.join(reversed(path))])
 def table(name,head,rows):
  with open(out/(name+'.csv'),'w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(head);w.writerows(rows)
 table('视频目录',['目录','段数','总MiB','最大单段MiB','推断','标记来自'],videos)
 table('静态引用候选',['目标','标记来自','最短引用链'],risks)
 table('预制体直引',['目标','预制体','行号','来源按需','基线内'],([q,p,i,m,int(q in allowed)] for q in sorted(refs) for p,i,m in refs[q]))
 table('未解析',['路径'],([x] for x in opaque))
 table('目录标记',['路径或未解析GUID','类型'],([x,'DOWNLOAD' if y else 'INSTALL'] for x,y in sorted(marks.items())))
 table('视频直引',['目标','预制体','行号','来源按需','基线内','大小MiB'],([q,p,i,m,int(q in allowed),round(sizes[q]/1048576,3)] for q in sorted(refs) if q in sizes for p,i,m in refs[q]))
 stats=dict(registered=sorted(split),unmatched=sorted(split-set(folders)),sha=ref,marks=len(marks),missingMarks=[k for k in marks if '/' not in k],baseline=len(allowed),yaml=scanned,binary=len(opaque),videos=videos,candidates=len(risks),baselineHits=len([p for p in seen if p in allowed and route(p)[0]]),first=risks[:8],prefabs=sum(map(len,refs.values())),staticVideos=[x for x in risks if x[0] in sizes],videoRefs=sum(len(v) for q,v in refs.items() if q in sizes))
 (out/'scan.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
 return stats
if __name__=='__main__':
 v=scan(REF,Path('scan')/REF[:10]);print(v['yaml'],v['candidates'],v['binary']);print([x for x in v['videos'] if '多段' in x[4]])
