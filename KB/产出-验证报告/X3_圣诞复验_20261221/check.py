from pathlib import Path
import csv,subprocess,re,sys
x=Path('D:/X3Worktrees/xmas-carnival-special')
c=Path('E:/X3Worktrees/xmas-cannon-batch-1218')
def data(n):
 with (x/'gdconfig/tsv'/n).open(encoding='utf-8-sig',newline='') as f:
  yield from csv.reader(f,delimiter='\t')
def select(n,ids):
 out={}
 for r in data(n):
  if r and r[0] in ids:
   assert r[0] not in out
   out[r[0]]=r
 assert len(out)==len(ids),(n,len(out),len(ids))
 return out
def ids(i,n):return [str(k) for k in range(i,i+n)]
a=select('ActvOnline__ActvOnline.tsv',ids(10072441,3))
h=select('Pack__ChainPack.tsv',ids(22041,3))
p=select('Pack__Pack.tsv',ids(3735101,9)+ids(3735001,9))
rewards={}
for r in data('Reward__Reward.tsv'):
 if len(r)>6 and r[1] in ids(826738,9):rewards.setdefault(r[1],[]).append((r[3],r[5]))
for i in range(3):
 row=a[str(10072441+i)]; chain=h[str(22041+i)]
 assert row[4:8]==[chain[0],'63','1','0'] and '10024' in row and 'UICombinationPack' in row and row[9]=='6,99' and 'has_mecha' not in str(row)
 assert chain[4].split('|')==ids(3735101+3*i,3) and chain[7]=='5|0|0|0|2|0|0|2'
 for j,k in enumerate(chain[4].split('|')):
  pack=p[k];base=p[str(int(k)-100)]
  assert pack[6]==['19.99','49.99','99.99'][j] and pack[12]=='1' and pack[13]==str([826744,826738,826741][i]+j)
  assert all(pack[z]==base[z] for z in [6,7,20,40]),(k,pack[40],base[40])
  assert rewards[pack[13]]
  if i==0:
   assert ('1022',str([50,125,250][j])) in rewards[pack[13]]
   assert sorted(int(v) for k1,v in rewards[pack[13]] if k1!='1022')==[[100,10000],[250,25000],[500,50000]][j]
  else:assert pack[13]==base[13]
 print('PASS',row[0],chain[0],chain[4])
titles=select('i18n/Text__Text.tsv',['Text_BFShop_Title_'+k for k in h])
for k,r in titles.items():print(k,len([s for s in r[3:] if s.strip()]))
files=subprocess.check_output(['git','-C',str(x),'diff','--name-only','origin/dev_festival...HEAD']).decode().splitlines()
imgs=[s for s in files if s.endswith('.png')]
print('PNG',len(imgs))
for i in imgs:
 assert (x/i).read_bytes().startswith(b'\x89PNG'),i
 assert (x/(i+'.meta')).exists()
 assert Path(i).stem in (x/'client/Assets/Res/Config/DisplayKey/Path_Activity.asset').read_text(encoding='utf8')
print('PASS DK')

