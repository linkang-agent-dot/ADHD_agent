from pathlib import Path
import sys, json, time
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge

case = Path(__file__).parent
out = case / 'runtime'
out.mkdir(exist_ok=True)
qa = json.loads(Path('E:/X3FishingReopen_20261113_100206/qa.json').read_text(encoding='utf-8'))
aid = str(qa['aid']) + 'L'
b = Bridge(port=6401, timeout=40)
root = '''UnityEngine.GameObject Root(UI.UIBase w){if(w==null)return null;for(var t=w.GetType();t!=null;t=t.BaseType){var p=t.GetProperty("GameObject",System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.DeclaredOnly);if(p!=null)return p.GetValue(w)as UnityEngine.GameObject;}return null;}'''
def cs(code):
    r = b.send({'type': 'execute_code', 'params': {'action': 'execute', 'code': root + code, 'safety_checks': False}})
    assert r.get('result', {}).get('success'), r
    return r['result']['data'].get('result')
def close(name):
    return cs('var w=UI.WndMgr.GetByTypeName('+json.dumps(name)+');if(w==null||!w.IsActive)return "absent";for(var t=w.GetType();t!=null;t=t.BaseType){var m=t.GetMethod("CloseSelf",System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.DeclaredOnly,null,System.Type.EmptyTypes,null);if(m!=null){m.Invoke(w,null);return "closed";}}return "no close";')
def shot(view, window):
    time.sleep(1.4)
    data = cs('var w=UI.WndMgr.GetByTypeName('+json.dumps(window)+');if(w==null||!w.IsActive)throw new System.Exception("Window not active");var rows=new System.Collections.Generic.List<object>();foreach(var r in Root(w).GetComponentsInChildren<UnityEngine.RectTransform>(true)){var tx=r.GetComponent<UnityEngine.UI.Text>();var im=r.GetComponent<UnityEngine.UI.Image>();rows.Add(new{name=r.name,parent=r.parent!=null?r.parent.name:null,active=r.gameObject.activeInHierarchy,size=r.sizeDelta.ToString(),position=r.anchoredPosition.ToString(),text=tx!=null?tx.text:null,fontSize=tx!=null?tx.fontSize:0,preferredHeight=tx!=null?tx.preferredHeight:0,sprite=im!=null&&im.sprite!=null?im.sprite.name:null});}return Newtonsoft.Json.JsonConvert.SerializeObject(rows);')
    (out / (view + '.json')).write_text(data, encoding='utf-8')
    p = out / (view + '.png')
    assert not p.exists(), p
    cs('UnityEngine.ScreenCapture.CaptureScreenshot('+json.dumps(p.as_posix())+');return "requested";')
    for _ in range(40):
        if p.is_file() and p.stat().st_size > 0:
            break
        time.sleep(.15)
    assert p.is_file(), p
    print('CAPTURED', view, flush=True)
def click(window, path):
    return cs('var go=Root(UI.WndMgr.GetByTypeName('+json.dumps(window)+')).transform.Find('+json.dumps(path)+').gameObject;UnityEngine.EventSystems.ExecuteEvents.Execute(go,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "native click";')

try:
    assert cs('return Logic.G.PlayerID.ToString();') == '32660'
    status=cs('return Logic.G.Player.GetMeta<Logic.ActivityMeta>().CheckFishingGame('+aid+').ToString();')
    print('ACTIVITY CHECK', status, flush=True)
    assert status == '0', 'QA review window not active'
    cs('UI.WndMgr.ClearPushes();var t=typeof(UI.FishingGameUIData).Assembly.GetType("UI.FishingGamePreferences");t.GetMethod("SetReelGuideSeen").Invoke(null,null);t.GetMethod("SetGuideSeen").Invoke(null,new object[]{'+aid+'});UI.UIHelper.OpenActivityPanel('+aid+',false);return "opened";')
    time.sleep(2)
    shot('main_after', 'UIActvMainPanel')
    group=cs('var w=UI.WndMgr.Get<UI.UIActvMainPanel>();var list=(System.Collections.IEnumerable)w.GetType().GetField("mActivityDatas",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(w);var rows=new System.Collections.Generic.List<object>();foreach(var x in list){var t=x.GetType();rows.Add(new{cfg=t.GetProperty("CfgId").GetValue(x),id=t.GetProperty("ActivityId").GetValue(x)});}return Newtonsoft.Json.JsonConvert.SerializeObject(rows);')
    (case/'new-runtime-group.json').write_text(group,encoding='utf-8')
    assert cs('return UI.FishingGameNavigation.ShowAtlas('+aid+').ToString();')=='True'
    shot('atlas_records', 'UiFishingAtlas')
    click('UiFishingAtlas', 'CollectionRewardsEntry')
    shot('atlas_rewards', 'UiFishingAtlas')
    click('UiFishingAtlas', 'CollectionRewardsDialog/Panel/Close')
    assert cs('var w=UI.WndMgr.GetByTypeName("UiFishingAtlas");return (!Root(w).transform.Find("CollectionRewardsDialog").gameObject.activeSelf).ToString();')=='True'
    close('UiFishingAtlas')
    assert cs('return UI.FishingGameNavigation.ShowAchievementPacks('+aid+').ToString();')=='True'
    shot('achievement_common', 'UIMonopolyAchievementPkg')
    close('UIMonopolyAchievementPkg')
    assert cs('return UI.FishingGameNavigation.ShowCommonOverallRank('+aid+').ToString();')=='True'
    cs('var w=UI.WndMgr.Get<UI.UIWorldTrendRank>();var t=w.GetType().GetField("mTabGroupControllerTabs",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(w);t.GetType().GetMethod("SwitchTab").Invoke(t,new object[]{1});return "rewards";')
    shot('rank_whale_reward', 'UIWorldTrendRank')
    cs('var w=UI.WndMgr.GetByTypeName("UIWorldTrendRank");foreach(var v in Root(w).GetComponentsInChildren<UI.ItemUnitView>(true)){if(v.gameObject.activeInHierarchy&&v.tempIDValView.CfgID==15174){UnityEngine.EventSystems.ExecuteEvents.Execute(v.gameObject,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "whale reward clicked";}}throw new System.Exception("Whale reward missing");')
    time.sleep(2)
    cs('UnityEngine.ScreenCapture.CaptureScreenshot('+json.dumps((out/'whale_preview.png').as_posix())+');return "requested";')
    print('WHALE PREVIEW REQUESTED', flush=True)
finally:
    b.close()
