from pathlib import Path
import sys,json,importlib,hashlib,datetime
sys.dont_write_bytecode=True
R=Path(__file__).parent;sys.path.insert(0,str(R/'official_export/python_pb'));roots={'client':Path(r'C:\x3-project\client\Assets\Res\Config\ProtoGen')}
for n in ['GameServer','MapServer','CenterServer']:roots[n]=Path(r'C:\x3-project\server')/n/'bin/Debug/net8.0/Assets/Res/Config/ProtoGen'
target=json.loads((R/'target_tables.json').read_text(encoding='utf-8'));reports=[];guard={};diffs=[]
from google.protobuf.json_format import MessageToDict as P
for table,ids in target.items():
 mod=importlib.import_module(table+'_pb2');cls=getattr(mod,'C'+table);data={}
 for label,path in roots.items():
  f=path/(table+'.bytes')
  if not f.is_file():data[label]=None;continue
  guard[str(f)]=hashlib.sha256(f.read_bytes()).hexdigest();o=cls();o.ParseFromString(f.read_bytes());data[label]={str(k):v for k,v in o.Configs.items()}
 base=data['client'] or {};r={'table':table,'client_count':len(base),'services':{}}
 for label,m in data.items():
  if label=='client':continue
  if m is None:r['services'][label]={'exists':False};continue
  extra=sorted(set(m)-set(base));missing=sorted(set(base)-set(m));changed=[]
  for k in sorted(set(base)&set(m)):
   if base[k].SerializeToString(deterministic=True)!=m[k].SerializeToString(deterministic=True):
    a=P(base[k],preserving_proto_field_name=True);b=P(m[k],preserving_proto_field_name=True);fields={f:{'client':a.get(f),'service':b.get(f)} for f in set(a)|set(b) if a.get(f)!=b.get(f)};changed.append({'id':k,'fields':fields})
  r['services'][label]={'exists':True,'count':len(m),'service_only_ids':extra,'client_only_count':len(missing),'client_only_ids':missing,'changed_common_rows':changed,'sha256':guard[str(roots[label]/(table+'.bytes'))]}
  if extra or changed:diffs.append({'table':table,'service':label,'service_only':len(extra),'sample_extra':extra[:10],'changed_common':len(changed),'sample_changed':[x['id'] for x in changed[:10]]})
 reports.append(r)
out=R/'multi_surface_audit.json';out.write_text(json.dumps({'status':'DIFFERENCE_REVIEW_REQUIRED' if diffs else 'NO_EXTRA_SERVICE_ROWS_OR_FIELD_DIFFERENCES','roots':{k:str(v) for k,v in roots.items()},'reports':reports,'differences':diffs,'read_guard':guard},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'status':'DIFFERENCE_REVIEW_REQUIRED' if diffs else 'PASS','differences':diffs},ensure_ascii=False))
