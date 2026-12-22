from pathlib import Path
import subprocess as sp,sys,shutil,hashlib,json
root=Path('C:/x3-project')
base=Path('D:/X3Worktrees/qa-xmas1221')
shop=Path(str(base)+'-shop')
art=Path('D:/X3Worktrees/xmas-carnival-special')
gs=Path('E:/X3Worktrees/xmas-cannon-nikke-df-20261212/server/GameServer/bin/Release/net8.0/Assets/Res/Config/ProtoGen')
cl=root/'client/Assets/Res/Config/ProtoGen'
bak=Path('D:/X3Worktrees/local1221bak')
def git(*args):return sp.check_output(['git','-C',str(root),*args])
def h(b):return hashlib.sha256(b).hexdigest()
def apply():
 changes={}
 files=git('diff','--name-only','origin/dev_festival...b2b0adf8697').decode().splitlines()
 for p in files:
  if p.endswith('.cs') or p.endswith('Path_Activity.asset'):
   patch=git('diff','origin/dev_festival...b2b0adf8697','--',p)
   f=root/p
   tmp=bak/'staged'/p
   tmp.parent.mkdir(parents=True,exist_ok=True)
   tmp.write_bytes(f.read_bytes().replace(b'\r\n',b'\n'))
   sp.run(['git','apply','--ignore-space-change','--whitespace=nowarn','-'],input=patch,cwd=bak/'staged',check=True)
   changes[f]=tmp.read_bytes()
  if '.png' in p:
   assert not (root/p).exists()
   changes[root/p]=(art/p).read_bytes()
 p='client/Assets/Scripts/UI/Actv/XmasCannon/UIXmasCannon.cs'
 changes[root/p]=(base/p).read_bytes()
 for name in ['ActvOnline.bytes','ChainPack.bytes','Pack.bytes','Reward.bytes','i18n/cn.bytes']:
  b=(shop/'gdconfig/temp_dev/ProtoGen'/name).read_bytes()
  changes[cl/name]=b
  if '/' not in name:changes[gs/name]=b
 for folder in (gs,cl):
  f=folder/'AllTableDataMd5.txt'
  lines=f.read_bytes().splitlines(keepends=True)
  count=0
  for i,l in enumerate(lines):
   k=l.split(b' : ')[0].decode('utf8')
   if folder/k in changes:
    lines[i]=l.replace(l.split(b' : ')[1].strip(),hashlib.md5(changes[folder/k]).hexdigest().encode());count+=1
  print(folder,count)
  assert count>=4
  changes[f]=b''.join(lines)
 assert not (bak/'manifest.json').exists()
 m={}
 for i,(f,b) in enumerate(changes.items()):
  prev=f.read_bytes() if f.exists() else None
  if prev!=None:(bak/str(i)).write_bytes(prev)
  m[str(f)]=[str(i) if prev!=None else None,h(b)]
 (bak/'manifest.json').write_text(json.dumps(m))
 for f,b in changes.items():f.write_bytes(b)
 print('written',len(changes))
def restore():
 m=json.loads((bak/'manifest.json').read_text())
 for p,(i,sha) in m.items():
  f=Path(p)
  if i is not None and f.read_bytes()==(bak/i).read_bytes():continue
  if not f.exists() and i is None:continue
  if h(f.read_bytes())!=sha:print('changed',p);continue
  if i is None:
   assert 'img_Activity_xmas_special_' in f.name and f.is_relative_to(root)
   (bak/'qa-assets').mkdir(exist_ok=True)
   shutil.move(str(f),bak/'qa-assets'/f.name)
  else:f.write_bytes((bak/i).read_bytes())
 print('unrestored',[p for p,(i,sha) in m.items() if (Path(p).exists() if i==None else Path(p).read_bytes()!=(bak/i).read_bytes())])
if __name__=='__main__':{'apply':apply,'restore':restore}[sys.argv[1]]()
