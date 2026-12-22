import json, sys, shutil
E = sys.argv[1]; W = r'C:\x3p-wt-siren-stage-v2-20261104'
P = 'UIActvScoreTemplate'
def n(path, chain, owner, layout, bind): return dict(path=path, parent_chain=chain, layout_owner=owner, layout=layout, binding_review=bind)
nodes = [
 n(P+'/Root/Animation/Top', [P,'Root','Animation'], 'RectTransform only; no LayoutGroup/Fitter on Top (Animation has single MB 4d0390bd tween, not layout)',
   dict(anchorMin=[0,1], anchorMax=[1,1], pivot=[0.5,1], anchoredPosition=[0,-100], sizeDelta=[0,600]),
   'reached as mGoTime.parent; height +300 in showcase mode grows downward (pivot y=1)'),
 n(P+'/Root/Animation/Page', [P,'Root','Animation'], 'RectTransform vertical stretch; List child LoopVerticalScrollRect fills Page',
   dict(anchorMin=[0.5,0], anchorMax=[0.5,1], pivot=[0.5,0.5], anchoredPosition=[0,-235], sizeDelta=[1050,-910], offsetMax_y=-690, offsetMin_y=220),
   'mGoPage SetActive(!mShowEnd) in RefreshView; showcase offsetMax.y -300 so list top follows Top bottom'),
 n(P+'/Root/Animation/Top/ActvRank', [P,'Root','Animation','Top'], 'nested prefab instance anchored to Top TOP edge -> does not follow Top height',
   dict(anchorMin=[0,1], anchorMax=[0,1], anchoredPosition=[213,-440], sizeDelta=[380,120]),
   'mGoActvRank -> ActvRank.ShowRank rank reward strip; shift -300 manually in showcase'),
 n(P+'/Root/Animation/Top/UIBtnGift', [P,'Root','Animation','Top'], 'nested prefab anchored top-right', dict(anchorMin=[1,1], anchorMax=[1,1], anchoredPosition=[-123,-415], sizeDelta=[170,170]), 'mUIBtnGift.ShowGift; shift -300 with strip'),
 n(P+'/Root/Animation/Top/UIBtnProperty', [P,'Root','Animation','Top'], 'nested prefab anchored top-left', dict(anchorMin=[0,1], anchorMax=[0,1], anchoredPosition=[480,-450], sizeDelta=[100,100]), 'mUIBtnProperty.ShowProperty; shift -300 with strip'),
 n(P+'/Root/Animation/Top/bg+txt_rank+txt_score+btn_task', [P,'Root','Animation','Top'], 'anchored to Top BOTTOM -> follow Top height automatically',
   dict(bg=dict(anchorMin=[0,0], anchorMax=[1,0], pos=[0,51], size=[-46,68]), txt_score=dict(anchor=[0,0], pos=[111,50]), txt_rank=dict(anchor=[1,0], pos=[-38,52.19]), btn_task=dict(anchor=[0,0], pos=[71,50])),
   'mTFWTextTxtScore/TxtRank bound in RefreshView/ShowSelfRank; no change'),
 n(P+'/Root/Role', [P,'Root'], 'RectTransform+TFWImage+EffectDisplay(2012b3f9); child VideoRoot nested prefab b1218027',
   dict(anchorMin=[0.5,1], anchorMax=[0.5,1], anchoredPosition=[210,-880], sizeDelta=[1024,1536]),
   'mEffectDisplayRole via SetActivityBaseInfo->ApplyActivityRoleDisplay plays DK_Video as SBS transparent (m_IsTransparentVideo=true); opaque siren clip would split -> showcase deactivates Role, clones VideoRoot as ShowcaseVideoRoot (same pattern as UIActvCumRecharge.RankShow siren showcase)'),
 n(P+'/Root/BG', [P,'Root'], 'RectTransform top-stretch height 944', dict(anchorMin=[0,1], anchorMax=[1,1], sizeDelta=[0,944], pivot=[0.5,1]), 'mTFWImageBG <- ActvOnline.ActvImg (106031 DK_img_Activity_Monopoly_deepsea_bg); unchanged'),
]
S = r'C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\b8550c9f-dd02-4c02-b23b-e4aafdecb38c\scratchpad'
shutil.copy(S + r'\rankshow.cs', E + r'\ref_UIActvCumRecharge.RankShow_df11.cs')
d = dict(references=[E + r'\ref_UIActvCumRecharge.RankShow_df11.cs', E + r'\prefab_tree_df11_f771e1a.txt'],
         targets=[W + r'\client\Assets\Scripts\UI\Actv\UIActvScoreTemplate.cs', W + r'\client\Assets\Scripts\UI\Actv\UIActvScoreTemplate.Showcase.cs', W + r'\gdconfig\tsv\ActvOnline__ActvOnline.tsv'],
         nodes=nodes)
json.dump(d, open(E + r'\inspection.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
m = json.load(open(E + r'\gui-evidence.json', encoding='utf-8'))
m['inspection'] = E + r'\inspection.json'; m['recording_required'] = True
json.dump(m, open(E + r'\gui-evidence.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
