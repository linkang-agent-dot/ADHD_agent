"""Persist inspected native layout fixes in the owned worktree only."""
from pathlib import Path
import json,subprocess,sys,hashlib
R=Path(__file__).resolve().parents[1];D=R/'界面接手实现_20261106';N=R/'Unity实机_20261109'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='feature/bf-slot-v1-df-20261105'
p=D/'inspection.json';j=json.loads(p.read_text(encoding='utf-8'))
live=json.loads((N/'首屏_运行布局排查.json').read_text(encoding='utf-8'))
assert live.get('nodes') and live['growthbox']['DKIcon']=='DK_icon_item_bf_celeste_growthbox'
for n in live['nodes']:
 j['nodes'].append({'path':'live32584::'+n['path'],'parent_chain':n['path'].split('/')[:-1],'layout_owner':'Native RectTransform; Stage clones inherit template anchor; EffectDisplay resolves VideoRoot; ActvRank owns its native width','layout':n,'binding_review':'UISlotMachine.V5 BindV5/RefreshV5Stages and EffectDisplay.ResolveVideoRoot inspected; no numeric changes'})
j['references'].append(str(N/'首屏_运行布局排查.json'))
p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',str(D/'gui-evidence.json'),'--phase','inspect'],check=True)
b=W/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs';s=b.read_text(encoding='utf-8')
old='''            if (fields["sibling"] != null) target.SetSiblingIndex((int)fields["sibling"]);'''
new='''            if (fields["scale"] != null) rect.localScale = Vector3.one * (float)fields["scale"];
            if (fields["videoSize"] != null)
            {
                var display = target.GetComponent<EffectDisplay>()
                    ?? throw new InvalidOperationException("videoSize requires native EffectDisplay");
                var serialized = new SerializedObject(display);
                serialized.FindProperty("customVideoRootRect").boolValue = true;
                serialized.ApplyModifiedPropertiesWithoutUndo();
                var video = target.Find(EffectDisplay.VideoRootName) as RectTransform;
                if (video == null)
                {
                    video = Object.Instantiate(RequirePrefab(VIDEO_TEMPLATE), target, false).GetComponent<RectTransform>();
                    video.name = EffectDisplay.VideoRootName;
                }
                video.anchorMin = video.anchorMax = video.pivot = Vector2.one * .5f;
                video.anchoredPosition = Vector2.zero;
                video.sizeDelta = ReadVector(fields["videoSize"], new Vector2(675, 1200));
                video.localScale = Vector3.one;
            }
            if (fields["clipPadding"] is JArray padding && padding.Count == 4)
            {
                var mask = target.GetComponent<RectMask2D>() ?? target.gameObject.AddComponent<RectMask2D>();
                mask.padding = new Vector4((float)padding[0], (float)padding[1], (float)padding[2], (float)padding[3]);
            }
'''+old
assert s.count(old)==1 and 'fields["videoSize"]' not in s
b.write_text(s.replace(old,new),encoding='utf-8')
p=W/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachineGuiLayout.json';j=json.loads(p.read_text(encoding='utf-8'));edits=j['v5']['edits']
def edit(path,**fields):
 row=next((x for x in edits if x['path']==path),None)
 if row is None: row={'path':path};edits.append(row)
 row.update(fields)
edit('Root/StageBar/Viewport/Content/Template',anchor=[0,.5],pivot=[.5,.5])
edit('Root/Role',pos=[260,250],videoSize=[675,1200])
edit('Root/Animation/Top/txt_title',pos=[25,-48])
edit('Root/Animation/Top/txt_desc',pos=[25,-194],size=[500,112],font=28,minFont=26)
edit('Root/Animation/Top/ActvRank',pos=[-280,-275])
edit('Root/Animation/FeatureEntries/SetEntry',pos=[110,-80],scale=.7)
edit('Root/Animation/FeatureEntries/BtnPlayCG',pos=[300,-80],scale=.7)
for i,x in enumerate([-240,0,240]):edit('Root/SlotPanel/Reel'+str(i),pos=[x,-178],clipPadding=[0,100,0,100])
p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('OWN_WT_LAYOUT_BATCH_PREPARED',flush=True)
