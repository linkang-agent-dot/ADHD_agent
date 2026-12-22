"""Reject unsafe integer IDs in only the approved web projection, before upload."""
import argparse,json
from pathlib import Path
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir
 keys=json.loads((e/'keys.json').read_text(encoding='utf-8'))['keys']
 data=json.loads(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\native_appearance_overlays.json').read_text(encoding='utf-8'));violations=[]
 def walk(v,path):
  if isinstance(v,int) and abs(v)>2**53-1:violations.append({'path':path,'exact_integer':str(v)})
  elif isinstance(v,dict):
   for k,item in v.items():walk(item,path+'.'+k)
  elif isinstance(v,list):
   for i,item in enumerate(v):walk(item,path+f'[{i}]')
 for key in keys:
  row=data[key]
  for field in ['original_world_proof','dynamic_review','additional_preview_media']:walk(row.get(field),key+'.'+field)
 result={'result':'FAIL' if violations else 'PASS','keys':keys,'unsafe_integer_count':len(violations),'violations':violations,'scope':'Web provenance projection only; raw source audit files retain original bytes and hashes.'}
 (e/'numeric_id_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'result':result['result'],'keys_checked':len(keys),'unsafe_integer_count':len(violations)}));return 1 if violations else 0
if __name__=='__main__':raise SystemExit(main())
