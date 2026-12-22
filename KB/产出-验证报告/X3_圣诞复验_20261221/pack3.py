from resources import *
import sys,json
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import x3_dlc_eligibility_check as elig
native='client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/NativeUiOnDemand.txt'
mark='client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset'
for t,r,tip in zip(targets,refs,['90f6a885575','313b305589d']):
 w=wt(t)
 files=set(git('diff','--name-only',r+'...'+tip).decode().splitlines())|{native}
 print(t,[(k,len(v)) for k,v in elig.classify(sorted(files),tip).items()])
 paths=[p for p in files if p.startswith('client/Assets/Res/') and not p.endswith('.meta')]
 ps={x.as_posix()+'.meta' for p in paths for x in [Path(p),*Path(p).parents] if str(x).startswith('client')}
 b=blobs(tip,ps|set(paths)|{mark})
 base0=blobs(r,ps|set(paths))
 modes=dict(re.findall(rb'- guid: (\w+)\s+markType: (\d+)',b[mark]))
 nat=set((w/native).read_text(encoding='utf-8-sig').splitlines())
 rows=[]
 def size(v):
  if v.startswith(b'version https://git-lfs.github.com'):return int(re.search(rb'size (\d+)',v)[1])
  return len(v)
 for p in sorted(paths):
  assert p+'.meta' in b,p
  if p in base0:assert b[p+'.meta']==base0[p+'.meta'],p
  for f in [Path(p),*Path(p).parents]:
   x=f.as_posix()
   if x in ['client','client/Assets']:break
   assert x+'.meta' in b,x
   k=re.search(rb'^guid: (\w+)',b[x+'.meta'],re.M)[1]
   if k in modes:break
  mode='NativeUI' if p[7:] in nat else ('DOWNLOAD' if modes.get(k)==b'1' else '未命中目录按需标记')
  rows.append((mode,size(b[p])-size(base0.get(p,b'')),p[7:],x[7:]))
 for mode in sorted({row[0] for row in rows}):
  ms=[q for q in rows if q[0]==mode]
  print(mode,len(ms),round(sum(q[1] for q in ms)/1048576,2),[q[2].split('/')[-1] for q in sorted(ms,key=lambda q:-q[1])[:7]])
 print('refs',collections.Counter(row[3] for row in rows if row[0]=='DOWNLOAD'))
 Path('pack-'+t+'.tsv').write_text('标记\t源文件净变化字节\t文件\t命中路径\n'+'\n'.join('\t'.join(map(str,row)) for row in rows),encoding='utf-8-sig')

