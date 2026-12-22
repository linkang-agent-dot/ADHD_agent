from pathlib import Path
import sys,json,hashlib,importlib,argparse,datetime,csv,io,collections
sys.dont_write_bytecode=True
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def plain(msg):
 from google.protobuf.json_format import MessageToDict
 return MessageToDict(msg,preserving_proto_field_name=True)
def summarize_map(a,b):
 oldkeys={str(k):k for k in a};newkeys={str(k):k for k in b};missing=sorted(set(oldkeys)-set(newkeys));new=sorted(set(newkeys)-set(oldkeys));changed=[]
 for key in sorted(set(oldkeys)&set(newkeys)):
  x=a[oldkeys[key]];y=b[newkeys[key]]
  if hasattr(x,'SerializeToString'):
   if x.SerializeToString(deterministic=True)==y.SerializeToString(deterministic=True):continue
   xd=plain(x);yd=plain(y);fields={n:{'live':xd.get(n),'snapshot':yd.get(n)} for n in set(xd)|set(yd) if xd.get(n)!=yd.get(n)};changed.append({'id':key,'fields':fields})
  elif x!=y:changed.append({'id':key,'live':x,'snapshot':y})
 return missing,new,changed
def main_cli():
 ap=argparse.ArgumentParser(description='Default read-only decoded live-vs-official-snapshot audit. Never writes config, exports or feeds.');ap.add_argument('--live',default=r'C:\x3-project\client\Assets\Res\Config\ProtoGen');ap.add_argument('--snapshot-bytes',default=r'C:\x3p-wt-siren-puzzle-20261030\.runtime_config\temp_dev\ProtoGen');ap.add_argument('--snapshot-tsv',default=r'C:\x3p-wt-siren-puzzle-20261030\.runtime_config\tsv');ap.add_argument('--pb',default=r'C:\x3p-wt-siren-puzzle-20261030\.runtime_config\temp_dev\python_pb');ap.add_argument('--output',required=True);args=ap.parse_args();out=Path(args.output);assert not out.exists(),'Output must be new';assert out.resolve().drive.upper()=='D:';out.mkdir(parents=True);(out/'table_diffs').mkdir();live=Path(args.live);snap=Path(args.snapshot_bytes);srctsv=Path(args.snapshot_tsv);sys.path.insert(0,args.pb)
 # freeze both decoded input sets and raw snapshot/current-main TSV without creating pycache in the source WT.
 guards={str(p):digest(p) for root in [live,snap,srctsv,Path(r'C:\x3-project\gdconfig\tsv')] for p in root.rglob('*') if p.is_file() and p.suffix in ['.bytes','.tsv']};reports=[];expected={'ActvOnline':{'106113'},'ChainPack':{'920'},'Pack':{str(i) for i in range(2081001,2081006)},'Reward':{str(i) for i in range(16191056,16191064)},'Item':{'230012','230013','230015','230016'}}
 for f in sorted(live.glob('*.bytes')):
  name=f.stem;sf=snap/f.name;r={'table':name,'live_path':str(f),'live_sha256':digest(f),'snapshot_path':str(sf),'snapshot_sha256':digest(sf) if sf.exists() else None}
  if not sf.is_file():r['status']='MISSING_SNAPSHOT_BYTES';reports.append(r);continue
  try:
   mod=importlib.import_module(name+'_pb2');cls=getattr(mod,'C'+name);a=cls();a.ParseFromString(f.read_bytes());b=cls();b.ParseFromString(sf.read_bytes());r['decode']='BOTH_PASS';r['binary_identical']=f.read_bytes()==sf.read_bytes();field=a.DESCRIPTOR.fields_by_name.get('Configs')
   if field and field.message_type and field.message_type.GetOptions().map_entry:
    missing,added,changed=summarize_map(a.Configs,b.Configs);r.update({'live_count':len(a.Configs),'snapshot_count':len(b.Configs),'missing_live_ids':missing,'known_album_missing':sorted(set(missing)&expected.get(name,set())),'outside_known_album_missing':sorted(set(missing)-expected.get(name,set())),'snapshot_added_ids':added,'changed_live_ids_count':len(changed),'changed_live_ids':[x['id'] for x in changed]})
    if missing or changed or added:
     payload={'table':name,'missing_live_rows':{str(k):plain(v) for k,v in a.Configs.items() if str(k) in missing},'changed_rows':changed,'snapshot_added_rows':{str(k):plain(v) for k,v in b.Configs.items() if str(k) in added}};(out/'table_diffs'/(name+'.json')).write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    r['status']='LIVE_ROWS_MISSING' if missing else ('LIVE_FIELDS_CHANGED' if changed else 'ROWS_PRESERVED')
   else:
    r['status']='IDENTICAL_NON_CONFIGS' if r['binary_identical'] else 'NON_CONFIGS_CHANGED_REQUIRES_TABLE_POLICY'
    if not r['binary_identical']:(out/'table_diffs'/(name+'.json')).write_text(json.dumps({'table':name,'live':plain(a),'snapshot':plain(b)},ensure_ascii=False,indent=2),encoding='utf-8')
  except BaseException as e:r['status']='SCHEMA_OR_DECODE_ERROR';r['error']=repr(e)
  reports.append(r)
  if len(reports)%100==0:print('DECODED',len(reports),flush=True)
 changed_inputs=[p for p,h in guards.items() if not Path(p).is_file() or digest(Path(p))!=h];blocking=[r for r in reports if r.get('outside_known_album_missing') or r['status'] in ['MISSING_SNAPSHOT_BYTES','NON_CONFIGS_CHANGED_REQUIRES_TABLE_POLICY','SCHEMA_OR_DECODE_ERROR']];summary={'status':'BLOCKED_AUDIT_ONLY_NO_EXPORT' if blocking or changed_inputs else 'NO_BROAD_ID_LOSS_FIELD_REVIEW_STILL_REQUIRED','tables':len(reports),'blocking_tables':[r['table'] for r in blocking],'input_changed':changed_inputs,'counts':dict(collections.Counter(r['status'] for r in reports)),'known_album_repair_ids':{k:sorted(v) for k,v in expected.items()},'reports':reports,'input_guards_file':'read_input_sha256.json','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Decoded official snapshot bytes vs actual current live bytes, not guessed TSV ID semantics. No config/export/feed/main/Unity/service writes.'};(out/'live_snapshot_binary_audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');(out/'read_input_sha256.json').write_text(json.dumps(guards,indent=2),encoding='utf-8');print(json.dumps({'status':summary['status'],'tables':len(reports),'counts':summary['counts'],'blocking_tables':summary['blocking_tables'],'inputs_changed':len(changed_inputs),'outside_known_album':[{'table':r['table'],'count':len(r['outside_known_album_missing']),'sample':r['outside_known_album_missing'][:10]} for r in reports if r.get('outside_known_album_missing')]},ensure_ascii=False))
if __name__=='__main__':main_cli()
