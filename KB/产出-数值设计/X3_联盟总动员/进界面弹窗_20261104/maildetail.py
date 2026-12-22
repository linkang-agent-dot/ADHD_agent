import drv, time
C = r'''UI.WndMgr.Hide<UI.UIMailDetail>(true);
foreach(var box in new[]{0,1,2,3,4,5,6}){var d=TFW.TgsHelper.Instance.GetMailBriefs(box);if(d==null)continue;
 foreach(var kv in d){var b=kv.Value;if(b.Title=="公会远航赛奖励补发"){
  UI.WndMgr.ShowAsSub(typeof(UI.UIMail),typeof(UI.UIMailDetail),new UI.UIMailDetailData(){MailBrief=b});
  return "shown box="+box+" id="+kv.Key;}}}
return "not found";'''
print(drv.cs(C.replace('\n', ' ')))
time.sleep(3)
print(drv.cs('var w=UI.WndMgr.Get<UI.UIMailDetail>();return "detail="+(w!=null&&w.IsActive);'))
