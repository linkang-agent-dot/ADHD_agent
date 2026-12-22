import re,subprocess,sys,json
sha='f6c7136e730eebc837eb6152f41d4e798a064cd2';path=sys.argv[1];pat=re.compile(sys.argv[2]);s=subprocess.check_output(['git','-C','C:/x3-project','show',sha+':'+path]).decode('utf-8-sig')
if s.startswith('version https://git-lfs'):print('LFS content not materialized at commit; structure unverified');raise SystemExit
blocks=list(re.finditer(r'^--- !u!(\d+) &(\d+)\s*$',s,re.M));gos={};trs={};parent={};attrs={}
for i,m in enumerate(blocks):
 cls,fid=m.groups();body=s[m.end():blocks[i+1].start() if i+1<len(blocks) else len(s)];line=s.count('\n',0,m.end())+1
 if cls=='1':
  n=re.search(r'm_Name: (.*)',body);a=re.search(r'm_IsActive: (\d+)',body);gos[fid]={'name':n.group(1).strip() if n else '?','line':line,'active':a.group(1) if a else '?'}
 if cls in ['4','224']:
  g=re.search(r'm_GameObject: \{fileID: (\d+)\}',body);f=re.search(r'm_Father: \{fileID: (\d+)\}',body)
  if g:trs[fid]=g.group(1);parent[fid]=f.group(1) if f else '0';attrs[fid]=re.findall(r'(m_(?:AnchorMin|AnchorMax|AnchoredPosition|SizeDelta|Pivot|LocalScale): .*)',body)
def nodepath(t,seen=None):
 seen=seen or set()
 if t in seen:return '?'
 seen.add(t);name=gos.get(trs.get(t),{}).get('name','?');p=parent.get(t,'0');return (nodepath(p,seen)+'/' if p in trs else '')+name
hits=[]
for t,g in trs.items():
 n=gos.get(g,{});p=nodepath(t)
 if pat.search(p):hits.append({'path':p,**n,'rect':attrs.get(t)})
print(json.dumps({'source':path,'sha':sha,'matched_nodes':hits[:32],'match_count':len(hits)},ensure_ascii=False,indent=2))
