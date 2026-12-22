"""Independent read-only cumulative TSV audit, using one git cat-file --batch.
Target baseline + ordered per-cell MR deltas => expected; compare every WT key/cell.
Text expands pipe keys, last row wins, compares status/backup/16 languages plus
all nonempty proof columns; terminal-empty-only padding is ignored.
Only report artifacts are written. No git/project mutations.
"""
import argparse,collections,csv,gc,hashlib,io,json,subprocess,time,zlib
from pathlib import Path
class Batch:
 def __init__(self,repo):
  self.p=subprocess.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  self.requests=0;self.bytes=0
 def get(self,ref,path):
  self.requests+=1;self.p.stdin.write((ref+':'+path+'\n').encode());self.p.stdin.flush();h=self.p.stdout.readline().decode().strip()
  if h.endswith(' missing'):return b''
  sha,kind,size=h.split();assert kind=='blob';size=int(size);data=self.p.stdout.read(size);assert len(data)==size;assert self.p.stdout.read(1)==b'\n';self.bytes+=size;return data
 def close(self):self.p.stdin.close();self.p.wait(timeout=10)
def packed(cells):return zlib.compress(json.dumps(cells,ensure_ascii=False,separators=(',',':')).encode('utf-8'),1)
def unpack(cells):return json.loads(zlib.decompress(cells))
def pad(cells,n):return cells+['']*max(0,n-len(cells))
def trimmed(row):
 row=list(row)
 while row and row[-1]=='':row.pop()
 return row
def snapshot(data,text=False):
 reader=csv.reader(io.StringIO(data.decode('utf-8-sig'),newline=''),delimiter='\t');meta=[];rows={};dups=collections.Counter();widths=collections.Counter();limit=4 if text else 6
 for i,row in enumerate(reader):
  widths[len(row)]+=1
  if i<limit:meta.append(row);continue
  if not row or not row[0]:continue
  values=pad(trimmed(row[1:]),18) if text else trimmed(row[1:])
  pay=packed(values)
  for key in (row[0].split('|') if text else (row[0],)):
   if not key:continue
   if key in rows:dups[key]+=1
   rows[key]=pay
 return {'meta':meta,'rows':rows,'duplicates':dict(dups),'widths':dict(widths)}
def mdwrite(path,d):
 s=d['summary'];lines=['# 合集独立双向TSV审计','',f"结论：{d['status']}；{s['table_count']}表，{s['expected_keys']}最终业务key，{s['mismatch_count']}处不一致。",'',f"固定目标：`{d['target']}`；WT：`{d['wt']}`。",'','MR顺序：'+', '.join('!'+str(i) for i in d['mrs'])+'。','',
 '按每个MR的base→merge head逐字段叠加至固定目标；Text按单key、末行有效值，检查状态/备份/16语及所有非空校对字段，只忽略尾部空padding；AO白名单按集合增删保目标顺序。元数据独立比，未跳过重复主键。','',
 '| 表 | baseline key | expected key | WT key | 源变更key累计 | 源变更cell累计 | 不一致 |','|---|---:|---:|---:|---:|---:|---:|']
 for t in d['tables']:lines.append('|'+ '|'.join(map(str,[Path(t['path']).name,t['baseline_keys'],t['expected_keys'],t['actual_keys'],t['source_changed_key_operations'],t['source_cell_operations'],len(t['mismatches'])]))+'|')
 lines+=['','## 边界与证据','',f"git cat-file --batch：1个进程，{d['batch']['requests']}次blob读取、{d['batch']['bytes']}字节。逐表处理，行值使用压缩payload以限制内存。耗时{s['seconds']}秒。",'',
 '结果仅证明当前TSV与选定MR累计意图及固定目标保留项一致；不替代导表、编译、资源依赖或运行验收。每张WT表均保存SHA256，末尾再次核验未变。','',f"原始明细：`{path.with_suffix('.json').name}`；可重跑工具：`audit_bundle_tsv.py`。"]
 if s['mismatch_count']:
  lines+=['','## 差异（未改WT）','', '```json',json.dumps([{'table':t['path'],'mismatches':t['mismatches'][:20]} for t in d['tables'] if t['mismatches']],ensure_ascii=False,indent=2),'```']
 path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
