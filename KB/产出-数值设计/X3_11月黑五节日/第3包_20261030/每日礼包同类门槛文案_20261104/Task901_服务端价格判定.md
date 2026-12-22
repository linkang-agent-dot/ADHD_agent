# TaskType901 服务端判定（冻结 627e772adbd48bdcec26bbbd0e5ad7b6f98eeb32）
结论：本单 Parameter105 使用价格≥$4.99，非等于；只修文案，不改门槛或代码。
Price105.Dollar=499（美分）；循环到105之前101/102/103/104分别99/199/299/399，不会因后续更高价break而跳过105。
任务7行ID110~116，均TaskType901、Parameter1=105、Count1；完整AO→ContentID→Task链见before_chain_and_copy_changes.json。

## server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs
```text
946:         public void TriggerRechargePointCount(string priceCfgId, int giftCfgId)
947:         {
948:             if (string.IsNullOrEmpty(priceCfgId))
949:             {
950:                 return;
951:             }
952: 
953:             var price = CPackPrice.I(priceCfgId);
954: 
955:             if (price == null)
956:             {
957:                 return;
958:             }
959: 
960:             var dollar = price.Dollar;
961: 
962:             foreach (var pId in CPackPrice.Instance.IDs)
963:             {
964:                 var pidStr = pId.ToString();
965:                 var cfg = CPackPrice.I(pidStr);
966: 
967:                 if (cfg.Dollar > dollar)
968:                 {
969:                     break;
970:                 }
971: 
972:                 Handler.AddTriggerData(EventTaskType.RechargeSpecificAmountCount, pId, 1);
973:             }
974: 
```

## server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs
```text
2566:                     return ErrCode.ErrCodeGiftCfgNotFound;
2567:                 }
2568: 
2569:                 // 充值积分
2570:                 if (!string.IsNullOrEmpty(buyAllCfg.Price))
2571:                 {
2572:                     GetMeta<TriggerMeta>().TriggerRechargePointCount(buyAllCfg.Price, cfgID);
2573:                 }
2574: 
2575:                 using var _ = ListPool<EndowItemData>.Get(out var allEndowItems);
2576:                 var reason = GetGiftReason(cfgID, isFree: isFree);
```
```text
2693:             {
2694:                 priceId = cfg.Price;
2695:             }
2696: 
2697:             if (!string.IsNullOrEmpty(priceId))
2698:             {
2699:                 GetMeta<TriggerMeta>().TriggerRechargePointCount(priceId, cfg.ID);
2700:             }
2701: 
2702:             if (extraInfo?.beGiftPlayerID > 0)
2703:             {
2704:                 // 发送邮件信息，增加赠予计数
```

## client/Assets/Scripts/CSShared/Game/Task/CommonTaskUpdater.cs
```text
287:         private void OnOneParameterDataChanged(int param, long num, bool isSet)
288:         {
289:             using var _ = ListPool<int>.Get(out var cfgIDs);
290:             cfgIDs.AddRange(TaskCfgIDs);
291: 
292:             foreach (var taskCfgID in cfgIDs)
293:             {
294:                 if (!TaskCfgIDs.Contains(taskCfgID))
295:                 {
296:                     continue;
297:                 }
298: 
299:                 if (mTaskDataProvider.GetTaskCfg(taskCfgID) is not { } taskCfg)
300:                 {
301:                     continue;
302:                 }
303: 
304:                 if (taskCfg.Parameter1 == param)
305:                 {
306:                     ModifyTaskProgress(taskCfgID, num, isSet, false);
307:                 }
308:             }
309:         }
310: 
```

## client/Assets/Scripts/CSSharedHotfix/Common/Task/TaskType.cs
```text
646: 		public const int RechargeSingleTierCount = 903;
647: 
648: 		/// <summary>
649: 		/// 购买{0}个{1}及以上价位的礼包
650: 		/// </summary>
651: 		public const int RechargeSpecificAmountCount = 901;
652: 
```

## client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityKvkTaskCondition.cs
```text
92: 
93:                 taskIds.AddRange(ids.Vals);
94: 
95:                 if (taskIds.Count == 0)
96:                 {
97:                     continue;
98:                 }
99: 
100:                 if (mTaskManagers.TryGetValue(activityId, out var taskManager))
101:                 {
102:                     taskManager?.Destroy();
103:                 }
104: 
105:                 taskManager = new TaskManager(this, EventTriggerDataProvider, CActvKvkTask.FileName);
106:                 mTaskManagers[activityId] = taskManager;
107: 
108:                 var taskType = dailyUpdate || activityData.isNew ? TaskProgressInitType.New : TaskProgressInitType.None;
109:                 taskManager.RefreshTasks(taskIds, taskType, activityId);
110: 
111:                 if (activityData.isNew)
112:                 {
```
