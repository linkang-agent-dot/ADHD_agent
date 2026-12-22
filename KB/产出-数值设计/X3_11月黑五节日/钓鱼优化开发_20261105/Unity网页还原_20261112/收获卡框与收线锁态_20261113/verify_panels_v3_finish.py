from pathlib import Path
import sys, json, time
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge

case = Path(__file__).parent
out = case / 'runtime-v3'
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
    return cs('var go=Root(UI.WndMgr.GetByTypeName('+json.dumps(window)+')).transform.Find('+json.dumps(path)+').gameObject;var ped=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);UnityEngine.EventSystems.ExecuteEvents.Execute(go,ped,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(go,ped,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(go,ped,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "native click";')

try:
    click('UiFishingAtlas','Book/21201482/CollectionRewardsEntry')
    assert cs('return Root(UI.WndMgr.GetByTypeName("UiFishingAtlas")).transform.Find("CollectionRewardsDialog").gameObject.activeSelf.ToString();')=='True'
    shot('atlas_rewards_top','UiFishingAtlas')
    cs('var w=UI.WndMgr.GetByTypeName("UiFishingAtlas");var s=(UnityEngine.UI.ScrollRect)w.GetType().GetField("mCollectionScroll",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(w);s.verticalNormalizedPosition=0;return "scroll end";')
    shot('atlas_rewards_bottom','UiFishingAtlas')
    click('UiFishingAtlas','CollectionRewardsDialog/Panel/Close')
    assert cs('return Root(UI.WndMgr.GetByTypeName("UiFishingAtlas")).transform.Find("CollectionRewardsDialog").gameObject.activeSelf.ToString();')=='False'
    shot('atlas_return','UiFishingAtlas')
    print(cs('var a=UI.WndMgr.Get<UI.UIActvMainPanel>();return a==null?"activity panel absent":a.IsActive.ToString();'),flush=True)
    close('UiFishingAtlas')
    cs('UI.WndMgr.ClearPushes();UI.UIHelper.OpenActivityPanel('+aid+',false);return "reopen settled main";')
    time.sleep(3)
    shot('main_settled','UIActvMainPanel')
    (out/'interaction.json').write_text(json.dumps({'runtime_uid':32660,'aid':qa['aid'],'native_overview_click_opens_details':True,'detail_close_returns_book':True,'detail_scroll_top_and_bottom':True},indent=2),encoding='utf-8')
finally:b.close()
