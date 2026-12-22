from pathlib import Path
import csv,io,json,subprocess,os
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0');B='b776a1d4c8492dfc9d1315beaa7ed32cfc23c87e';A='19b150d0ac6fde28247d39da8c4895d80497da9e';T='3cc61def0df120be16d53b48fe50c54344d50e94';M='ba491b8cbc3bf11f101ccd73196c1c1afca8b0ce'
def row(ref,path,id,col):
 raw=subprocess.check_output(['git','-C',str(W),'show',ref+':'+path],env=env).decode('utf-8-sig');rows=list(csv.reader(io.StringIO(raw,newline=''),delimiter='\t'));header=rows[5];r=next(r for r in rows[6:] if r and r[0]==id);return r[header.index(col)]
results=[]
for path,id,col in [('gdconfig/tsv/ActvOnline__ActvOnline.tsv','100652','RechargePointPackWhitelist'),('gdconfig/tsv/Item__Item.tsv','1230','ObtainID')]:
 values={n:row(ref,path,id,col) for n,ref in [('base',B),('ours',A),('target',T),('merged',M)]};sets={k:set(filter(None,v.split('|'))) for k,v in values.items()};b,a,t,m=(sets[k] for k in ['base','ours','target','merged']);expected=(b-(b-a)-(b-t))|(a-b)|(t-b);assert m==expected,(path,expected-m,m-expected)
 results.append({'path':path,'ID':id,'column':col,'values':values,'ours_add':sorted(a-b),'ours_remove':sorted(b-a),'target_add':sorted(t-b),'target_remove':sorted(b-t),'result_equals_both_intents':True,'formula':'(B - removed_by_ours - removed_by_target) union added_by_ours union added_by_target'})
(O/'旧合流_L2两项语义融合_机器复核.json').write_text(json.dumps({'raw_valueaudit_exit':1,'raw_findings':2,'unexplained_findings':0,'reason':'List member intents preserved; equality-to-whole-parent test is insufficient for orthogonal list additions','checks':results},ensure_ascii=False,indent=2),encoding='utf-8');print('2 list findings explained by exact both-side delta formula; 0 unexplained loss',flush=True)
