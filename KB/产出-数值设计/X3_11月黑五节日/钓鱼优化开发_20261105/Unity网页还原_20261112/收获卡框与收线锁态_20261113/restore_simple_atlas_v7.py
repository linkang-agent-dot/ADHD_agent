from pathlib import Path
import subprocess,re
case=Path(__file__).parent;wt=Path('E:/x3p-wt-fishing-review-fixes-20261113');rel='client/Assets/Scripts/UI/Actv/FishingGame/UiFishingAtlas.cs';p=wt/rel
old=p.read_text(encoding='utf-8');backup=case/'atlas-v6-rejected.cs.txt';assert not backup.exists();backup.write_text(old,encoding='utf-8')
s=subprocess.check_output(['git','-C',str(wt),'show','HEAD:'+rel]).decode('utf-8')
# Retain the independently requested weight bounds correction.
record=old[old.index('        private void ApplyAtlasRecordLayout()'):old.index('        private RectTransform mCollectionRewardsDialog')]
s=s.replace('world == null ? -10 : -55','world == null ? -10 : -36')
start=s.index('            var outerRecord = mWeightInfo.GetComponent<Image>();',s.index('        private void ApplyAtlasTypography()'))
end=s.index('            mUnlockTxt.fontSize = 28;',start)
s=s[:start]+'            ApplyAtlasRecordLayout();\n'+s[end:]
s=s.replace('        private static TFWText AtlasText(',record+'        private static TFWText AtlasText(',1)
# The user wants the original directly claimable strip, not a second reward window.
assert 'CollectionRewardsDialog' not in s and 'mPreviewMilestones' not in s
s=s.replace('            AtlasWeb(number, new Rect(120, 963, 155, 40));','            AtlasWeb(number, new Rect(120, 892, 155, 36));')
s=s.replace('new Rect(57, 1110, 40, 40)','new Rect(57, 930, 40, 36)').replace('new Rect(310, 1110, 40, 40)','new Rect(310, 930, 40, 36)').replace('new Rect(125, 1110, 155, 40)','new Rect(125, 930, 155, 36)')
needle='            AtlasWeb(mAtlasPageLabel.rectTransform, new Rect(125, 930, 155, 36));'
assert needle in s
s=s.replace(needle,needle+'''\n            var separator = LocalizationMgr.CurrentLanguage is "cn" or "zh" ? "" : " ";
            var rewardTitle = AtlasText("CollectionRewardsTitle", grid.transform,
                FishingGameText.Get("LC_EVENT_actv_fishing_guide_title") + separator + FishingGameText.Get("LC_EVENT_rewards_view"),
                30, new Color32(92, 58, 30, 255));
            AtlasWeb(rewardTitle.rectTransform, new Rect(54.667f, 974, 283.333f, 30));''')
# Keep the current confirmed fishing backdrop fix.
if 'blur.DisableBlur()' not in s:
 needle='            ApplyAtlasTypography();\n        }\n        protected override void OnShown()'
 assert needle in s
 s=s.replace(needle,'''            ApplyAtlasTypography();
            var blur = GameObject.GetComponent<UIBlur>();
            if (blur != null) { blur.DisableBlur(); blur.autoBlur = false; blur.enabled = false; }
        }
        protected override void OnShown()''',1)
p.write_text(s,encoding='utf-8',newline='')
print('atlas restored native direct claim; count892/page930/title974/track1008; keep weight/backdrop fix')
