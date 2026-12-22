# 同窗Ark方案v2：受管异步job与Center精确清理（未执行）

root关心：顶层await编译失败后，如何不阻塞Center主线程继续正式RPC，并能按journal精准清理本轮跨服实体。旧报告中的顶层await脚本已被本轮实机编译CS0103推翻；没有发出请求/ACK。以下替代仅为源码核实方案，未连接服务或执行。

## 异步事实与改法

- TelnetModule.ExecuteScriptAsync.cs:353–379把原始code传ContinueWith，RunFromAsync后取ReturnValue.ToString；未把返回的Task再await。实机回执确认外层await在本版本解析失败，不能把“Roslyn一般支持”当本机支持；源码未设置特殊async包装。具体编译器解析原因本轮未独立构造探针，不扩称已证明。
- 去掉外层await可让async lambda启动，但建议放入现役AsyncJobModule.RunJobAsync<string>(Func<Task<string>>,desc)。AsyncJobModule.cs:82–92用Task.Factory.StartNew(...mMainThreadScheduler).Unwrap()，OnTaskAdded在406–409将TaskJobHolder保存在mJobs，所以内层await可挂起让主线程处理自身RPC，再沿主线程调度续体；不要Task.Run切线程改活动，也不要Result/GetAwaiter().GetResult同步等回包。
- 默认CancellationToken=default；Telnet断开只移除clientCtx/Dispose loader和semaphore（TelnetModule.cs296–304），没有取消AsyncJobModule job的代码。关闭连接不会主动取消该已受管任务，但进程重启/停服不保续跑，也未实际断线验证；完成只认journal和实体读回。
- REPL返回Task对象字符串仅表示脚本已返回，绝不等于部署完成。v2每请求/ACK落journal，catch落error，末尾finished记录count和收据；finished本身也不能替代5个成功ACK，因遇到第一个失败会break。

root现有文件的窗口已更新为start1794541870000/end1794601823904。起点按root提供Center/Game原有时钟差选两端min(now)-60s，不修改服务器时间；比对绝对窗口相等，不据此宣称跨UTC或跨时钟业务验收。下面v2从该真实command-file改外包装，**仍未编译/执行**：

```csharp
ModuleHelper.GetModule<AsyncJobModule>().RunJobAsync<string>((Func<Task<string>>)(async () => { try { if (Config.ServerID != 65 || Config.NodeID != 65 || !(Config.EnvName == Config.EnvDefine.LOCAL || Config.EnvName == Config.EnvDefine.DEV)) throw new InvalidOperationException("Expected local/dev Center65"); const long start = 1794541870000L; const long end = 1794601823904L; if (start > GameTime.Time || end <= start || end <= GameTime.Time) throw new InvalidOperationException("Invalid/expired fixed window"); var sender = ModuleHelper.GetModule<MessageSender>(); var receipts = new List<object>(); foreach (var cfgId in new[] { 10072106, 10072107, 10072108, 10072109, 10072111 }) { var cfg = GameCommon.Cfg.CActvOnline.I(cfgId); if (cfg == null) throw new InvalidOperationException("Missing cfg " + cfgId); var arkId = GameCommon.IdGenerater.Instance.GenerateId(); var data = new Play.Model.DeployActivityItemData { id = arkId, activityConfigId = cfgId.ToString(), startTime = start, endTime = end, servers = new List<List<string>> { new List<string> { "3080" } } }; var req = new cspb.DeployArkActivityReq { activityData = Newtonsoft.Json.JsonConvert.SerializeObject(data) }; var cross = GameCommon.Const.ActivityConst.CrossServerActivityTypes.Contains(cfg.ActvType) || cfg.CrossServerRank; var destination = cross ? Config.ServerID : 3080; System.IO.File.AppendAllText("E:/X3FishingReopen_20261113_100206/ark-deploy-journal.jsonl", Newtonsoft.Json.JsonConvert.SerializeObject(new {stage="request",cfgId,arkId,destination,start,end})+Environment.NewLine); var ack = await sender.CallServiceMsgAsync<cspb.DeployArkActivityAck>(destination, req, 0, 30); receipts.Add(new { cfgId, arkId, destination, start, end, ack }); System.IO.File.AppendAllText("E:/X3FishingReopen_20261113_100206/ark-deploy-journal.jsonl", Newtonsoft.Json.JsonConvert.SerializeObject(new {stage="ack",cfgId,arkId,destination,start,end,ack})+Environment.NewLine); if (ack == null || ack.errCode != GameCommon.ErrCodeCommon.ErrCodeSuccess || ack.arkActivityDatas.Count == 0 || ack.arkActivityDatas.Any(x => x.deploy != "success")) break; } System.IO.File.AppendAllText("E:/X3FishingReopen_20261113_100206/ark-deploy-journal.jsonl", Newtonsoft.Json.JsonConvert.SerializeObject(new {stage="finished",count=receipts.Count,receipts})+Environment.NewLine); return Newtonsoft.Json.JsonConvert.SerializeObject(receipts); } catch (Exception ex) { System.IO.File.AppendAllText("E:/X3FishingReopen_20261113_100206/ark-deploy-journal.jsonl", Newtonsoft.Json.JsonConvert.SerializeObject(new {stage="error",error=ex.ToString()})+Environment.NewLine); throw; } }), "FishingArkBatchQA32660")
```

