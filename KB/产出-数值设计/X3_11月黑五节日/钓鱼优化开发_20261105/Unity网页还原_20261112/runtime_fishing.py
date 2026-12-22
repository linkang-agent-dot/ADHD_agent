"""Fishing runtime operator. Bridge only; status is read-only, mutations require approved trial.

Reuse the verified 11-10 fishing driver with a persistent bridge. Never use its
historic UID/AID. New QA identity and the real activity instance are supplied explicitly.
"""
import argparse
import importlib.util
import json
import pathlib
import sys
import time

TOOLS = pathlib.Path(r'C:\ADHD_agent\KB\方法论\tools')
TRIAL = pathlib.Path(r'D:\X3FishingRestore_20261112\branch-baseline\trial.json')
sys.path.insert(0, str(TOOLS))
from unity_bridge import Bridge
import x3_actv_shot as shot

spec = importlib.util.spec_from_file_location('historic_fishing_driver', r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\钓鱼_3749_实机录屏_20261105\fish.py')
fish = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fish)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['status', 'open', 'inspect', 'shot', 'cast', 'close', 'hit-off'])
    p.add_argument('--approved', action='store_true')
    p.add_argument('--uid', type=int, default=0)
    p.add_argument('--aid', type=int, default=0)
    p.add_argument('--out', type=pathlib.Path)
    p.add_argument('--window', default='UIActivityFishGame')
    a = p.parse_args()
    if a.action != 'status' and (not a.approved or not TRIAL.exists() or a.uid <= 0 or a.aid <= 0):
        p.error('Mutation/capture requires leader-approved active trial, new QA UID and actual AID')
    bridge = Bridge(timeout=120)
    def call(code):
        # Do not retry a mutation after lost acknowledgement.
        r = bridge.send({'type':'execute_code','params':{'action':'execute','code':code,'safety_checks':False}})
        result = r.get('result', {})
        if r.get('status') != 'success' or not result.get('success', False):
            raise RuntimeError(json.dumps(r, ensure_ascii=False))
        return result.get('data', {}).get('result'), json.dumps(r, ensure_ascii=False)
    shot.call = call
    fish.AID = a.aid
    def emit(v):
        print(json.dumps(v, ensure_ascii=False), flush=True)
    try:
        status = call('return UnityEngine.Application.dataPath+"|play="+UnityEditor.EditorApplication.isPlaying+"|compiling="+UnityEditor.EditorApplication.isCompiling+"|updating="+UnityEditor.EditorApplication.isUpdating+"|uid="+Logic.G.PlayerID+"|protocol="+GameCommon.VersionControl.MESSAGE_VERSION+"|md5="+GameCommon.VersionControl.MESSAGE_FILE_MD5;')[0]
        emit({'status':status})
        if a.action == 'status': return
        if '|uid='+str(a.uid)+'|' not in status or '|protocol=2671|' not in status:
            raise RuntimeError('Wrong QA identity or candidate protocol; refusing action')
        if a.action == 'open':
            emit({'open':shot.open_actv(a.aid)[0]})
        elif a.action == 'close':
            emit({'close':fish.call_priv(a.window, 'CloseSelf')})
        elif a.action == 'hit-off':
            emit({'hit':fish.autohit(False)})
        elif a.action == 'cast':
            if fish.cs('var w=UI.WndMgr.Get<UI.UIActivityFishGame>();return (w!=null&&w.IsActive).ToString();') != 'True':
                raise RuntimeError('Fishing main not active')
            emit({'hit':fish.autohit(True, 8)})
            button = fish.cs(fish.BF+fish.W+'foreach(var n in new[]{"mGoFishingBtn1","mGoFishingBtn2","mGoFishingBtn3"}){var f=w.GetType().GetField(n,bf);var go=f.GetValue(w) as UnityEngine.GameObject;if(go!=null&&go.activeInHierarchy)return n;}return "none";')
            if button == 'none': raise RuntimeError('No active cast control')
            emit({'before':fish.state(),'click':fish.click_field(button)})
            deadline = time.monotonic()+90
            while time.monotonic() < deadline:
                if fish.cs('var w=UI.WndMgr.Get<UI.UiFishingResult>();return (w!=null&&w.IsActive).ToString();') == 'True':
                    emit({'result':'shown','after':fish.state()}); break
                time.sleep(0.75)
            else: raise RuntimeError('No real result within 90s; inspect before retrying')
        elif a.action == 'shot':
            if not a.out or a.out.exists(): raise RuntimeError('Supply a new output PNG path')
            a.out.parent.mkdir(parents=True, exist_ok=True)
            emit({'path':str(a.out),'captured':shot.shot(str(a.out))})
        elif a.action == 'inspect':
            if not a.out or a.out.exists(): raise RuntimeError('Supply a new layout JSON path')
            code = '''var w=UI.WndMgr.GetByTypeName("%s");if(w==null)return "null";
var rows=new System.Collections.Generic.List<object>();var root=w.GameObject.transform;
foreach(var r in root.GetComponentsInChildren<UnityEngine.RectTransform>(true)){
if(!r.gameObject.activeInHierarchy)continue;
var path=r.name;var parent=r.parent;while(parent!=null&&parent!=root){path=parent.name+"/"+path;parent=parent.parent;}
var corners=new UnityEngine.Vector3[4];r.GetWorldCorners(corners);
var camera=r.GetComponentInParent<UnityEngine.Canvas>().worldCamera;
var c=new System.Collections.Generic.List<object>();foreach(var x in corners){var v=UnityEngine.RectTransformUtility.WorldToScreenPoint(camera,x);c.Add(new{ x=v.x,y=v.y});}
var text=r.GetComponent<UnityEngine.UI.Text>();var image=r.GetComponent<UnityEngine.UI.Image>();
rows.Add(new{path=path,corners=c,text=text!=null?text.text:null,sprite=image!=null&&image.sprite!=null?image.sprite.name:null});
if(rows.Count>=1500)break;}
return Newtonsoft.Json.JsonConvert.SerializeObject(new{width=UnityEngine.Screen.width,height=UnityEngine.Screen.height,nodes=rows});''' % a.window
            value = call(code)[0]
            data = json.loads(value)
            a.out.parent.mkdir(parents=True, exist_ok=True)
            a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
            emit({'layout':str(a.out),'nodes':len(data['nodes'])})
    finally:
        if a.action == 'cast':
            try: fish.autohit(False)
            except Exception as e: print('hit callback cleanup needs inspection:',e,flush=True)
        bridge.close()

if __name__ == '__main__':
    main()