def main():
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(r'C:\x3-project'));p.add_argument('--wt',required=True,type=Path);p.add_argument('--target',required=True);p.add_argument('--inventory',type=Path,default=Path(__file__).with_name('source_mrs.json'));p.add_argument('--mrs',nargs='+',type=int,default=[5450,5350,5327,5466,5478]);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
 start=time.monotonic();inv=json.loads(args.inventory.read_text(encoding='utf-8'));mrs=sorted([m for m in inv['mrs'] if m['iid'] in args.mrs],key=lambda m:m['merged_at']);assert len(mrs)==len(args.mrs)
 paths=sorted({f for m in mrs for f in m['files'] if f.startswith('gdconfig/tsv/') and f.endswith('.tsv')})
 batch=Batch(args.repo);report={'target':args.target,'wt':str(args.wt),'mrs':[m['iid'] for m in mrs],'source_commits':[{k:m[k] for k in ('iid','base','merge_commit_sha','merged_at')} for m in mrs],'inventory_sha256':hashlib.sha256(args.inventory.read_bytes()).hexdigest(),'tables':[],'status':'RUNNING'};stable=[]
 try:
  for path in paths:
   text='/i18n/' in path;raw=(args.wt/path).read_bytes();sha=hashlib.sha256(raw).hexdigest();stable.append((path,sha));actual=snapshot(raw,text);del raw
   baseline=snapshot(batch.get(args.target,path),text);expected=baseline['rows'].copy();meta=[r.copy() for r in baseline['meta']];touched=set();provenance={};deletions={};keyops=cellops=0;operations=[]
   for m in mrs:
    if path not in m['files']:continue
    b=snapshot(batch.get(m['base'],path),text);h=snapshot(batch.get(m['merge_commit_sha'],path),text);br,hr=b['rows'],h['rows'];op={'mr':m['iid'],'adds':0,'deletes':0,'updates':0,'cells':0,'metadata_cells':0}
    # Physical metadata cell coordinates. Source schema appends/occupies empty slots.
    for ri in range(max(len(b['meta']),len(h['meta']))):
     rb=b['meta'][ri] if ri<len(b['meta']) else [];rh=h['meta'][ri] if ri<len(h['meta']) else []
     while len(meta)<=ri:meta.append([])
     for ci in range(max(len(rb),len(rh))):
      vb=rb[ci] if ci<len(rb) else '';vh=rh[ci] if ci<len(rh) else ''
      if vb!=vh:
       meta[ri]=pad(meta[ri],ci+1);meta[ri][ci]=vh;op['metadata_cells']+=1
    for k in br.keys()|hr.keys():
     old,new=br.get(k),hr.get(k)
     if old==new:continue
     keyops+=1;touched.add(k)
     if new is None:
      expected.pop(k,None);deletions[k]=m['iid'];op['deletes']+=1;continue
     hv=unpack(new);bv=unpack(old) if old is not None else None;current=unpack(expected[k]) if k in expected else []
     n=max(len(bv or []),len(hv),len(current));bv=pad(bv,n) if bv is not None else None;hv=pad(hv,n);current=pad(current,n)
     # Treat added row as full semantic definition; retain target extra proof columns
     # for Text by limiting active width in snapshot, and regular terminal empty padding.
     for c in range(n):
      if bv is None or bv[c]!=hv[c]:
       # Source-new Text key cannot erase target's unrelated nonempty proof by
       # omission. An explicit existing-key proof delta is still audited below.
       if text and bv is None and c>=18 and hv[c]=='':continue
       field=meta[5][c+1] if not text and len(meta)>5 and c+1<len(meta[5]) else str(c+1)
       if path.endswith('ActvOnline__ActvOnline.tsv') and field=='RechargePointPackWhitelist' and bv is not None:
        baseids=bv[c].split('|') if bv[c] else [];headids=hv[c].split('|') if hv[c] else [];curids=current[c].split('|') if current[c] else []
        removed=set(baseids)-set(headids);added=[v for v in headids if v not in baseids]
        current[c]='|'.join([v for v in curids if v not in removed]+[v for v in added if v not in curids])
       else:current[c]=hv[c]
       provenance[(k,c)]=m['iid'];cellops+=1;op['cells']+=1
     expected[k]=packed(current if text else trimmed(current));op['adds' if old is None else 'updates']+=1
    operations.append(op);del b,h,br,hr;gc.collect()
   errors=[];target_unaffected_keys=target_unaffected_cells=source_final_cells=0;actualrows=actual['rows']
   for k in sorted(expected.keys()|actualrows.keys()):
    e,v=expected.get(k),actualrows.get(k)
    if e==v:
     if k in baseline['rows'] and k not in touched:target_unaffected_keys+=1
     continue
    if e is None:errors.append({'kind':'unexpected_key','key':k,'source_delete_mr':deletions.get(k),'actual':unpack(v)});continue
    if v is None:errors.append({'kind':'missing_key','key':k,'expected':unpack(e)});continue
    ev,av=unpack(e),unpack(v);n=max(len(ev),len(av));ev,av=pad(ev,n),pad(av,n)
    for c in range(n):
     if ev[c]!=av[c]:errors.append({'kind':'source_final_value_missing' if (k,c) in provenance else 'target_cell_changed','key':k,'column':c+1,'field':meta[5][c+1] if not text and len(meta)>5 and c+1<len(meta[5]) else None,'source_mr':provenance.get((k,c)),'expected':ev[c],'actual':av[c]})
   # Row equality was exhaustive. Count all target cells not superseded by MR deltas.
   for k,payload in baseline['rows'].items():
    if k not in expected:continue
    vals=unpack(payload)
    target_unaffected_cells+=sum((k,c) not in provenance for c in range(len(vals)))
   source_final_cells=sum(k in expected for k,c in provenance)
   for ri in range(max(len(meta),len(actual['meta']))):
    e=meta[ri] if ri<len(meta) else [];a=actual['meta'][ri] if ri<len(actual['meta']) else [];n=max(len(e),len(a));e,a=pad(e,n),pad(a,n)
    for ci in range(n):
     if e[ci]!=a[ci]:errors.append({'kind':'metadata','record':ri,'column':ci,'expected':e[ci],'actual':a[ci]})
   if not text:
    for k,n in actual['duplicates'].items():errors.append({'kind':'duplicate_primary_key','key':k,'extra_occurrences':n})
   # Text last-row effective comparison plus introduced duplicate/empty override check.
   else:
    for k,n in actual['duplicates'].items():
     if n>baseline['duplicates'].get(k,0):errors.append({'kind':'new_duplicate_text_key','key':k,'baseline_extra':baseline['duplicates'].get(k,0),'actual_extra':n})
   reward=None
   if path.endswith('Reward__Reward.tsv'):
    def groups(rows):
     out=collections.defaultdict(list)
     for k,pay in rows.items():
      r=unpack(pay)
      if r:out[r[0]].append((k,r))
     return out
    eg,ag,bg=groups(expected),groups(actualrows),groups(baseline['rows']);tgroups={unpack(rows[k])[0] for rows in (expected,baseline['rows']) for k in touched if k in rows};rerr=[]
    headers=meta[5]
    # Semantic multiset excludes internal ID, comments and DisplayOrder identity drift.
    indices=[i-1 for i,f in enumerate(headers) if i and f and not f.startswith('列')]
    def counter(rows):return collections.Counter(tuple((pad(r,len(headers)-1))[i] for i in indices) for k,r in rows)
    for group in sorted(tgroups):
     er,ar=eg.get(group,[]),ag.get(group,[])
     if len(er)!=len(ar) or counter(er)!=counter(ar):rerr.append({'kind':'reward_group_multiset','group':group,'expected_count':len(er),'actual_count':len(ar)})
    reward={'touched_groups':len(tgroups),'expected_group_count':len(eg),'actual_group_count':len(ag),'multiset_mismatches':rerr};errors.extend(rerr)
   tr={'path':path,'sha256':sha,'baseline_keys':len(baseline['rows']),'expected_keys':len(expected),'actual_keys':len(actualrows),'source_changed_key_operations':keyops,'source_cell_operations':cellops,'source_final_cell_obligations':source_final_cells,'target_unaffected_keys':target_unaffected_keys,'target_unaffected_cell_obligations':target_unaffected_cells,'mr_operations':operations,'reward':reward,'mismatches':errors,'actual_duplicate_key_count':len(actual['duplicates']),'baseline_duplicate_key_count':len(baseline['duplicates']),'actual_widths':actual['widths']};report['tables'].append(tr)
   print(Path(path).name,'keys',len(expected),'changes',keyops,'errors',len(errors),flush=True)
   del actual,baseline,expected;gc.collect()
 finally:batch.close()
 unstable=[p for p,h in stable if hashlib.sha256((args.wt/p).read_bytes()).hexdigest()!=h]
 mismatch=sum(len(t['mismatches']) for t in report['tables'])+len(unstable);report['unstable_wt_files']=unstable;report['status']='PASS' if mismatch==0 else 'FAIL';report['batch']={'requests':batch.requests,'bytes':batch.bytes};report['summary']={'table_count':len(paths),'expected_keys':sum(t['expected_keys'] for t in report['tables']),'mismatch_count':mismatch,'target_unaffected_cell_obligations':sum(t['target_unaffected_cell_obligations'] for t in report['tables']),'source_final_cell_obligations':sum(t['source_final_cell_obligations'] for t in report['tables']),'seconds':round(time.monotonic()-start,2)}
 args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');mdwrite(args.out.with_suffix('.md'),report);print('RESULT',report['status'],json.dumps(report['summary']),flush=True)
 raise SystemExit(0 if mismatch==0 else 1)
if __name__=='__main__':main()
