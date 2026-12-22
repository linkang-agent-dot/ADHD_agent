from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/record_slot_card_languages_20261109.py';s=p.read_text(encoding='utf-8')
s=s.replace('import sys,json,ast,time','import sys,json,ast,time\nfrom PIL import Image')
s=s.replace('slot_languages_v3','slot_languages_v4').replace('语言切换_原像_v3','语言切换_原像_v4').replace('纪念卡16语','纪念卡16语_修正')
old='  act(c);time.sleep(1.2)'
new='''  act(c);time.sleep(1.2)
  check="""var j=Newtonsoft.Json.Linq.JObject.Parse(System.IO.File.ReadAllText(@\"OUT\"));var u=FindUI(\"UIMemoryList\");var ids=(System.Collections.Generic.List<int>)typeof(UI.UIMemoryList).GetField(\"mMemorialIDs\",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);var index=ids.IndexOf(80);var cell=System.Linq.Enumerable.First(UIObject(\"UIMemoryList\").GetComponentsInChildren<UI.LoopScrollItem>(),x=>x.index==index);var txt=cell.transform.Find(\"Txtdesc\").GetComponent<TFW.UI.TFWText>();UnityEngine.Canvas.ForceUpdateCanvases();var expected=TFW.Localization.LocalizationMgr.Get(GameCommon.Cfg.CMemorialCard.I(80).GetTips);if(txt.text!=expected)throw new System.Exception(\"Bound source not in requested language\");if(txt.resizeTextMinSize!=24||txt.cachedTextGenerator.fontSizeUsedForBestFit<24||txt.cachedTextGenerator.characterCountVisible<txt.text.Length)throw new System.Exception(\"Text too small or truncated\");j[\"render\"]=new Newtonsoft.Json.Linq.JObject{[\"boundText\"]=txt.text,[\"minimum\"]=txt.resizeTextMinSize,[\"fontUsed\"]=txt.cachedTextGenerator.fontSizeUsedForBestFit,[\"lines\"]=txt.cachedTextGenerator.lineCount,[\"textLength\"]=txt.text.Length,[\"visibleCharacters\"]=txt.cachedTextGenerator.characterCountVisible};System.IO.File.WriteAllText(@\"OUT\",j.ToString());return \"NATIVE_TEXT_READABLE_AND_COMPLETE\";""".replace('OUT',out.as_posix())
  act(check)'''
assert s.count(old)==1;s=s.replace(old,new)
marker='  results.append('
wait='''  deadline=time.monotonic()+10
  while True:
   try:
    if shot.is_file() and shot.stat().st_size>0:
     with Image.open(shot) as im:im.verify()
     break
   except OSError:pass
   assert time.monotonic()<deadline,('Screenshot not complete',str(shot));time.sleep(.1)
'''
assert s.count(marker)==1;s=s.replace(marker,wait+marker)
s=s.replace('03_纪念卡获取提示16语','07_纪念卡字体修正后16语')
out=R/'tools/record_slot_card_languages_fixed_20261109.py';compile(s,str(out),'exec');out.write_text(s,encoding='utf-8');print(out,flush=True)
