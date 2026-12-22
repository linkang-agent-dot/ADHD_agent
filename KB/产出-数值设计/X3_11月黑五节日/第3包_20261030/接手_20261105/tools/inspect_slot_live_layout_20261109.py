"""Export actual layout ownership and icon state in one read-only bridge batch."""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';out=D/'首屏_运行布局排查.json'
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
code='''var all=UnityEngine.Resources.FindObjectsOfTypeAll<UnityEngine.RectTransform>();
var candidates=System.Linq.Enumerable.Where(all,x=>!UnityEditor.EditorUtility.IsPersistent(x)&&x.name=="SlotPanel").ToArray();
var windows=new Newtonsoft.Json.Linq.JArray();UnityEngine.RectTransform root=null;
var goProperty=typeof(UI.UIBase).GetProperty("GameObject",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
foreach(var layer in new[]{UI.UILayer.Scene,UI.UILayer.Window,UI.UILayer.Overlying,UI.UILayer.Warning,UI.UILayer.Guide,UI.UILayer.Floats,UI.UILayer.Loading})foreach(var u in UI.WndMgr.GetLayerUIs(layer)){var go=goProperty.GetValue(u) as UnityEngine.GameObject;windows.Add(new Newtonsoft.Json.Linq.JObject{["type"]=u.GetType().FullName,["name"]=go==null?"NULL":go.name,["active"]=go!=null&&go.activeInHierarchy});if(u.GetType().FullName=="UI.UISlotMachine"&&go!=null)root=go.GetComponent<UnityEngine.RectTransform>();}
if(root==null&&candidates.Length>0)root=(System.Linq.Enumerable.FirstOrDefault(candidates,x=>x.gameObject.activeInHierarchy)??candidates[0]).parent.parent as UnityEngine.RectTransform;
if(root==null){System.IO.File.WriteAllText(@"OUTPUT",new Newtonsoft.Json.Linq.JObject{["windows"]=windows,["rectCount"]=all.Length,["slotNames"]=new Newtonsoft.Json.Linq.JArray(System.Linq.Enumerable.Select(System.Linq.Enumerable.Where(all,x=>x.name.IndexOf("slot",System.StringComparison.OrdinalIgnoreCase)>=0),x=>x.name))}.ToString());return "SLOT_DISCOVERY_SAVED";}
var paths=new System.Collections.Generic.List<string>{"Root/Role","Root/Animation/Top","Root/Animation/Top/txt_title","Root/Animation/Top/txt_desc","Root/Animation/Top/ActvRank","Root/Animation/FeatureEntries","Root/Animation/Middle/Log","Root/SlotPanel","Root/SlotPanel/Reel0","Root/SlotPanel/Reel0/Strip","Root/StageBar","Root/StageBar/Viewport","Root/StageBar/Viewport/Content"};
foreach(var p in new[]{"Root/Role/VideoRoot","Root/SlotPanel/MachineShell"})paths.Add(p);
var features=root.Find("Root/Animation/FeatureEntries");foreach(UnityEngine.Transform child in features)paths.Add("Root/Animation/FeatureEntries/"+child.name);
var content=root.Find("Root/StageBar/Viewport/Content");for(int i=0;i<System.Math.Min(3,content.childCount);i++)paths.Add("Root/StageBar/Viewport/Content/"+content.GetChild(i).name);
var result=new Newtonsoft.Json.Linq.JObject();var nodes=new Newtonsoft.Json.Linq.JArray();
foreach(var path in paths){var t=root.Find(path) as UnityEngine.RectTransform;if(t==null)continue;var n=new Newtonsoft.Json.Linq.JObject();n["path"]=path;n["anchorMin"]=t.anchorMin.ToString();n["anchorMax"]=t.anchorMax.ToString();n["pivot"]=t.pivot.ToString();n["pos"]=t.anchoredPosition.ToString();n["size"]=t.sizeDelta.ToString();n["localScale"]=t.localScale.ToString();n["rect"]=t.rect.ToString();n["components"]=string.Join(",",System.Linq.Enumerable.Select(t.GetComponents<UnityEngine.Component>(),c=>c==null?"missing":c.GetType().FullName));
var corners=new UnityEngine.Vector3[4];t.GetWorldCorners(corners);var canvas=t.GetComponentInParent<UnityEngine.Canvas>();var camera=canvas!=null&&canvas.renderMode==UnityEngine.RenderMode.ScreenSpaceOverlay?null:UI.WndMgr.UICamera;n["screenCorners"]=new Newtonsoft.Json.Linq.JArray(System.Linq.Enumerable.Select(corners,c=>UnityEngine.RectTransformUtility.WorldToScreenPoint(camera,c).ToString()));
var text=t.GetComponent<TFW.UI.TFWText>();if(text!=null){n["text"]=text.text;n["fontSize"]=text.fontSize;n["bestFit"]=text.resizeTextForBestFit;n["preferredHeight"]=text.preferredHeight;n["alignment"]=text.alignment.ToString();}
var images=new Newtonsoft.Json.Linq.JArray();foreach(var im in t.GetComponentsInChildren<TFW.UI.TFWImage>(true)){if(images.Count>=8)break;images.Add(new Newtonsoft.Json.Linq.JObject{["name"]=im.name,["sprite"]=im.sprite==null?"NULL":im.sprite.name,["color"]=im.color.ToString()});}n["images"]=images;nodes.Add(n);}
result["nodes"]=nodes;result["windows"]=windows;result["growthbox"]=Newtonsoft.Json.Linq.JToken.FromObject(GameCommon.Cfg.CItem.I(3791005));
var role=root.Find("Root/Role");var tree=new Newtonsoft.Json.Linq.JArray();foreach(var t in role.GetComponentsInChildren<UnityEngine.Transform>(true)){tree.Add(new Newtonsoft.Json.Linq.JObject{["name"]=t.name,["pos"]=t.localPosition.ToString(),["scale"]=t.localScale.ToString(),["components"]=string.Join(",",System.Linq.Enumerable.Select(t.GetComponents<UnityEngine.Component>(),c=>c==null?"missing":c.GetType().FullName))});if(tree.Count>=35)break;}result["roleTree"]=tree;
System.IO.File.WriteAllText(@"OUTPUT",result.ToString());return "SLOT_LAYOUT_CAPTURED";'''.replace('OUTPUT',out.as_posix())
b=Bridge(port=6401,timeout=60)
try:r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
(D/'首屏布局排查_桥回执.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
assert r.get('status')=='success',str(r)[:700]
assert out.exists(),str(r)[:700]
print('LIVE_LAYOUT_INSPECTION',out,flush=True)
