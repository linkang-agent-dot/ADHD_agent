"""Repair the new BP rule's escape depth; leave numerical TSV cells intact."""
from pathlib import Path
import json,hashlib,subprocess
from replay_slot_config_mr import Records
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039'
for key in ['A','B']:
 d=O/f'方案{key}';meta=json.loads((d/'配置草案.json').read_text(encoding='utf-8'));w=Path(meta['wt'])
 def git(*args):return subprocess.check_output(['git','-C',str(w),*args])
 assert git('branch','--show-current').decode().strip()==meta['branch']
 assert not git('status','--porcelain').strip()
 oldcommit=json.loads((d/'本地提交.json').read_text(encoding='utf-8'));assert git('rev-parse','HEAD').decode().strip()==oldcommit['commit']
 changed={}
 for name,idcol,keyval,columns in [('RuleTips__RuleTips','ID','379210',['Content']),('Text__Content','Key','TXT_RuleTips_Content_379210',None)]:
  rel='gdconfig/tsv/'+name+'.tsv'
  # Text table's actual filename is resolved from the owned paths, not guessed.
  if name=='Text__Content':
   candidates=[p for p in meta['paths'] if Path(p).name.startswith('Text__')];assert len(candidates)==1,candidates;rel=candidates[0]
  path=w/rel;raw=path.read_bytes();t=Records(raw);h=t.rows[5]
  matches=[(i,row) for i,row in enumerate(t.rows[6:],6) if row and row[0]==keyval];assert len(matches)==1,(rel,keyval)
  i,row=matches[0];r=row.copy();cols=[h.index('Content')] if columns else list(range(3,19))
  for col in cols:
   assert r[col].count(chr(92)*2+'n')==2,(key,rel,col,repr(r[col]))
   r[col]=r[col].replace(chr(92)*2+'n',chr(92)+'n')
   assert chr(92)*2+'n' not in r[col] and r[col].count(chr(92)+'n')==2
  t.change(i,r);data=t.bytes();path.write_bytes(data);meta['paths'][rel]=hashlib.sha256(data).hexdigest();changed[rel]={'before':hashlib.sha256(raw).hexdigest(),'after':meta['paths'][rel]}
 (d/'本地提交_初版_历史.json').write_text(json.dumps(oldcommit,ensure_ascii=False,indent=2),encoding='utf-8')
 meta['rule_newline_repair']=changed;(d/'配置草案.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 git('add','--',*changed)
 cp=subprocess.run(['git','-C',str(w),'commit','-m','X3NEW-3791 修正新BP规则16语换行转义，本地草案'],capture_output=True)
 (d/'规则换行修复_commit.log').write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0,(cp.stdout+cp.stderr).decode(errors='replace')
 record={**oldcommit,'commit':git('rev-parse','HEAD').decode().strip(),'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'paths':meta['paths'],'previous_commit':oldcommit['commit'],'rule_only_fix':True}
 (d/'本地提交.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print(key,record['commit'],list(changed))
