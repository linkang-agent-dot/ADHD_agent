"""Use unchanged strict full-media gates for 1..9 new roots; separate near cover keeps full source interval."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_freeze_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={
"note['visual_review']=='passed' and len(note['accepted'])==10":"note['visual_review']=='passed' and 1<=len(note['accepted'])<10",
"len({r['id'] for r in accepted})==10":"len({r['id'] for r in accepted})==len(accepted)",
"(1000,10*220)":"(1000,len(accepted)*220)",
"record['native_interval_seconds']==cc['full_interval_original_request_seconds']==121":"record['native_interval_seconds']==cc['full_interval_original_request_seconds']==cc['full_details_source']['full_interval_seconds'] and cc['full_details_source']['full_native_frames']==record['frames'] and record['native_interval_seconds']>6",
"封面另次6秒原速近景节选；详情为原121秒全区间宽景":"封面另次6秒原速近景节选；详情保留原完整记录区间宽景",
"Full121s media/frames unchanged.":"Original full-interval media/frames unchanged.",
"'configuration_count':10,'appearance_count':10,'qualified_count':10,'leader_accepted_count':0,'leader_pending_count':10":"'configuration_count':len(records),'appearance_count':len(records),'qualified_count':len(records),'leader_accepted_count':0,'leader_pending_count':len(records)",
"'new_A_B_C':[10,0,0]":"'new_A_B_C':[len(records),0,0]",
"# SS后半：10款自验通过，待leader":"# SS后半：新增候选自验通过，待leader（本目录数量以manifest为准）"
}
for old,new in changes.items():
 expected=2 if old in ["(1000,10*220)","封面另次6秒原速近景节选；详情为原121秒全区间宽景"] else 1
 assert s.count(old)==expected,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
