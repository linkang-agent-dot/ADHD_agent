from pathlib import Path
import collections,hashlib,json,os,re,subprocess,sys,uuid
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
from x3_restore_inflight import Reader
O=Path(__file__).parent;W=Path(r'D:\X3Worktrees\main-upgrade-final-20261105-1600');repo=Path(r'C:\x3-project');cache=repo/'.git/lfs/objects';H='ef3fedabe6ca7e258ecf5afd08da5bc69e8e7304';T='3632a379b6e160a12cc19377ee3330d533cc080b';refs=[H,T,'d4846291d0e74609f5312a5a0b4e54e058cf17c5','310ad24a96c0cc5e3ff0bb777572a104eaa1c373'];env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0');prefix=['git','-C',str(W)];wanted=set()
for ref in refs[2:]:wanted.update(p.decode() for p in subprocess.check_output(prefix+['diff','--no-renames','--name-only','-z',H,ref],env=env).split(b'\0') if p)
byblob=collections.defaultdict(list)
for ref in refs:
 for row in subprocess.check_output(prefix+['ls-tree','-r','-z',ref],env=env).split(b'\0'):
  if not row:continue
  left,p=row.split(b'\t',1);p=p.decode()
  if p in wanted:
   mode,kind,oid=left.decode().split()
   if kind=='blob':byblob[oid].append((ref,p))
oids=list(byblob);r=subprocess.run(prefix+['cat-file','--batch-check=%(objectname) %(objectsize)'],input=('\n'.join(oids)+'\n').encode(),env=env,capture_output=True,check=True);small=[line.split()[0] for line in r.stdout.decode().splitlines() if int(line.split()[1])<1024];reader=Reader(prefix,env);missing={};local=[]
for blob in small:
 raw=reader.get(blob)
 if not raw.startswith(b'version https://git-lfs.github.com/spec/v1\n'):continue
 d=dict(line.split(' ',1) for line in raw.decode().splitlines());oid=d['oid'][7:];size=int(d['size']);dst=cache/oid[:2]/oid[2:4]/oid
 if dst.is_file():continue
 entries=byblob[blob];recovered=False
 for ref,p in entries:
  f=repo/p
  if not f.is_file() or f.stat().st_size!=size:continue
  data=f.read_bytes()
  if hashlib.sha256(data).hexdigest()!=oid:continue
  dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(oid+'.'+uuid.uuid4().hex+'.tmp');tmp.write_bytes(data);os.replace(tmp,dst);local.append({'oid':oid,'source':p,'bytes':size});recovered=True;break
 if not recovered:missing[oid]={'oid':oid,'bytes':size,'entries':entries}
reader.close();report={'required_paths':len(wanted),'locally_recovered':local,'remote_missing':list(missing.values()),'remote_missing_bytes':sum(v['bytes'] for v in missing.values())};(O/'LFS_prefetch_receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('LFS cache: local recovered',len(local),'remote missing',len(missing),'bytes',report['remote_missing_bytes'],flush=True)
groups=collections.defaultdict(set)
for v in missing.values():
 entries=v['entries'];h=[p for ref,p in entries if ref==H];p=h[0] if h else entries[0][1];branch='local/bf-df11-merge-20261027' if h else 'local-rehearsal/main-upgrade-final-20261105-1600';groups[branch].add(p)
for branch,paths in groups.items():
 paths=sorted(paths)
 for i in range(0,len(paths),60):
  argv=prefix+['lfs','fetch','--include='+','.join(paths[i:i+60]),'--exclude=','origin',branch]
  p=subprocess.run(argv,env=env,capture_output=True);log=O/('lfs-fetch-'+str(len(branch))+'-'+str(i)+'.log');log.write_bytes(p.stdout+p.stderr);print('fetch',branch,i,p.returncode,flush=True);assert p.returncode==0,(p.stdout+p.stderr).decode('utf-8','replace')[-1200:]
for oid,v in missing.items():
 f=cache/oid[:2]/oid[2:4]/oid;assert f.is_file() and f.stat().st_size==v['bytes'],oid
report['all_required_LFS_cached']=True;(O/'LFS_prefetch_receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('LFS required cache ready',flush=True)
