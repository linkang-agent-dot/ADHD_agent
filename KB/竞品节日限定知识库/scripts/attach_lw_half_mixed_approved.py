"""Compose existing adapters privately and commit one approved mixed diff once."""
import argparse,copy,json,subprocess,sys
from pathlib import Path
from gallery_external_media import sha
from attach_lw_half_explicit_subset import web_safe_integers
S=Path(__file__).resolve().parent;O=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\native_appearance_overlays.json')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');scope=read(e/'approved_scope.json')
 original=O.read_bytes();before=json.loads(original);digest=sha(O)
 if a.apply:assert read(e/'attachment-plan.json')['input_overlay_sha256']==digest
 assert scope['approved_keys']==['last_war-skin-'+i for i in cfg['ids']]
 work=e/('private-apply' if a.apply else 'private-plan');assert not work.exists();work.mkdir();private=work/'overlay.json';private.write_bytes(original)
 stages=[]
 for label,ids,script in [('new',cfg['new_ids'],'attach_lw_half_explicit_subset.py'),('covers',cfg['cover_ids'],'replace_lw_approved_covers.py')]:
  target=work/label;target.mkdir();sub=copy.deepcopy(scope);sub['approved_keys']=['last_war-skin-'+i for i in ids];sub['quality_warning_ids']=[i for i in cfg['quality_warning_ids'] if i in ids]
  if label=='covers':sub['cover_warning_policy']='explicit'
  write(target/'approved_scope.json',sub);write(target/'keys.json',{'keys':sub['approved_keys'],'expected_count':len(ids),'scope_SHA':sha(target/'approved_scope.json')})
  cmd=[sys.executable,'-X','utf8',str(S/script),'--evidence-dir',str(target),'--overlay-file',str(private),'--apply']
  if label=='new':cmd+=['--scope-file',str(target/'approved_scope.json'),'--keys-file',str(target/'keys.json')]
  result=subprocess.run(cmd,capture_output=True,encoding='utf-8');(target/'adapter.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8');assert result.returncode==0,result.stdout+result.stderr
  packet=read(target/'attachment.json');assert packet['result']=='PASS' and packet['applied'];stages.append((label,packet))
 candidate=read(private);actions=[];checks={};newkeys={'last_war-skin-'+i for i in cfg['new_ids']};coverkeys={'last_war-skin-'+i for i in cfg['cover_ids']}
 for label,packet in stages:
  checks.update(packet['source_SHA'])
  for action in packet['actions']:
   action['action_kind']='new' if label=='new' else 'cover_replacement';actions.append(action)
 for key in newkeys:
  image=candidate[key]['preview_image'];image['label']=image['label'].replace('主体偏小·待重取景','').strip(' ·');assert not image['quality_warning'] and '主体偏小' not in image['label']
 for key in coverkeys:
  prior=before[key]['additional_preview_media'];assert candidate[key]['additional_preview_media'][:len(prior)]==prior
  assert candidate[key]['original_world_proof']==before[key]['original_world_proof']
  assert candidate[key]['preview_image']['quality_warning']==('主体偏小·待重取景' if key.rsplit('-',1)[-1] in cfg['quality_warning_ids'] else '')
 keys=set(scope['approved_keys']);assert newkeys|coverkeys==keys and not newkeys&coverkeys
 assert {k for k in set(before)|set(candidate) if before.get(k)!=candidate.get(k)}==keys
 for key in keys:
  for field in ['original_world_proof','dynamic_review','additional_preview_media','cover_replacement_proof']:
   assert web_safe_integers(candidate[key].get(field))==candidate[key].get(field),(key,field,'unsafe JSON integer')
 assert O.read_bytes()==original
 if a.apply:
  backup=e/'overlay_before.json';assert not backup.exists();backup.write_bytes(original)
  staged=O.with_suffix('.json.next');write(staged,candidate);assert O.read_bytes()==original;staged.replace(O)
 packet={'result':'PASS','applied':a.apply,'mode':'mixed','new_A_B_C':[len(newkeys),0,0],'approved_dispatch_count':len(keys),'attached_subset':len(keys),'approved_remaining_after_batch':0,'keys':[r['key'] for r in actions],'actions':actions,'source_SHA':checks,'immutable_manifest':scope['source_manifest_snapshot'],'input_overlay_sha256':digest,'new_keys':sorted(newkeys),'cover_keys':sorted(coverkeys),'all_prior_cover_pair_full_media_retained':True,'private_adapter_outputs':str(work)}
 write(e/('attachment.json' if a.apply else 'attachment-plan.json'),packet)
 print(json.dumps({'result':'PASS','applied':a.apply,'new':len(newkeys),'cover_updates':len(coverkeys),'changed_keys':len(keys),'source_files':len(checks)},ensure_ascii=False))
if __name__=='__main__':main()
