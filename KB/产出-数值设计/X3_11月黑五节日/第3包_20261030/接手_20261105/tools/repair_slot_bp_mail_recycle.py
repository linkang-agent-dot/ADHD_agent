"""Close the independently verified unclaimed-mail conversion gap in draft WTs.

Requires the three sub-events to share the main event's absolute end second.
Only owned ActvOnline cells change; no economics, code, or shared environment.
"""
from pathlib import Path
import json,hashlib,subprocess
from replay_slot_config_mr import Records
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039'
for key in ['A','B']:
 d=O/f'方案{key}';meta=json.loads((d/'配置草案.json').read_text(encoding='utf-8'));old=json.loads((d/'本地提交.json').read_text(encoding='utf-8'));w=Path(meta['wt'])
 def git(*args):return subprocess.check_output(['git','-C',str(w),*args])
 assert git('branch','--show-current').decode().strip()==meta['branch'];assert not git('status','--porcelain').strip();assert git('rev-parse','HEAD').decode().strip()==old['commit']
 rel='gdconfig/tsv/ActvOnline__ActvOnline.tsv';p=w/rel;before=p.read_bytes();t=Records(before);h=t.rows[5];ix=t.ids();ci=h.index('ItemRecycle');close=h.index('CloseType');mail=h.index('MailID');fix={'103792':'3791002,82062012','103794':'3791001,2100','103795':'3791001,2100'};changes=[]
 for aid,value in fix.items():
  i=ix[aid];r=t.rows[i].copy();assert r[ci]=='' and r[close]=='1' and r[mail]=='101109';r[ci]=value;t.change(i,r);changes.append({'ao':aid,'field':'ItemRecycle','before':'','after':value})
 data=t.bytes();p.write_bytes(data);meta['paths'][rel]=hashlib.sha256(data).hexdigest();meta['mail_recycle_repair']={'cells':changes,'condition':'all five AOs end at identical absolute second and no manual single-sub-AO shutdown while main currency is active','storage_idempotence':'existing bag quantity reduced first; each attachment separately converted using its own AO map','runtime_verified':False};(d/'配置草案.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 (d/'本地提交_换行修复_历史.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8');git('add','--',rel)
 cp=subprocess.run(['git','-C',str(w),'commit','-m','X3NEW-3791 补每日BP累充到期邮件币转换，本地草案'],capture_output=True);(d/'补发回收修复_commit.log').write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0,(cp.stdout+cp.stderr).decode(errors='replace')
 record={**old,'commit':git('rev-parse','HEAD').decode().strip(),'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'paths':meta['paths'],'previous_commit':old['commit'],'original_numeric_commit':old['previous_commit'],'rule_only_fix':False,'rule_and_recycle_fixes':True}
 (d/'本地提交.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print(key,record['commit'],'3recycle cells only; local/not pushed')
