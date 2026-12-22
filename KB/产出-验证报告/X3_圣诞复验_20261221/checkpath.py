from cl import *
import re,os
df='f8c7e15eca8'
refs=['04b01d63964','79c705479b8','a0c27de2cd3','6485fbfda5f',df]
def blobs(r,ps):
 ps=list(ps)
 raw=gitbatch=s.run(['git','-C',R,'cat-file','--batch'],input=''.join(r+':'+p+'\n' for p in ps).encode(),capture_output=True,check=True).stdout
 i=0;out={}
 for p in ps:
  j=raw.index(b'\n',i); head=raw[i:j];i=j+1
  if head.endswith(b' missing'):continue
  size=int(head.split()[-1]);out[p]=raw[i:i+size];i+=size+1
 return out
a=Path('787c4e6510e.txt').read_text().splitlines()
assets=[p for p in a if p.startswith('client/Assets/Res/') and re.search('holynight|Skin11|101711|104011|samira_xmas|xmas_samira|samira_token_whisper|samiraxmas',p,re.I) and 'FishingGame' not in p]
mono=[p for p in a if 'MonsterMonopoly' in p and p.startswith('client/')]
dk=[p for p in a if ('/DisplayKey/' in p and p.endswith('.asset')) or p.endswith('tableResInfo.txt')]
if __name__=='__main__':
 assets0=blobs(df,assets)
 print(len(assets),len(assets0),sum(int(m[1]) for d in assets0.values() if (m:=re.search(rb'\nsize (\d+)',d)))/1e6)
 for p,d in blobs(df,dk).items():
  matches=[l.strip() for l in d.decode().splitlines() if re.search('holynight|Skin11|101711|104011|samira_xmas|xmas_samira|samira_token_whisper|samiraxmas',l,re.I)]
  if matches:print(Path(p).name,len(matches),matches[0][:88])
 for r in refs[:2]:
  root='client/Assets/Res/Video/'
  ps=[root+k+'.meta' for k in ['MonsterMonopoly','Hero','VideoRes','MemoryCard','Hero/Club','Hero/Skin']]
  mark='client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset'
  dd=blobs(r,ps+[mark])
  for p in ps:
   if p not in dd:continue
   guid=re.search(rb'guid: (\w+)',dd[p])[1]
   i=dd[mark].find(guid)
   print(r,Path(p).name,i,dd[mark][i+32:i+87] if i>0 else '')
 print(mono)
