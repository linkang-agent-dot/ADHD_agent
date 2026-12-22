"""Build reviewed-branch protobuf deltas against the current shared combo; never applies or calls bridge/GM."""
from pathlib import Path
import sys,importlib,json,hashlib,collections,datetime,re
W=Path(r'D:\X3Worktrees\bf-wave2-audit-20261103');CASE=Path(__file__).parent
sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'));sys.path.insert(0,str(W/'gdconfig/Tools/table_exporter'));sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import gen_i18n,x3_i18n_bytes
OUT=Path(sys.argv[1]);assert not OUT.exists(),'Use a fresh output directory; no overwrite'
BASE=W/'.runtime_merge/base_export/ProtoGen';NEW=W/'gdconfig/temp_dev/ProtoGen'
TABLES=['ActvOnline','ActvFlashSale','ActvFlashSalePack','Pack','Reward']
def sha(b):return hashlib.sha256(b).hexdigest()
def frozen(v):return v.SerializeToString(deterministic=True) if hasattr(v,'SerializeToString') else v
def same(a,b):return frozen(a)==frozen(b)
def copy_field(msg,f,value):
 if f.message_type:getattr(msg,f.name).CopyFrom(value)
 else:setattr(msg,f.name,value)
def merge(cur,base,new,path,edits):
 for f in new.DESCRIPTOR.fields:
  b,n,c=getattr(base,f.name),getattr(new,f.name),getattr(cur,f.name)
  if f.name=='CfgCount':continue
  ismap=bool(f.message_type and f.message_type.GetOptions().map_entry)
  if ismap:
   # Map deletions are outside this additive feature scope.
   assert not (set(b)-set(n)),(path,f.name,'source removes keys')
   vf=f.message_type.fields_by_name['value']
   for k in n:
    q=path+'.'+f.name+'['+str(k)+']'
    if k not in b:
     if k in c:assert same(c[k],n[k]),(q,'new key collision in running combo')
     else:
      if vf.message_type:c[k].CopyFrom(n[k])
      else:c[k]=n[k]
      edits.append(q+' add')
    elif not same(b[k],n[k]):
     assert k in c,(q,'changed baseline key absent in runtime')
     if vf.message_type:merge(c[k],b[k],n[k],q,edits)
     else:
      assert same(c[k],b[k]) or same(c[k],n[k]),(q,'scalar conflict')
      c[k]=n[k];edits.append(q+' update')
  elif f.label == f.LABEL_REPEATED:
   bv,nv,cv=list(b),list(n),list(c)
   if [frozen(x) for x in bv]==[frozen(x) for x in nv]:continue
   bc=collections.Counter(frozen(x) for x in bv);nc=collections.Counter(frozen(x) for x in nv)
   assert not (bc-nc),(path,f.name,'source repeated replacement/removal outside append scope')
   added=nc-bc;newlist=list(cv)
   for i,x in enumerate(nv):
    fx=frozen(x)
    if added[fx]<=0:continue
    added[fx]-=1
    if any(same(x,y) for y in newlist):continue
    pos=len(newlist)
    for anchor in nv[i+1:]:
     matches=[j for j,v in enumerate(newlist) if same(v,anchor)]
     if matches:pos=matches[0];break
    newlist.insert(pos,x);edits.append(path+'.'+f.name+' append '+str(fx)[:90])
   del c[:]
   if f.message_type:
    for x in newlist:c.add().CopyFrom(x)
   else:c.extend(newlist)
  elif f.message_type:
   if not same(b,n):merge(c,b,n,path+'.'+f.name,edits)
  elif b!=n:
   assert c==b or c==n,(path,f.name,'scalar conflict');setattr(cur,f.name,n);edits.append(path+'.'+f.name+' update')
 if 'CfgCount' in cur.DESCRIPTOR.fields_by_name and hasattr(cur,'Configs'):cur.CfgCount=len(cur.Configs)
