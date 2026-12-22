from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
t=ast.parse((R/'tools/slot_live_action_20261109.py').read_text(encoding='utf-8'));prefix=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='prefix' for x in n.targets))
code='''var lang0=TFW.Localization.LocalizationMgr.CurrentLanguage;var init=UnityEngine.PlayerPrefs.GetString("INIT_TIPS");var pref=UnityEngine.PlayerPrefs.GetString("LOCALIZATION_LANGUAGE_PLAYER_SETTING");var root=UIObject("UIMemoryList");var u=FindUI("UIMemoryList");var ids=(System.Collections.Generic.List<int>)typeof(UI.UIMemoryList).GetField("mMemorialIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);var index=ids.IndexOf(80);var cell=System.Linq.Enumerable.First(root.GetComponentsInChildren<UI.LoopScrollItem>(),x=>x.index==index);var text=cell.transform.Find("Txtdesc").GetComponent<TFW.UI.TFWText>();var oldMin=text.resizeTextMinSize;var result=new Newtonsoft.Json.Linq.JArray();
try{foreach(var lang in new[]{"jp","th"}){TFW.Localization.LocalizationMgr.CurrentLanguage=lang;text.text=GameCommon.Cfg.CMemorialCard.I(80).GetTips;text.resizeTextMinSize=24;text.SetVerticesDirty();UnityEngine.Canvas.ForceUpdateCanvases();result.Add(new Newtonsoft.Json.Linq.JObject{["language"]=lang,["text"]=text.text,["minimum"]=text.resizeTextMinSize,["fontUsed"]=text.cachedTextGenerator.fontSizeUsedForBestFit,["lineCount"]=text.cachedTextGenerator.lineCount,["textLength"]=text.text.Length,["characters"]=text.cachedTextGenerator.characterCount,["visibleCharacters"]=text.cachedTextGenerator.characterCountVisible});}}
finally{text.resizeTextMinSize=oldMin;TFW.Localization.LocalizationMgr.CurrentLanguage=lang0;UnityEngine.PlayerPrefs.SetString("INIT_TIPS",init);UnityEngine.PlayerPrefs.SetString("LOCALIZATION_LANGUAGE_PLAYER_SETTING",pref);UnityEngine.PlayerPrefs.Save();}
System.IO.File.WriteAllText(@"OUT",result.ToString());return "MINIMUM_FONT_POLICY_PROBED_RESTORED";'''.replace('OUT',(D/'纪念卡长文本_最小字号24验证.json').as_posix())
b=Bridge(port=6401,timeout=60)
try:r=b.send({'type':'execute_code','params':{'action':'execute','code':prefix+code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
assert r.get('result',{}).get('success') is True,str(r)[:1200]
print((D/'纪念卡长文本_最小字号24验证.json').read_text(encoding='utf-8'),flush=True)
