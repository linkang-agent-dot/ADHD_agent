import sys,json,re
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df';r2=root/'第二轮_20261119';OUT={}
for b in ['df','audit']:
 s=Snapshot(b);ps=[p for p in s.tree if p.startswith('client/Assets/Scripts/') and p.endswith('.cs') and ('Fishing' in p.rsplit('/',1)[-1] or 'FishGame' in p.rsplit('/',1)[-1])];cn=[];todo=[];changes=[]
 for p in ps:
  t=s.text(p);dst=r2/'source'/b/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(t,encoding='utf-8')
  # literal strings only, not comments or Chinese schema annotations
  for i,line in enumerate(t.splitlines(),1):
   if 'TODO[i18n]' in line:todo.append({'path':p,'line':i,'text':line.strip()})
   if line.lstrip().startswith(('//','///','*')):continue
   for m in re.finditer(r'\$?@?"(?:\\.|[^"\\])*"',line):
    if re.search('[\u4e00-\u9fff]',m.group()):cn.append({'path':p,'line':i,'literal':m.group(),'code':line.strip()})
 OUT[b]={'files':ps,'todo_i18n':todo,'chinese_strings':cn};print(b,'runtimefilename scope',len(ps),'TODO',len(todo),'CN',len(cn));print(json.dumps(cn[:12],ensure_ascii=False)[:1800]);s.close()
(r2/'runtime_i18n_scan.json').write_text(json.dumps(OUT,ensure_ascii=False,indent=2),encoding='utf-8')
