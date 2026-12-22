import sys,json
from pathlib import Path
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
case=Path(__file__).parent;b=Bridge(port=6401,timeout=40)
code='''string P(UnityEngine.Transform t){return t.parent==null?t.name:P(t.parent)+"/"+t.name;}var p=UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.GameObject>("Assets/Res/UI/Prefab/FishingGame/UiFishingGuide.prefab");return Newtonsoft.Json.JsonConvert.SerializeObject(p.GetComponentsInChildren<UnityEngine.UI.Text>(true).Select(t=>new{path=P(t.transform),text=t.text,size=t.rectTransform.rect.size.ToString(),font=t.fontSize,fit=t.resizeTextForBestFit,scrollParent=t.GetComponentInParent<UnityEngine.UI.ScrollRect>()!=null}));'''
r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'safety_checks':False}});b.close();assert r['result']['success'],r
v=r['result']['data']['result'];(case/'guide-prefab-text-inspection.json').write_text(v,encoding='utf-8');print(v)
