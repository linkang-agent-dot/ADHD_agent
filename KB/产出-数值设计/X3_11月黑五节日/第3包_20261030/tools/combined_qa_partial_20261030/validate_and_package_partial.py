from pathlib import Path
import sys,json,hashlib,importlib,argparse,shutil,csv,io,datetime
sys.dont_write_bytecode=True
R=Path(r'D:\x3-combined-qa-20261030\combined_closure_minimal_20261030T0700')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def md5(p):return hashlib.md5(p.read_bytes()).hexdigest()
def plain(msg):
 from google.protobuf.json_format import MessageToDict
 return MessageToDict(msg,preserving_proto_field_name=True)
def writejson(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def manifest(p):
 d={}
 for l in p.read_text(encoding='utf-8-sig').splitlines():
  k,v=l.split(' : ');assert k not in d;d[k]=v
 return d
def main():
 ap=argparse.ArgumentParser(description='Default read-only 17-table/16-language preservation audit. --package emits only validated targets and exact live-MD5 delta into NEW D output. Never feeds.');ap.add_argument('--export-root',type=Path,default=R/'official_export');ap.add_argument('--output',type=Path,required=True);ap.add_argument('--package',action='store_true');a=ap.parse_args();out=a.output.resolve();assert out.drive.upper()=='D:' and not out.exists();out.mkdir(parents=True);live=Path(r'C:\x3-project\client\Assets\Res\Config\ProtoGen');ex=a.export_root;assert (ex/'python_pb').is_dir();sys.path.insert(0,str(ex/'python_pb'));target={k:set(v) for k,v in json.loads((R/'target_tables.json').read_text(encoding='utf-8')).items()};keys=set(json.loads((R/'allowed_language_keys.json').read_text(encoding='utf-8')));assert len(target)==17 and len(keys)>=57
 guards={str(p):sha(p) for p in live.rglob('*') if p.is_file() and (p.suffix=='.bytes' or p.name in ['AllTableDataMd5.txt','LangInfo.json'])};reports=[];errors=[];fieldspec={('PlayerTitle',k):{'ObtainDesc'} for k in ['129','130','131']};fieldspec[('PlayerTitle','330')]=set();fieldspec[('HeroSkin','104404')]={'AdvanceCost'};fieldspec[('ActvOnline','108502')]={'ActvName','ActvDesc'}
 surface=json.loads((R/'multi_surface_audit.json').read_text(encoding='utf-8'))
 for path,h in surface['read_guard'].items():assert sha(Path(path))==h,('Game/Map/Center/client disk source changed',path)
 for name,ids in target.items():
  nf=ex/'ProtoGen'/(name+'.bytes');lf=live/nf.name;r={'table':name,'target_ids':sorted(ids),'export_sha256':sha(nf) if nf.is_file() else None,'live_sha256':sha(lf) if lf.is_file() else None}
  if not nf.exists():errors.append({'table':name,'missing_export_file':str(nf)});reports.append(r);continue
  module=importlib.import_module(name+'_pb2');cls=getattr(module,'C'+name);new=cls();new.ParseFromString(nf.read_bytes());assert 'Configs' in new.DESCRIPTOR.fields_by_name,name;r['new_count']=len(new.Configs);ni={str(k):v for k,v in new.Configs.items()};missing_targets=sorted(ids-set(ni));r['missing_target_ids']=missing_targets
  if missing_targets:errors.append({'table':name,'missing_target_ids':missing_targets})
  if lf.is_file():
   old=cls();old.ParseFromString(lf.read_bytes());oi={str(k):v for k,v in old.Configs.items()};r['old_count']=len(oi);r['deleted_live_ids']=sorted(set(oi)-set(ni));r['changed_live_rows']=[]
   if r['deleted_live_ids']:errors.append({'table':name,'deleted_live_ids':r['deleted_live_ids']})
   for key in sorted(set(oi)&set(ni)):
    if oi[key].SerializeToString(deterministic=True)==ni[key].SerializeToString(deterministic=True):continue
    x=plain(oi[key]);y=plain(ni[key]);changed={n:{'live':x.get(n),'candidate':y.get(n)} for n in set(x)|set(y) if x.get(n)!=y.get(n)};r['changed_live_rows'].append({'id':key,'fields':changed})
    if key not in ids or not changed or (name,key) in fieldspec and not set(changed)<=fieldspec[(name,key)]:errors.append({'table':name,'unapproved_live_field_change':key,'fields':changed})
   r['new_ids']=sorted(set(ni)-set(oi));unexpected=set(r['new_ids'])-ids
   if unexpected:errors.append({'table':name,'unapproved_added_ids':sorted(unexpected)})
  reports.append(r)
 import CustomMessage_pb2 as cm
 lang_reports=[];replacement_files={n+'.bytes':ex/'ProtoGen'/(n+'.bytes') for n in target}
 # Source values for all 57 targets, not just absence checks.
 rows=list(csv.reader(io.StringIO((R/'input/tsv/i18n/Text__Text.tsv').read_text(encoding='utf-8-sig')),delimiter='\t'));langs=rows[0][3:19];source={}
 for row in rows[3:]:
  if not row:continue
  for k in row[0].split('|'):
   if k in keys:source[k]=row[3:19]
 assert keys<=source.keys()
 for f in sorted((live/'i18n').glob('*.bytes')):
  lang=f.stem;n=ex/'ProtoGen/i18n'/f.name;x=cm.CDictStringStringInnerMessage();x.ParseFromString(f.read_bytes());y=cm.CDictStringStringInnerMessage();y.ParseFromString(n.read_bytes());missing=sorted(set(x.Vals)-set(y.Vals));changed=[k for k,v in x.Vals.items() if k not in keys and y.Vals.get(k)!=v];bad=[k for k in keys if y.Vals.get(k)!=source[k][langs.index(lang)]];r={'language':lang,'live_keys':len(x.Vals),'candidate_keys':len(y.Vals),'missing_live_keys':missing,'changed_non_target_keys':changed,'wrong_target_values':bad,'live_sha256':sha(f),'candidate_sha256':sha(n)};lang_reports.append(r);replacement_files[str(Path('i18n')/f.name)]=n
  if missing or changed or bad:errors.append({'language':lang,'missing':missing,'changed_non_target':changed,'wrong_target':bad})
 assert len(lang_reports)==16
 # Exact preserve policy for every non-target live bytes and manifest entry.
 lm=manifest(live/'AllTableDataMd5.txt');newmd=dict(lm)
 for path,file in replacement_files.items():
  assert file.is_file();newmd[path]=md5(file)
 preserved=[{'path':str(f.relative_to(live)),'source':str(f),'sha256':sha(f),'md5':md5(f)} for f in live.rglob('*.bytes') if str(f.relative_to(live)) not in replacement_files]
 stale=[r['path'] for r in preserved if lm.get(r['path'])!=r['md5']]
 # Existing stale entries are retained, never silently repaired outside the target scope.
 changed_inputs=[p for p,h in guards.items() if sha(Path(p))!=h]+[p for p,h in surface['read_guard'].items() if sha(Path(p))!=h]
 if changed_inputs:errors.append({'read_live_source_changed':changed_inputs})
 summary={'status':'PASS' if not errors else 'BLOCKED','qa_only':True,'default_read_only':not a.package,'tables':reports,'languages':lang_reports,'errors':errors,'preserved_non_target_live_bytes':len(preserved),'existing_live_md5_stale_untouched':stale,'replacement_files':list(replacement_files),'stage_thresholds_qa_only':[500,1500],'no_feed':True,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};writejson(out/'partial_validation.json',summary);writejson(out/'preserved_live_files.json',preserved);writejson(out/'live_read_guard.json',guards)
 if a.package and not errors:
  p=out/'partial/ProtoGen';p.mkdir(parents=True)
  for rel,f in replacement_files.items():dst=p/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dst);assert sha(dst)==sha(f)
  # Keep all original non-target MD5 lines, update/append only the 33 affected paths.
  original=(live/'AllTableDataMd5.txt').read_text(encoding='utf-8-sig').splitlines(keepends=True);seen=set();lines=[]
  for line in original:
   key=line.rstrip('\r\n').split(' : ')[0];seen.add(key);lines.append(key+' : '+newmd[key]+'\n' if key in replacement_files else line)
  for key in sorted(set(replacement_files)-seen):lines.append(key+' : '+newmd[key]+'\n')
  (out/'AllTableDataMd5.CLIENT_PREVIEW_NOT_FOR_COPY.txt').write_text(''.join(lines),encoding='utf-8',newline='');check=manifest(out/'AllTableDataMd5.CLIENT_PREVIEW_NOT_FOR_COPY.txt');assert all(check[k]==v for k,v in lm.items() if k not in replacement_files)
  writejson(out/'partial_package_manifest.json',{'status':'READY_FOR_REVIEW_NOT_FEED','targets':len(target),'languages':16,'files':{r:{'path':str(p/r),'sha256':sha(p/r),'md5':md5(p/r)} for r in replacement_files},'live_manifest_sha256':sha(live/'AllTableDataMd5.txt'),'merged_manifest_sha256':sha(out/'AllTableDataMd5.CLIENT_PREVIEW_NOT_FOR_COPY.txt'),'preserved_live_files_manifest':str(out/'preserved_live_files.json'),'never_whole_manifest_replaced':True,'not_applied':True})
 print(json.dumps({'status':summary['status'],'tables':len(reports),'languages':len(lang_reports),'errors_count':len(errors),'preserved_live_files':len(preserved),'partial_package':bool(a.package and not errors),'errors':errors[:5]},ensure_ascii=False));raise SystemExit(0 if not errors else 2)
if __name__=='__main__':main()
