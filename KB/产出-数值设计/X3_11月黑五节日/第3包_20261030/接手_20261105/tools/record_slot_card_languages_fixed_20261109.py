"""Load real language packs and render the native unowned-card source text."""
from pathlib import Path
import sys,json,ast,time
from PIL import Image
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';raw=Path('C:/X3RecDrafts_20261109_slot_languages_v4');assert not raw.exists()
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
import x3_game_rec as rec,x3_review_rec as rr,x3_actv_shot as shots
tree=ast.parse((R/'tools/slot_live_action_20261109.py').read_text(encoding='utf-8'));prefix=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='prefix' for t in n.targets))
b=Bridge(port=6401,timeout=60);events=[]
def run(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}});events.append(r)
 (D/'纪念卡16语_修正_桥回执.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:1200]
 return r['result'].get('data',{}).get('result'),json.dumps(r)
shots.call=run
def act(c):return run(prefix+c)
keysfile=R/'数值配置_v1_1502/纪念卡返场补充/获取提示修复.json';k=json.loads(keysfile.read_text(encoding='utf-8'));keys=k['keys']+k['label_auto_keys']+['Text_ActvExchange_MemorialCard_MaxLevel']
backup=D/'语言切换_原像_v4.json';assert not backup.exists()
act('''var j=new Newtonsoft.Json.Linq.JObject{["language"]=TFW.Localization.LocalizationMgr.CurrentLanguage};var prefs=new Newtonsoft.Json.Linq.JObject();foreach(var key in new[]{"LOCALIZATION_LANGUAGE_PLAYER_SETTING","INIT_TIPS"})prefs[key]=new Newtonsoft.Json.Linq.JObject{["exists"]=UnityEngine.PlayerPrefs.HasKey(key),["value"]=UnityEngine.PlayerPrefs.GetString(key)};j["prefs"]=prefs;System.IO.File.WriteAllText(@"OUT",j.ToString());return "LANGUAGE_PREFS_BACKED_UP";'''.replace('OUT',backup.as_posix()))
old=json.loads(backup.read_text(encoding='utf-8'));started=False;results=[]
try:
 print(rec.start(str(raw),30,540),flush=True);started=True;m=rr.Marker()
 langs=act('var f=typeof(TFW.Localization.LocalizationMgr).GetField("sSupportedLanguages",System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.NonPublic);return string.Join(",",(System.Collections.Generic.List<string>)f.GetValue(null));')[0].split(',');assert len(langs)==16 and len(set(langs))==16
 for lang in langs:
  m.mark('纪念卡获取提示 · '+lang,'原生卡册；16语实际语言包加载，五张返场卡的两种提示及背包提示共同校验')
  out=D/('纪念卡16语_修正_'+lang+'.json')
  c='''TFW.Localization.LocalizationMgr.CurrentLanguage=LANG;if(TFW.Localization.LocalizationMgr.CurrentLanguage!=LANG)throw new System.Exception("Language not loaded");var j=new Newtonsoft.Json.Linq.JObject{["language"]=TFW.Localization.LocalizationMgr.CurrentLanguage,["loadStats"]=TFW.Localization.LocalizationMgr.LastLoadStats};var values=new Newtonsoft.Json.Linq.JObject();foreach(var key in new string[]KEYS){var value=TFW.Localization.LocalizationMgr.Get(key);if(string.IsNullOrEmpty(value)||value==key)throw new System.Exception("Unresolved "+key);values[key]=value;}j["values"]=values;
var u=FindUI("UIMemoryList");typeof(UI.UIMemoryList).GetMethod("RefreshMemorial",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).Invoke(u,null);var ids=(System.Collections.Generic.List<int>)typeof(UI.UIMemoryList).GetField("mMemorialIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);var index=ids.IndexOf(80);if(index<0)throw new System.Exception("Unowned card missing");UIObject("UIMemoryList").transform.Find("Root/Animation/Page_card/List").GetComponent<UnityEngine.UI.LoopVerticalScrollRect>().ScrollToCell(index,0f);System.IO.File.WriteAllText(@"OUT",j.ToString());return "REAL_LANGUAGE_LOADED_AND_BOOK_REFRESHED";'''.replace('=LANG','='+json.dumps(lang)).replace('KEYS','{'+','.join(json.dumps(x) for x in keys)+'}').replace('OUT',out.as_posix())
  act(c);time.sleep(1.2)
  check="""var j=Newtonsoft.Json.Linq.JObject.Parse(System.IO.File.ReadAllText(@"OUT"));var u=FindUI("UIMemoryList");var ids=(System.Collections.Generic.List<int>)typeof(UI.UIMemoryList).GetField("mMemorialIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);var index=ids.IndexOf(80);var cell=System.Linq.Enumerable.First(UIObject("UIMemoryList").GetComponentsInChildren<UI.LoopScrollItem>(),x=>x.index==index);var txt=cell.transform.Find("Txtdesc").GetComponent<TFW.UI.TFWText>();UnityEngine.Canvas.ForceUpdateCanvases();var expected=TFW.Localization.LocalizationMgr.Get(GameCommon.Cfg.CMemorialCard.I(80).GetTips);if(txt.text!=expected)throw new System.Exception("Bound source not in requested language");if(txt.resizeTextMinSize!=24||txt.cachedTextGenerator.fontSizeUsedForBestFit<24||txt.cachedTextGenerator.characterCountVisible<txt.text.Length)throw new System.Exception("Text too small or truncated");j["render"]=new Newtonsoft.Json.Linq.JObject{["boundText"]=txt.text,["minimum"]=txt.resizeTextMinSize,["fontUsed"]=txt.cachedTextGenerator.fontSizeUsedForBestFit,["lines"]=txt.cachedTextGenerator.lineCount,["textLength"]=txt.text.Length,["visibleCharacters"]=txt.cachedTextGenerator.characterCountVisible};System.IO.File.WriteAllText(@"OUT",j.ToString());return "NATIVE_TEXT_READABLE_AND_COMPLETE";""".replace('OUT',out.as_posix())
  act(check)
  shot=D/('纪念卡16语_修正_'+lang+'.png');act('UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(shot)+'");return "SHOT";')
  deadline=time.monotonic()+10
  while True:
   try:
    if shot.is_file() and shot.stat().st_size>0:
     with Image.open(shot) as im:im.verify()
     break
   except OSError:pass
   assert time.monotonic()<deadline,('Screenshot not complete',str(shot));time.sleep(.1)
  results.append({'language':lang,'runtime_values':str(out),'screenshot':str(shot),'keys':len(keys)})
finally:
 act('TFW.Localization.LocalizationMgr.CurrentLanguage='+json.dumps(old['language'])+';return "ORIGINAL_LANGUAGE_RESTORED";')
 for key,info in old['prefs'].items():
  act(('UnityEngine.PlayerPrefs.SetString('+json.dumps(key)+','+json.dumps(info['value'])+');' if info['exists'] else 'UnityEngine.PlayerPrefs.DeleteKey('+json.dumps(key)+');')+'UnityEngine.PlayerPrefs.Save();return "ORIGINAL_PREF_RESTORED";')
 if started:print(rec.stop(),flush=True)
 b.close()
(D/'纪念卡16语_修正_运行核对.json').write_text(json.dumps({'languages':results,'original_language_restored':True,'original_two_prefs_restored':True,'render_review_pending':True},ensure_ascii=False,indent=2),encoding='utf-8')
rawmp4=D/'07_纪念卡字体修正后16语_raw.mp4';out=D/'07_纪念卡字体修正后16语_验收.mp4'
print(rec.build(str(raw),str(rawmp4)),flush=True);print(rr.compose(str(rawmp4),m.steps,str(out),title='返场纪念卡｜16语真实语言包与卡册',rules=['16种语言逐一加载并刷新原生卡册','每语21个相关key运行时解析；原语言已还原','五张卡同一组来源说明，非截图拼片']),flush=True)
