from pathlib import Path
import sys, json, time
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge

case = Path(__file__).parent
out = case / 'runtime-v3'
out.mkdir(exist_ok=True)
qa = json.loads(Path('E:/X3FishingReopen_20261113_100206/qa.json').read_text(encoding='utf-8'))
aid = str(qa['aid']) + 'L'
b = None
for _ in range(25):
    try:
        candidate = Bridge(port=6401, timeout=4)
        if 'UNITY-MCP' in candidate.hello:
            candidate.sock.settimeout(40)
            b = candidate
            break
        candidate.close()
    except OSError:
        pass
    time.sleep(2)
if b is None: raise RuntimeError('Bridge not ready after Play reload')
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
    for _ in range(25):
        if cs('return Logic.G.PlayerID.ToString();')=='32660':break
        time.sleep(2)
    else:raise RuntimeError('QA not logged in')
    assert cs('return (typeof(UI.UiFishingAtlas).GetField("mPreviewMilestones",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance)!=null).ToString();')=='True'
    cs('UI.WndMgr.ClearPushes();UI.UIHelper.OpenActivityPanel('+aid+',false);return "opened";')
    time.sleep(2)
    cs('UI.WndMgr.Show<UI.UIMonopolyPigBanck>(new UI.UIMonopolyPigBanckData{ActivityId='+aid+'});return "opened";')
    time.sleep(1)
    for _ in range(2):click('UIMonopolyPigBanck','FishingPiggyDesign720/FishingTierLeft')
    for i in range(3):
        shot('piggy_tier'+str(i+1),'UIMonopolyPigBanck')
        click('UIMonopolyPigBanck','FishingPiggyDesign720/FishingTierRight')
    close('UIMonopolyPigBanck')
    assert cs('return UI.FishingGameNavigation.ShowAtlas('+aid+').ToString();')=='True'
    shot('atlas_overview','UiFishingAtlas')
    cs('var w=UI.WndMgr.GetByTypeName("UiFishingAtlas");var preview=Root(w).transform.Find("Book/21201482/CollectionRewardsEntry");var v=preview.GetComponentsInChildren<UI.ItemUnitView>(false).First();UnityEngine.EventSystems.ExecuteEvents.Execute(v.gameObject,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "preview reward native click";')
    assert cs('return Root(UI.WndMgr.GetByTypeName("UiFishingAtlas")).transform.Find("CollectionRewardsDialog").gameObject.activeSelf.ToString();')=='True'
    shot('atlas_rewards_top','UiFishingAtlas')
    cs('var w=UI.WndMgr.GetByTypeName("UiFishingAtlas");var s=(UnityEngine.UI.ScrollRect)w.GetType().GetField("mCollectionScroll",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(w);s.verticalNormalizedPosition=0;return "scroll end";')
    shot('atlas_rewards_bottom','UiFishingAtlas')
    click('UiFishingAtlas','CollectionRewardsDialog/Panel/Close')
    assert cs('return Root(UI.WndMgr.GetByTypeName("UiFishingAtlas")).transform.Find("CollectionRewardsDialog").gameObject.activeSelf.ToString();')=='False'
    shot('atlas_return','UiFishingAtlas')
    (out/'interaction.json').write_text(json.dumps({'runtime_uid':32660,'aid':qa['aid'],'native_reward_click_opens_details':True,'detail_close_returns_book':True,'detail_scroll_top_and_bottom':True},indent=2),encoding='utf-8')
    print('V3 CAPTURED',flush=True)
finally:b.close()
