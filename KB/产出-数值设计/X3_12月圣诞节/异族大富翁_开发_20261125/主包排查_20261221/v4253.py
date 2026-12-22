from ml import *
import csv
from google.protobuf.internal.decoder import _DecodeVarint as var
out=Path('C:/ADHD_agent/tmp/X3NEW4253')
ps=['gdconfig/tsv/'+x for x in ['Hero__HeroSkillInfo.tsv','Pack__Pack.tsv','i18n/Text__Text.tsv']]
branch='fix/X3NEW-4253-willow-finale'
csv.field_size_limit(9999999)
def verify():
 with (out/ps[2]).open(encoding='utf8',newline='') as f:
  reader=csv.reader(f,delimiter='\t')
  langs=next(reader)[3:19]
  keys={k:c[3:19] for c in reader if c and c[0].startswith(('TXT_Pack_Desc_18008|','TXT_HeroSkillInfo_NewDesc_9014')) for k in c[0].split('|')}
 assert len(keys)==3
 for i,lang in enumerate(langs):
  raw=(out/'gdconfig/temp_dev/ProtoGen/i18n'/(lang+'.bytes')).read_bytes()
  for k,v in keys.items():
   j=raw.index(k.encode()+b'\x12')+len(k)+1
   n,j=var(raw,j)
   txt=raw[j:j+n].decode()
   assert txt.replace('\n',r'\n')==v[i].replace('\n',r'\n'),(k,lang,txt[:55])
 print('verified',len(langs)*len(keys))
if __name__=='__main__':
 verify()
 print('master fetch')
 git('fetch','--quiet','--no-tags','--depth=1','--filter=blob:none','origin','+refs/heads/master:refs/remotes/origin/master')
 tip=local('rev-parse','origin/master').strip()
 print(tip)
 old=json.loads((out/'files.json').read_text())
 for p in ps:
  print(p,local('rev-parse',tip+':'+p).strip()==old[p])

