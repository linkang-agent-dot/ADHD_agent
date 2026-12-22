import sys,json,re
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df';r2=root/'第二轮_20261119';s=Snapshot('df');ps=[p for p in s.tree if p.endswith('.cs') and 'HeroClub' in p.rsplit('/',1)[-1] and ('Qte' in p or 'QTE' in p)];out={'files':ps,'todo':[],'cn':[]}
for p in ps:
 t=s.text(p);dst=r2/'source'/'df'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(t,encoding='utf-8')
 for i,l in enumerate(t.splitlines(),1):
  if 'TODO[i18n]' in l:out['todo'].append({'path':p,'line':i,'text':l.strip()})
  if l.lstrip().startswith('//'):continue
  for m in re.finditer(r'\$?@?"(?:\\.|[^"\\])*"',l):
   if re.search('[\u4e00-\u9fff]',m.group()):out['cn'].append({'path':p,'line':i,'text':l.strip()})
(r2/'hero_club_qte_i18n_followup.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('extra QTE code files',len(ps),'todo',out['todo'],'cn',out['cn'][:6]);s.close()
