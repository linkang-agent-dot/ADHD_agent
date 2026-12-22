from objects import *
import csv
w=Path('C:/x3p-wt-df-video-1217')
root=w/'client'
head='d989dc06b6278ddddb6dd284df319c7bdf278ed7'
t=tree(head)
data=dict(blobs({p:k for p,k in t.items() if p.endswith(('/UIActvMonsterMonopoly.prefab','/UIXmasCannon.prefab')) or ('MonsterMonopoly/' in p or '/XmasCannon/' in p) and p.endswith('.mp4.meta')}))
guid={re.search(rb'guid: (\w+)',b)[1].decode():p[:-5] for p,b in data.items() if p.endswith('.meta')}
stage=(root/'Assets/Scripts/UI/Actv/MonsterMonopolyVideoStage.cs').read_text(encoding='utf8')
names=re.findall('"([^"]+)"',stage.split('string[] ClipNames')[1].split('};')[0])
seen=[]
for p,b in data.items():
 if not p.endswith('.prefab'):continue
 old=b.decode()
 new=(root/p).read_text(encoding='utf8')
 assert '32900000' not in new
 if 'Monopoly' in p:
  paths=[guid[k] for k in re.findall('fileID: 32900000, guid: (\\w+)',old)]
  assert paths==['Assets/Res/Video/MonsterMonopoly/'+n+'.mp4' for n in names] and len(names)==37
  seen.extend(paths)
 else:
  blocks={m[1]:m[2] for m in re.finditer(r'--- !u!\d+ &(-?\d+)\r?\n(.*?)(?=--- !u!|\Z)',old,re.S)}
  for block in blocks.values():
   m=re.search('fileID: 32900000, guid: (\\w+)',block)
   if not m:continue
   obj=blocks[re.search(r'm_GameObject: {fileID: (-?\d+)',block)[1]]
   n=int(re.search('m_Name: Clip(\\d+)',obj)[1])
   path=guid[m[1]]
   assert path.endswith(str(n+1)+'.mp4'),(path,n)
   seen.append(path)
  assert new.count('m_DataSource: 1')==7
assert len(set(seen))==44
index=tree(sp.check_output(['git','-C',str(w),'write-tree']).decode().strip())
for p in t:
 if '/XmasCannon_GuidePoster' in p:
  dest='Assets/Res/UI/Spirits/XmasCannon/'+Path(p).name
  assert index[dest]==t[p]
print('44/44 matched, 3 posters unchanged')
out=Path('fix-result');out.mkdir(exist_ok=True)
(out/'DF-video.patch').write_bytes(sp.check_output(['git','-C',str(w),'diff','--cached','--binary','--full-index','HEAD']))
sp.run(['git','-C',str(w),'apply','--cached','--check','--reverse',str((out/'DF-video.patch').resolve())],check=True)
print('patch reverse check OK')


