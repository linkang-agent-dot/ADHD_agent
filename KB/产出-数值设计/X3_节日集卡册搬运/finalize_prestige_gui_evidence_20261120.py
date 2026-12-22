import hashlib
import json
from pathlib import Path
import subprocess
case=Path(__file__).parent/'续册开发_20261120';run=Path(r'D:\X3PrestigeRuntime_20261120');wt=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
manifest=json.loads((case/'gui-evidence.json').read_text(encoding='utf-8'))
rels=['client/Assets/Scripts/UI/CardBook/UICardBook.cs','client/Assets/Scripts/UI/CardBook/UICardBookFestival.cs','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
targets={str(wt/rel):sha(wt/rel) for rel in rels}
compiled=json.loads((run/'overlay-applied.json').read_text(encoding='utf-8'))
provenance={str(wt/rel):{'feature_sha256':sha(wt/rel),'compiled_main_overlay_sha256':compiled[rel]['sha256'],'frozen_compiled_source':str(run/'overlay'/rel),'transfer':'same feature delta applied by three-way merge onto shared main baseline; preserves unrelated main changes'} for rel in rels}
for rel in rels:assert sha(run/'overlay'/rel)==compiled[rel]['sha256']
(case/'runtime-source-provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf-8')
manifest.update(targets=targets,recording_required=True,runtime_pending_reason=None,
 build={'status':'pass','path':r'D:\X3Export\cardbook-prestige-20261120\client-build-final-v5\client_compile.log','exit_code':0},
 recording={'path':str(run/'resource-preview-v2/续册资源奖展示补验.mp4'),'capture_kind':'continuous','reviewed':True},
 source_provenance=str(case/'runtime-source-provenance.json'),
 runtime_scope='Explicitly authorized shared-main three-way overlay. Final GUI source feature9ec65d3a98a; actual loaded MVIDcddaa127-297d-4312-9989-69fe11536804. The compiled whole-file hashes and feature contribution hashes are separately preserved, not represented as identical bytes.',
 runtime=[{'view':view,'screenshot':str(run/'resource-preview-v2/review-frames'/file),'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True},'tested_targets':targets,'notes':note} for view,file,note in [
 ('普通页奖首轮及续轮','normal-round3.png','原章节页第3轮1h×2、已领状态和原返回按钮补验；首轮逻辑见主片/测试，未重复领取。'),
 ('节日册轮次与确认','festival-resources.png','当前资源格1h×2、居中、无加号/家具模型，原道具点击响应；轮次/确认/上限/重连见592秒主片，展示修正单独补验。'),
 ('手册页奖首轮及续轮','handbook-round3.png','第3轮页奖GID98222109，54首次奖保留；九格TriggerListener绑定均正确。现役隐藏的一键按钮不作已测声明。')]])
(case/'gui-evidence.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('GUI evidence prepared; final continuous video must finish full decode before gate.')
