from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
out=D/'QA活动撤场_客户端读回.json'
code='''if(Logic.G.PlayerID!=32584L||Logic.G.ServerID!=3080)throw new System.Exception("wrong QA");var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var j=new Newtonsoft.Json.Linq.JObject();foreach(var id in new[]{103791,103792,103793,103794,103795}){var a=m.GetActivityIdsByCfgID(id);j[id.ToString()]=Newtonsoft.Json.Linq.JToken.FromObject(a);if(a.Count!=0)throw new System.Exception("fixture remains: "+id);}System.IO.File.WriteAllText(@"PATH",j.ToString());return "ALL_FIVE_OWN_FIXTURES_REMOVED";'''.replace('PATH',out.as_posix())
b=Bridge(port=6401,timeout=60)
try:r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
(D/'QA撤场_bridge.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');assert r.get('result',{}).get('success') is True,str(r)[:2000]
print(out,flush=True)