仍用上一报告正式telnet_eval/env包装，command-file应保存成单行UTF8；这里是报告中的方案，不写入任何源码文件。开始前root须确认前一次仅编译失败、journal无request；若后来已有request则先按journal读回，不能盲目重跑新ArkID。

## Center cleanup确切API与路由限制

**DeleteActivityAsync不是public**：CrossActivityMgr.cs:676签名`private async ValueTask DeleteActivityAsync(long removeId, bool realRemove = true, bool notify = false)`。

公开API是同文件671：`public void DeleteActivity(long removeID)`，内部`_ = DeleteActivityAsync(removeID, notify: true)`。对本轮Fishing类型：先从mServerActivities移除，摘mCid2Ids，再OnActivityTimeEnd/SetDeleted；notify发DeleteGlobalActivitiesNtf，realRemove默认true调用ClearDataEntity/EntityModule.DelEntity。API非阻塞void，无成功ACK，必须读回。

注册GMForceRemoveGlobalActivity在Ark.cs332，内部确实await私有DeleteActivityAsync(...notify:true)；但**不建议直接从!gm使用它**：CenterTelnetGMRouter.cs38仍调用IGMModule.HandleGMServerCmdAsync，GMModule.cs169–192对类名不是Service的命令按首个ID走entity路由；CrossActivityModule属于Module，存在误路由。前条消息中的直接!gm建议已撤回，不能当可执行已验路径。

最小公开删除方案：在Center REPL只取journal中destination=65、对应成功ACK的activityId；再核CfgId/ArkActivityId/StartTime/EndTime与本轮journal完全相等，调用`ModuleHelper.GetModule<Center.CrossActivityModule>().DeleteActivity(<本轮Center实体ID>)`。**不是拿ArkID当实体ID，不按cfg批量清理**。请求超时但可能已创建时，先用request ArkID/日志恢复ID，不能直接假定无活动。

调用前后各用`GetServerActivity(id)`核存在→null，并核Game3080中该arkID镜像退掉/客户端结束通知。先删Center权威实体再清理Game残留，防止Center重新下推；Game只按root已验证的精确ID GM清本轮journal中单服实体或残留镜像。无需反射私有DeleteActivityAsync或直接删数据库。

只删跨服主10072106的Center journal实体；四配套若由当前分流走single3080，应由Game精确清理，不能为方便扫Center/Games所有同cfg。

## 当前证据边界

已亲读失败回执/实际command-file及上述源码；尚未在服务端编译v2、未发请求、未验证job断线续体或任何部署/清理效果。root有唯一服务操作权，执行后应将5成功ACK、实际同窗口实体与cleanup journal全部持久化。
