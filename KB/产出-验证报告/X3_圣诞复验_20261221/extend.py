from resources import *
source=blobs(df,dk+[gacha,club]+[p for p in assets if p.endswith('.meta')])
def prepare(t,r):
 w=wt(t)
 old=blobs(r,dk+[ab,gacha,club])
 edits={}
 keys={}
 for p,v in source.items():
  if '/Path_' not in p:continue
  for k,path in re.findall(rb'    - key: (\S+)\n      objPath: ([^\n]+)',v):
   if 'client/'+path.decode() in assets:
    keys[k]=path
    d=edits.get(p,old[p])
    assert k not in d and d.count(b'    values:\n')==1
    edits[p]=d.replace(b'    values:\n',b'    - '+k+b'\n    values:\n')+b'    - key: '+k+b'\n      objPath: '+path+b'\n'
 found=set()
 for p,v in source.items():
  if '/Display_' not in p:continue
  for m in re.finditer(rb'  - key: (\S+)\n    type: .*?\n    desc: .*?\n    guid: (\w+)\n    exportCode: (\d)\n',v):
   k=b'DK_'+m[1]
   if k not in keys:continue
   assert m[2] in source['client/'+keys[k].decode()+'.meta'] and m[3]==b'0',k
   assert m[1]+b'\n' not in old[p]
   edits[p]=edits.get(p,old[p])+m[0].replace(b'desc: \n',b'desc:\n')
   found.add(k)
 assert found==set(keys) and len(keys)==17,(len(keys),set(keys)-found)
 table=next(p for p in dk if p.endswith('tableResInfo.txt'))
 add=sorted((set(source[table].splitlines())&set(keys))-set(old[table].splitlines()))
 edits[table]=old[table].rstrip(b'\n')+b'\n'+b''.join(k+b'\n' for k in add)
 anchor=b'            "Assets/Res/Video/DownloadVideo/AbyssVideo",'
 assert old[ab].count(anchor)==1
 edits[ab]=old[ab].replace(anchor,b'            "Assets/Res/Video/MonsterMonopoly",\n'+anchor)
 edits[club]=source[club]
 v=source[gacha]
 methods=v[v.index('        // 发抽奖请求前记下'.encode()):v.index('        // 「英雄美酒'.encode())]
 d=old[gacha]
 for anchor,rep in [(b'            var errCode = Meta.ReqPayGachaDoGacha',b'            SnapshotOwnPopupItems();\n'),(b'        private void KillSpin()',methods),(b'        private List<EndowItemData> mPendingEndowItems;',b'        private readonly HashSet<int> mOwnPopupItemIds = new();\n')]:
  assert d.count(anchor)==1,anchor
  d=d.replace(anchor,rep+anchor)
 assert d.count(b'var items = mPendingEndowItems;')==1
 edits[gacha]=d.replace(b'var items = mPendingEndowItems;',b'var items = ExcludeOwnPopupItems(mPendingEndowItems);')
 for p,d in edits.items():
  if '/Path_' in p:assert re.findall(rb'^    - (DK_[^\n]+)',d,re.M)==re.findall(rb'^    - key: (DK_[^\n]+)',d,re.M),p
  (w/p).write_bytes(d)
 run(w,'add','--',*edits)
 print(t,len(keys),len(add),len(methods),flush=True)
 Path('preload-'+t+'.txt').write_text('\n'.join(sorted(assets+mono+[atlas]+list(edits))))
for t,r in zip(targets,refs[2:]):prepare(t,r)
