from pathlib import Path
p=Path(__file__).with_name('verify_v6.py');s=p.read_text(encoding='utf-8')
head=s.split('\ntry:\n for _ in range(35):',1)[0]
body='''
try:
 info=cs('var w=UI.WndMgr.GetByTypeName("UiFishingResult");var f=(UnityEngine.UI.Image)Field(w,"mHarvestFrame");var s=f.sprite;return Newtonsoft.Json.JsonConvert.SerializeObject(new{texture=new[]{s.texture.width,s.texture.height},rect=s.rect.ToString(),pivot=s.pivot.ToString(),ppu=s.pixelsPerUnit,outerUV=UnityEngine.Sprites.DataUtility.GetOuterUV(s).ToString(),uv=s.uv.Select(x=>x.ToString()),vertices=s.vertices.Select(x=>x.ToString())});')
 (out/'card-sprite-uv.json').write_text(info,encoding='utf-8');print(info,flush=True)
 (out/'bait-gift-bindings.json').write_text(cs('var w=UI.WndMgr.Get<UI.UIHeroExchangePack>();var d=(UI.UIHeroExchangePackData)w.GetType().BaseType.GetProperty("Data",System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(w);return Newtonsoft.Json.JsonConvert.SerializeObject(new{cfgs=d.packIDs,instances=d.giftIDs,rows=Root(w).GetComponentsInChildren<UnityEngine.UI.Text>(true).Where(x=>x.gameObject.activeInHierarchy).Select(x=>x.text)});'),encoding='utf-8')
 close('UIHeroExchangePack')
 click('UIActivityFishGame','SafeArea/Content/BtnBook');shot('atlas_overview_scene','UiFishingAtlas')
 click('UiFishingAtlas','Book/21201482/CollectionRewardsEntry');shot('atlas_rewards_large_top','UiFishingAtlas')
 cs('var w=UI.WndMgr.GetByTypeName("UiFishingAtlas");((UnityEngine.UI.ScrollRect)Field(w,"mCollectionScroll")).verticalNormalizedPosition=0;return "bottom";');shot('atlas_rewards_large_bottom','UiFishingAtlas')
 click('UiFishingAtlas','CollectionRewardsDialog/Panel/Close');close('UiFishingAtlas')
 cs('var w=UI.WndMgr.Get<UI.UIActvMainPanel>();var tabs=(System.Collections.Generic.List<UI.UIActivityData>)Field(w,"mActivityDatas");var i=tabs.FindIndex(x=>x.CfgId==10072111);if(i<0)throw new System.Exception("Puzzle still missing");var tc=Field(w,"mTabGroupControllerContent");tc.GetType().GetMethod("SwitchTab").Invoke(tc,new object[]{i});return i.ToString();')
 shot('puzzle_tab','UIActvMainPanel')
 cs('UI.UIHelper.OpenActivityPanel('+aid+',false);return "return main";')
 print('V6 REMAINING PAGES CAPTURED',flush=True)
finally:b.close()
'''
Path(__file__).with_name('verify_v6_finish.py').write_text(head+body,encoding='utf-8')