roots={'client':Path(r'C:\x3-project\client\Assets\Res\Config\ProtoGen')}
for role in ['GameServer','MapServer','CenterServer']:roots[role]=Path(r'C:\x3-project\server')/role/'bin/Debug/net8.0/Assets/Res/Config/ProtoGen'
for r in roots.values():assert r.is_dir(),r
OUT.mkdir(parents=True);report={'at':datetime.datetime.now().astimezone().isoformat(),'shared_written':False,'purpose':'offline candidates only; must rebuild after formal Unity handoff before applying','source_commit':'4710e99de3ea26eaee272fae81e58a48eb52be46','targets':{}}
newkeys=[x['to'] for x in json.loads((CASE/'apply_plan.json').read_text(encoding='utf-8'))['tables']['i18n/Text__Text.tsv']['new_rows']]
for role,root in roots.items():
 target=OUT/role;target.mkdir();record={'root':str(root),'files':[]};blobs={}
 for name in TABLES:
  cls=getattr(importlib.import_module(name+'_pb2'),'C'+name);base=cls();base.ParseFromString((BASE/(name+'.bytes')).read_bytes());new=cls();new.ParseFromString((NEW/(name+'.bytes')).read_bytes())
  path=root/(name+'.bytes');raw=path.read_bytes();assert path.read_bytes()==raw,'Source changed during read';cur=cls();cur.ParseFromString(raw);edits=[];merge(cur,base,new,name,edits)
  merged=cur.SerializeToString(deterministic=True);blobs[name+'.bytes']=merged;(target/(name+'.bytes')).write_bytes(merged)
  record['files'].append({'relative':name+'.bytes','before_sha256':sha(raw),'after_sha256':sha(merged),'after_md5':hashlib.md5(merged).hexdigest(),'edits':edits,'base_sha256':sha((BASE/(name+'.bytes')).read_bytes()),'branch_sha256':sha((NEW/(name+'.bytes')).read_bytes())})
 (target/'i18n').mkdir()
 for source in sorted((NEW/'i18n').glob('*.bytes')):
  rel='i18n/'+source.name;path=root/rel;raw=path.read_bytes();assert path.read_bytes()==raw;old=x3_i18n_bytes.load(str(path));source_text=x3_i18n_bytes.load(str(source));assert gen_i18n.serialize_string_string_map_in_order(old.items())==raw,(role,rel,'non-roundtrip text')
  added={k:source_text[k] for k in newkeys};assert all(k not in old or old[k]==v for k,v in added.items()),(role,rel,'text key collision')
  merged=old.copy();merged.update(added);assert all(merged[k]==v for k,v in old.items());buf=gen_i18n.serialize_string_string_map_in_order(merged.items());(target/rel).write_bytes(buf);blobs[rel]=buf
  record['files'].append({'relative':rel,'before_sha256':sha(raw),'after_sha256':sha(buf),'after_md5':hashlib.md5(buf).hexdigest(),'new_keys':len(set(added)-set(old)),'unrelated_preserved':len(old)})
 path=root/'AllTableDataMd5.txt';raw=path.read_bytes();text=raw.decode('utf-8-sig');lines=text.splitlines(keepends=True);seen=set();nl='\r\n' if '\r\n' in text else '\n';out=[]
 for line in lines:
  m=re.match(r'(.+?)\s+:\s+([0-9a-fA-F]+)',line)
  key=m.group(1).replace('\\','/') if m else None
  if key in blobs:
   seen.add(key);out.append(m.group(1)+' : '+hashlib.md5(blobs[key]).hexdigest()+nl)
  else:out.append(line)
 assert set(blobs)<=seen,(role,'manifest lacks owned tables',set(blobs)-seen)
 buf=''.join(out).encode('utf-8');(target/'AllTableDataMd5.txt').write_bytes(buf);record['manifest']={'before_sha256':sha(raw),'after_sha256':sha(buf),'updated_only':sorted(seen)};report['targets'][role]=record
(OUT/'plan.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'candidate':str(OUT),'targets':{k:len(v['files']) for k,v in report['targets'].items()},'shared_written':False},ensure_ascii=False))
