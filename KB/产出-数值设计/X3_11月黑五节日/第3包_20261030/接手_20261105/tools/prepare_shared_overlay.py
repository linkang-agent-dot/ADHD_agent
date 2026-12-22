"""Read-only shared-workspace integration preflight; all writes confined to KB evidence."""
from pathlib import Path
import csv,io,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'共享3080待审批';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');M=Path('C:/x3-project')
BASE='3632a379b6e160a12cc19377ee3330d533cc080b';SRC=json.loads((E/('review_snapshot_box_v1.json' if (E/'review_snapshot_box_v1.json').exists() else 'review_snapshot_cards_v2.json')).read_text(encoding='utf-8'))['review_commit']
def git(*args):return subprocess.run(['git','-C',str(W),*args],capture_output=True)
def blob(ref,p):
 q=git('show',ref+':'+p);return q.stdout if q.returncode==0 else None
def sha(b):return hashlib.sha256(b).hexdigest() if b is not None else None
def norm(b):return b.replace(b'\r\n',b'\n') if b is not None else None
def rows(b,text=False):
 rs=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));n=4 if text else 6
 return rs[:n],{r[0]:r for r in rs[n:] if r and r[0]}
paths=git('diff','--name-only','-z',BASE,SRC).stdout.decode().strip('\0').split('\0');records=[]
for p in paths:
 b=blob(BASE,p);s=blob(SRC,p);dest=M/p;local=dest.read_bytes() if dest.is_file() else None
 row={'path':p,'source_snapshot_blob_sha256':sha(s),'source_WT_sha256':sha((W/p).read_bytes()) if (W/p).is_file() else None,'shared_before_sha256':sha(local),'shared_existed':local is not None}
 if norm(local)==norm(s):row['action']='already_equal'
 elif norm(local)==norm(b):row['action']='new_owned_file' if b is None else 'target_unchanged_safe_replay'
 elif p.endswith('.tsv') and b and s and local:
  bh,br=rows(b,'/i18n/' in p);sh,sr=rows(s,'/i18n/' in p);lh,lr=rows(local,'/i18n/' in p)
  changed=[k for k in set(br)|set(sr) if br.get(k)!=sr.get(k)];conf=[]
  if bh!=sh or bh!=lh:conf.append({'reason':'schema/header differs; named-field reconciliation required'})
  else:
   for k in changed:
    old,new,cur=br.get(k),sr.get(k),lr.get(k)
    if cur==old or cur==new:continue
    if old is None or new is None or cur is None:conf.append({'key':k,'reason':'same-key insert/delete conflict'})
    elif len(old)!=len(new) or len(old)!=len(cur):conf.append({'key':k,'reason':'row width differs; normalize only owned row after review'})
    else:
     for j,(a,v,c) in enumerate(zip(old,new,cur)):
      if a!=v and c not in (a,v):conf.append({'key':k,'column':j,'field':(sh[5][j] if len(sh)>5 else 'Text column '+str(j)),'base':a,'slot':v,'shared':c})
  row.update(action='row_replay_conflict' if conf else 'cell_replay_clean',changed_keys=changed,conflicts=conf)
 elif b and s and local and b'\x00' not in b+s+local:
  d=O/'preflight_inputs'/p;d.parent.mkdir(parents=True,exist_ok=True)
  files=[]
  for suffix,data in [('shared',local),('base',b),('slot',s)]:
   f=Path(str(d)+'.'+suffix);f.write_bytes(norm(data));files.append(str(f))
  q=git('merge-file','-p',*files);Path(str(d)+'.merged_preview').write_bytes(q.stdout)
  row.update(action='text_threeway_clean' if q.returncode==0 else 'text_threeway_conflict',merge_exit=q.returncode,preview=str(d)+'.merged_preview')
  if '/Protos/' in p or p.endswith('msgid.def'):row['generation_rule']='No manual generated-code merge; regenerate officially from reviewed merged proto inputs before copying runtime source'
 else:row['action']='manual_owner_reconciliation'
 records.append(row)
report={'source_ref':SRC,'base_ref':BASE,'main_head':subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD']).decode().strip(),'main_branch':subprocess.check_output(['git','-C',str(M),'branch','--show-current']).decode().strip(),'shared_mutations':[],'files':records}
(O/'覆盖清单_只读预演.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
from collections import Counter
counts=dict(Counter(r['action'] for r in records));conflicts=[r['path'] for r in records if 'conflict' in r['action'] or r['action']=='manual_owner_reconciliation']
lines=['# 共享主仓只读预演摘要','',f'源 {SRC}，基线 {BASE}；共享主仓 {report["main_branch"]}@{report["main_head"]}',f'文件 {len(records)}；分类 {counts}；冲突 {conflicts}','', '本脚本未写共享文件/索引/分支/服务。这里只是预演，不是批准或安装器。','按逐字节备份及owner归属清单执行；TSV按业务单元格重放；源协议合并后正式生成。','运行配置取共享整合后的实际TSV，在私有D目录官方导出，绝不以孤立WT全量bytes覆盖共享环境。','资源清单取并集保留其他owner条目；RuleTips无语义变化不重放。','测试实例须按服重置边界覆盖七个奖励周期；动Center或服钟另外审批。','正式审批范围仍见待审批操作清单.md，本脚本不覆盖它。']
(O/'预演摘要.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'files':len(records),'counts':counts,'conflicts':conflicts,'shared_mutations':[]},ensure_ascii=False))
