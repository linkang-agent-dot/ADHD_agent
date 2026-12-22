from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).parent
review=json.loads((root/'video-review-v2.json').read_text(encoding='utf-8'));assert review['full_decode_exit']==0
review.update(reviewed=True,reviewed_at=datetime.now(timezone.utc).isoformat(),review_notes='Final exported MP4 keyframes self-viewed: confirmation readable, four resources complete/no cosmetic, disabled page unobstructed. 233.7-323.1s account-switch attempt explicitly warning, not counted. Source frames continuous; no screenshot montage.')
(root/'video-review-v2.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
p=root/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'))
targets={}
for item in json.loads((root/'tested-source-fingerprints.json').read_text(encoding='utf-8'))['ui_sources']:
    source=root/'overlay'/item['file'];assert source.is_file()
    digest=hashlib.sha256(source.read_bytes()).hexdigest();assert digest==item['tested_sha256']
    targets[str(source)]=digest
m['targets']=targets
ins=json.loads((root/'inspection.json').read_text(encoding='utf-8'));ins['targets']=list(targets)
(root/'inspection.json').write_text(json.dumps(ins,ensure_ascii=False,indent=2),encoding='utf-8')
m['build']={'status':'pass','path':str(root/'compiled-candidate.json'),'exit_code':0,'offline_client_log':str(root.parent/'df/client-build.log'),'local_server_builds':str(root/'test-build-receipt.json'),'reason':'Actual tested Editor MVID c3bf312a loaded with compiling/updating false; runtime executed exact prepared overlay UI sources. Later archival copies are not treated as modified source.'}
evidence=[('新确认与余卡','r2-confirm.png','r2-native-confirm-after.json'),('R2R3同养成奖励','r3-resource-row.png','r3-reward-delta.json'),('关闭开关后的册页','off-final-visible.png','off-r3-after.json')]
m['runtime']=[{'view':view,'screenshot':str(root/image),'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True},'tested_targets':m['targets'],'evidence':str(root/data),'notes':'Self-viewed actual screenshot and final MP4; exact frozen candidate sources. Closed switch page covers existing R3 player; no claim of a second new QA.'} for view,image,data in evidence]
m['recording']={'path':review['video'],'capture_kind':'continuous','reviewed':True,'review':str(root/'video-review-v2.json')}
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Three observed views recorded; final video reviewed and decode0')
