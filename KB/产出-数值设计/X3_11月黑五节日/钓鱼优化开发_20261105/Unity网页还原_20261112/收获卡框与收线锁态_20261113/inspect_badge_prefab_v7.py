import sys,json
from pathlib import Path
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
case=Path(__file__).parent;b=Bridge(port=6401,timeout=40)
code='''string PathOf(UnityEngine.Transform t){return t.parent==null?t.name:PathOf(t.parent)+"/"+t.name;}var p=UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.GameObject>("Assets/Res/UI/Prefab/FishingGame/UiFishingAtlas.prefab");var card=p.transform.Find("Book/PageRight/Card");var rows=card.GetComponentsInChildren<UnityEngine.RectTransform>(true).Select(r=>{var im=r.GetComponent<UnityEngine.UI.Image>();var tx=r.GetComponent<UnityEngine.UI.Text>();return new{path=PathOf(r),size=r.sizeDelta.ToString(),position=r.anchoredPosition.ToString(),sprite=im!=null&&im.sprite!=null?UnityEditor.AssetDatabase.GetAssetPath(im.sprite):null,text=tx!=null?tx.text:null};});return Newtonsoft.Json.JsonConvert.SerializeObject(rows);'''
r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'safety_checks':False}});b.close();assert r['result']['success'],r
s=r['result']['data']['result'];(case/'atlas-card-prefab-tree-v7.json').write_text(s,encoding='utf-8')
for row in json.loads(s):
 if '/Quality1/' in row['path']and(row['sprite']or row['text']):print(json.dumps(row,ensure_ascii=False))
