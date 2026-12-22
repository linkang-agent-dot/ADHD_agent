"""Apply two shader-proven Model VAT verdicts as a new immutable city snapshot."""
import hashlib,json
from pathlib import Path
from datetime import datetime
from collections import Counter
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';BASE=ART/'主城皮肤_批次_20261119';STAGE=ART/'交付暂存/A主城_20261119'
proof_path=BASE/'TopForce/原Model_VAT证据.json';proof_raw=proof_path.read_bytes();proof=json.loads(proof_raw)
updates=[]
for r in proof['results']:
    assert r['original_model_has_vat'] and r['original_gles_program_count']>0
    assert r['animation_parameters']['_CurrentAnimTimeScale']>0
    assert Path(r['original_gles']).is_file()
    updates.append({'key':r['key'],'game':'Top Force','id':r['id'],'name':r['name'],'has_dynamic':'是',
         'dynamic_scope':'配置原Model三维模型','world_presentation_verified':False,
         'dynamic_evidence':[{'component':'原材质VAT / 原Shader动画纹理采样','path':r['original_model_root']['asset_path'],
            'material_name':r['material_name'],'material_path_id':r['material_path_id'],
            'shader_name':r['shader_name'],'shader_source':r['shader_source'],
            'animation_texture':r['animation_texture'],'parameters':r['animation_parameters'],
            'anim_info_1':r['anim_info_1'],'valid_keywords':r['valid_keywords'],
            'original_gles':r['original_gles'],'original_gles_sha256':r['original_gles_sha256'],
            'animation_lines':r['animation_lines']}],
         'proof':str(proof_path),'proof_sha256':hashlib.sha256(proof_raw).hexdigest(),
         'gap':'原Model已证VAT动态；ModelWorld/ModelWorldHigh展示映射和完整周期GIF未完成，不冒称原地图运行已验。'})
assert len(updates)==2
source=STAGE/'主城判定总账_第2轮.json';data=json.loads(source.read_text(encoding='utf-8'));bykey={r['key']:r for r in data['records']}
for r in updates:
    original=bykey[r['key']];assert original['has_dynamic']=='未确定'
    original.update(has_dynamic='是',dynamic_evidence=r['dynamic_evidence'],gap=r['gap'],
                    source_audit_round3=r,dynamic_scope=r['dynamic_scope'],world_presentation_verified=False,
                    dynamic_audit={'status':'原Model VAT Shader正证据','manifest':str(proof_path),'prefab_scanned':True})
counts=Counter(r['has_dynamic'] for r in data['records']);assert counts=={'是':90,'否':62,'未确定':775}
for s in data['stats']:
    if s['game']=='Top Force':s.update(dynamic=6,unresolved=1)
data.update(round=3,at=datetime.now().astimezone().isoformat(),counts=dict(counts),
            status='动态90、静态62、未确定775；TopForce两款原Model的VAT已证，世界展示边界另留缺口',
            round3_source={'path':str(proof_path),'sha256':hashlib.sha256(proof_raw).hexdigest()})
data['delivery'].update(new_completed_verdicts=140,new_positive_dynamic_verdicts=78)
output=STAGE/'主城判定总账_第3轮.json';output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(BASE/output.name).write_bytes(output.read_bytes())
folder=STAGE/'判定JSON_第3轮补充';folder.mkdir(exist_ok=True)
for r in updates:(folder/(r['key']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
summary={'at':data['at'],'source':str(source),'updates':updates,'counts':dict(counts),
         'new_source_verdicts':2,'new_appearances_or_media':0,'source_identity_counts':data['source_identity_counts'],
         'output':str(output),'output_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'shared_gallery_modified':False}
(STAGE/'validation_第3轮.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'output':str(output),'updates':[(r['id'],r['name']) for r in updates],'counts':dict(counts),'source_frames_or_gifs_created':0},ensure_ascii=False))
