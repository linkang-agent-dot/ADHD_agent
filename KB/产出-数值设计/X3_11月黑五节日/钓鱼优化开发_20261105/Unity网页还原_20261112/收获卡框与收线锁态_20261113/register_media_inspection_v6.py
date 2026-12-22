from pathlib import Path
import json
case=Path(__file__).parent;wt=Path('E:/x3p-wt-fishing-review-fixes-20261113')
p=case/'inspection.json';d=json.loads(p.read_text(encoding='utf-8'))
for rel in ['client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4','client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg']:
 t=str(wt/rel)
 if t not in d['targets']:d['targets'].append(t)
d['nodes'].append({'path':'UIActivityFishGame/WebFrame/VideoBackground','parent_chain':['UIRoot','UIActvMainPanel','Panel/Pages','UIActivityFishGame','WebFrame'],'layout_owner':'Existing full1080x1920 video rect / FishingGame DK','layout':{'existing_idle_contact_normalized':[.807,.28],'new_SS_contact_mean':[.68497,.34588],'new_SS_121_frame_drift_px':[.7527,1.1127],'reel_contact_normalized':[.695,.341],'source_resolution':[720,1280],'format':'24fps H264 High muted; preserve existing meta GUIDs and DK; source SS5.088s / return5.042s scaled0.5'},'binding_review':'Existing DK_FishingGame_AminaSternIdleV7Video and DK_FishingGame_AminaSternPosterV7 resolve to these exact resources; registered return DK retained. New idle/return source reviewed; entering transition remains unresolved and old candidate is retained until acceptable new source.'})
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
qa=Path('E:/X3FishingReopen_20261113_100206/qa.json');q=json.loads(qa.read_text(encoding='utf-8'))
if not any(v['aid']==7707554821141954565 for v in q['created_server_activities']):q['created_server_activities'].append({'cfg':10072111,'aid':7707554821141954565,'ark_id':7707554821141954560,'start_ms':1794601824904,'end_ms':1794616673568,'auto_child':True,'ownership':'Confirmed native arkData.arkActivityId equals reopened owned root; evidence qa-puzzle/host-identities.json'})
qa.write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf-8')
