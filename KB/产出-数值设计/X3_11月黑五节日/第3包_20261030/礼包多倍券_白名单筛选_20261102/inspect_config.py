import csv,io,subprocess,json
from query_candidates import OUT
REPO=r'C:\x3-project'
REF='origin/master'
def git(*args):return subprocess.check_output(['git','-C',REPO,*args]).decode('utf-8-sig')
def table(file,ref=REF,prefix='gdconfig/'):
 text=git('show',ref+':'+prefix+'tsv/'+file+'.tsv')
 rows=list(csv.reader(io.StringIO(text),delimiter='\t'))
 return rows
if __name__=='__main__':
 commit=git('rev-parse',REF).strip()
 out={'ref':REF,'commit':commit,'tables':{}}
 for f in ['Pack__Pack','Pack__PackPrice','Reward__Reward','Item__Item']:
  r=table(f);out['tables'][f]=r
  print(f,len(r),'HEADERS',list(enumerate(r[5])),'SAMPLE',r[6])
 (OUT/'config_snapshot.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
