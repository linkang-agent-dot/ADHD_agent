"""Add required source/dynamic fields in new versions; preserve frozen reports and all media hashes."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();scope=read(D/'范围与进度.json');assigned={r['id']:r for r in scope['records']};audit={r['id']:r for r in read(D/'后半原prefab动态审计.json')['records']};at=datetime.now().astimezone().isoformat();versions=[]
for oldname in ['报审_111首批10款_0923','报审_111第二批10款_0934']:
 old=D/oldname;oldpath=old/'manifest.json';oldsha=sha(oldpath);m=read(oldpath);dest=D/(oldname+'_来源补齐');assert not dest.exists();dest.mkdir();(dest/'逐款JSON').mkdir();records=[]
 for original in m['records']:
  rec=json.loads(json.dumps(original));sid=rec['id'];a=audit[sid];assert sid in assigned and assigned[sid]['qualified'] and a['has_dynamic'] is True and sha(Path(a['source_path']))==a['source_sha256']
  for k in ['cover','detail','mp4','original_frames']:assert sha(Path(rec[k]['path']))==original[k]['sha256']
  rec.update(has_dynamic=True,dynamic_verdict='有动态',dynamic_evidence=a['dynamic_evidence'],source_path=a['source_path'],source_sha256=a['source_sha256'],source_physical_path=a['source_physical_path'],original_prefab_component_counts=a['component_counts'],qualification_gaps=rec.get('warnings',[]),metadata_only_supplement=True,parent_frozen_manifest=str(oldpath),parent_frozen_manifest_sha256=oldsha)
  assert rec['combined_media_sha256']==original['combined_media_sha256'];(dest/'逐款JSON'/(sid+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf-8');records.append(rec);assigned[sid].update(manifest=str(dest/'manifest.json'),media_record=str(dest/'逐款JSON'/(sid+'.json')))
 for name in ['封面实际解码接触表.png','原区间接触表.png','自验.json']:shutil.copyfile(old/name,dest/name)
 m.update(at=at,records=records,parent_frozen_manifest=str(oldpath),parent_frozen_manifest_sha256=oldsha,metadata_only_supplement=True,all_four_media_SHA_unchanged=True,new_A_B_C=[0,0,0],qualification_count_not_incremented=True,contact_sheet=str(dest/'封面实际解码接触表.png'),native_contact_sheet=str(dest/'原区间接触表.png'),self_review=str(dest/'自验.json'));(dest/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');assert sha(oldpath)==oldsha
 (dest/'README.md').write_text('# 同媒体来源字段补齐版\n\n只补逐款原prefab路径/SHA、显式has_dynamic与原层级动态证据/缺口；四类媒体和实际GIF/原区间接触表SHA完全不变，原冻结报审不改。不增加合格计数、不继承leader批准，ready仍false。原报审：'+str(oldpath)+'，SHA '+oldsha+'。\n',encoding='utf-8');versions.append({'parent_manifest':str(oldpath),'parent_sha256':oldsha,'manifest':str(dest/'manifest.json'),'sha256':sha(dest/'manifest.json'),'ids':m['ids'],'metadata_only':True,'new_A_B_C':[0,0,0]})
 for batch in scope['review_batches']:
  if batch['manifest']==str(oldpath):batch.update(manifest=str(dest/'manifest.json'),sha256=sha(dest/'manifest.json'),parent_manifest=str(oldpath),parent_sha256=oldsha,metadata_only_supplement=True)
scope.update(at=at,qualified_count=sum(r['qualified'] for r in scope['records']));assert scope['qualified_count']==20;(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');(D/'来源字段补齐_20款回执.json').write_text(json.dumps({'at':at,'versions':versions,'new_A_B_C':[0,0,0],'qualified_count_unchanged':20,'source_SHA_freshly_checked':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(versions,ensure_ascii=False))
