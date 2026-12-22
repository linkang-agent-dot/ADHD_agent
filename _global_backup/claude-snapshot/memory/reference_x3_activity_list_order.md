---
name: reference_x3_activity_list_order
description: X3 活动列表(hub)里页签的排序规则，以及「把某活动插到另一个活动旁边」的正确改法
metadata:
  node_type: memory
  type: reference
---

## 排序规则（真源）
`UIActivityData.CompareTo` —— `client/Assets/Scripts/UI/Activity/UIActvMarble.cs:53`：
1. 先比 `mUIState`（未开/进行中/已结束 分段）
2. 再比 **`ActvOnline.Priority` 降序**（数字大的靠前），字段在 **field[35]**
3. Priority 相同则比 **`CfgId`（= AO ID）升序**（号小的靠前）

## ☠ 想把 A 插到 B 右边，光设「和 B 同一个 Priority」是错的
同 Priority 内按 **AO ID 升序**排。新活动的 AO 号通常比老活动大（号段是往后开的），
所以设成同值会**掉到那一组的最后**，而不是紧跟 B。

**正确改法 = 让目标活动单独占一个 Priority 档，并把 B 同级的其他活动让开**：
2026-09-02 周年实操（把周年珍宝集市排到周年福箱右边）：
| AO | 活动 | 原 | 新 |
|---|---|---|---|
| 101346/101347 | 周年珍宝集市 | 992 | **998** |
| 101033/101035 | 周年扭蛋机 | 999 | **997** |
| 101037/101038 | 限时抢购 | 999 | **997** |
原本福箱(101031/032)、扭蛋机(101033/035)、抢购(101037/038) 同为 999，靠 AO 号让福箱排最前；
珍宝集市 AO 号 101346 最大 ⇒ 设 999 会排到抢购后面。所以给它 998 单占一档，
再把同级的扭蛋机/抢购降到 997，才真正紧贴福箱。

**How to apply:**
1. 先把该 hub 全部活动按 `Priority DESC, AO_ID ASC` 排出来看现状：
   `awk -F'\t' 'NR>6 && $39=="<hub>" && $36!=""{print $36"\t"$1"\t"$3}' tsv/ActvOnline__ActvOnline.tsv | sort -k1,1nr -k2,2n`
   （$36=Priority、$39=GroupId、$1=AO、$3=活动名）
2. 找一个**空着的 Priority 值**给目标活动；空档不够就把挡路的同级活动整组降一档。
3. **改完必须重新排一遍验收**，别只看单个数字——同级 AO 号顺序会反咬。
4. 副作用（被让开的活动掉了几位）要在 MR 里写明，那是产品可见的变化。


## ☠ 改了 GroupId 但旧实例挂在旧分组（2026-09-22）

页签/分组归属走 `RealGroupID = 实例groupID != 0 ? 实例groupID : 配置GroupId`，**实例上固化的赢**。改了 `ActvOnline.GroupId` 对已开实例无效，得 remove 重开。实例+判据+修法见 [[reference_x3_local_server_truth]]。

---

## ☠ 2026-09-22：活动「从节日入口里消失」＝ ServerActivity 实例把 GroupId **快照**了，改组号不会自动搬家

**症状**：海底探秘入口(ActvGroup 167)里只有累充+通行证，**挖孔主玩法没页签**；配置查下来 4 条 ActvOnline 的 `GroupId` 全是 167、IsOn=1，服务端日志也证明活动是活的 —— 光看配置永远看不出问题。

**根因**：`server/GameServer/Modules/ActivityMgr.cs:1206` 建服务器活动时
`var groupID = CActvOnline.I(cfgId).GroupId;` → 写进 `ServerActivityBasicData.groupID` **持久化**；
客户端 `ActivityEx.cs:52` `RealGroupID => groupID != 0 ? groupID : cfg.GroupId` —— **实例值优先于配置值**。
⇒ 在「组号还是旧号」的时刻部署过的活动，后来配置改了组号（本次＝zhangli subtree 合并把 **ActvGroup 151→167**），
老实例仍带 151，被分到别的组（151 现在是「英雄觉醒」），于是从本节日入口里凭空消失。
玩家活动(累充/BP)没有 ServerActivity 实体、`groupID=0` ⇒ 回落配置值，所以**只有服务器活动(SingleServerActivityTypes)会中招**。

**一分钟判据（跑在运行中的 Unity Editor 里，read-only）**——UnityMCP `execute_code`：
```csharp
var meta = Logic.G.Player.GetMeta<Logic.ActivityMeta>();
foreach (var info in meta.EnumerateActivityInfos()) {
  var cfg = meta.GetActivityCfg(info.activityId); if (cfg == null) continue;
  // realGroup != cfgGroup 就是它
  Debug.Log(cfg.ID + " realGroup=" + info.RealGroupID + " cfgGroup=" + cfg.GroupId
    + " show=" + meta.CheckActivityShowInMainPanel(info.activityId));
}
```
`show=False` 另有含义（旁挂/数据源型活动本就不出页签，如每日豪礼 103906），别跟本坑混。

**修法＝下掉重开**（本地服 3080 实操，`KB\方法论\tools\x3_gm.py --sid <服号>`）：
```
!gm @<uid> GMPrintServerActivityByCfgId <cfgId>          # 先看几个实例
!gm @<uid> GMRemoveServerActivityByCfgId <cfgId>         # 服务器级走 ActivityMgr 统一下掉
!gm @<uid> GMAddServerActivityByCfgId <cfgId> <分钟>     # TC=0 的活动必须手传时长，不传会报 TimeController not set
```
⚠️ **重开＝新 activityId ⇒ 玩家在该活动上的进度清零**（挖孔回到第 1 关；背包道具不受影响）。
⚠️ 重复实例会被 `GMAddServerActivityByCfgId` 的同海域查重挡掉，先 Remove 再 Add。
⚠️ **GM 重开不会带上 ActvGroupSchedule 的子活动**（本次 103906 每日豪礼没跟着重建，还留了 2 个带旧组号的孤儿实例）。

**推论（线上同样要做）**：凡是在改组号**之前**就部署过该活动的服，光改配置+导表不够，**必须重新部署那条活动**才会归位。
同族：[[reference_x3_actvgroupschedule_binding]] · [[reference_x3_gdconfig_truth]](151→167 出处) · [[reference_x3_local_server_truth]]

## ☠ 2026-10-20：同一排页签里「节日组活动」和「无组常驻活动」混在一起 ⇒ 是分组坏了，不是排序坏了
- 案例：万圣巡航(组172) 页签行里出现 疾驰长夜104426(P9890,无组) + 登录好礼102247(P994,无组)，夹在 航海之路999/拼图995/集市992 之间；左右顺序严格按 Priority 降序 ⇒ 排序没错。
- 过滤真源 `UIActvMainPanel.CheckGroupContinue`：组入口(filterGroup=true)只收 `RealGroupID==本组`；通用活动入口只收 `CActvGroup.I(RealGroupID)==null` 的。⇒ 两类混排只有两种可能：①在组入口里：无组活动的**实例 groupID**被写成了 172（服务器活动建时快照配置 GroupId，有 relationActivity 时继承其组 `ActivityMgr.cs:1399-1423`；玩家活动继承 serverActivity/relationActivity 的组 `ActivityMeta.cs:2528-2537`）；②在通用入口里：172 组活动掉出了自己的组（实例组号是不存在的组 / 客户端没有 ActvGroup 172 行）。
- 先问「从哪个入口点进去的」+ 服号/玩家ID/设备IP，再 feval 读各页签 `RealGroupID` vs `cfg.GroupId`（判据片段见上一节）。iGame 单列表可用 `/ark/activity/list`（鉴权同 `KB\方法论\tools\x3_merge_ticket_audit.py`）查某 cfg 有没有单；长夜/登录好礼无单=TimeCycle 起的。
- ✅ 10-20 本地服 3080 结论：**不是合服**。按 `db_merger_server.py` 真实做法造合服（源服 3090 副本原样带 groupID + 双方标 isMergerServerActivity + 玩家 lastBeMerge*）后，万圣巡航面板=只有 172 组、酒馆活动面板=无 172 活动，正常。把客户端内存里 172 实例组号改成客户端查不到的号 ⇒ 万圣巡航活动掉进「酒馆活动」通用面板，与长夜/登录好礼按 Priority 混排，截图与超哥一致（**超哥截图是通用入口**，页签样式=酒馆活动）。
- 最可能根因：客户端配置里没有 ActvGroup 172（client ProtoGen `ActvGroup.bytes` 10-14 18:57 `ee622bddbce` 才有 172；服务端同期起建的实例 groupID=172）⇒ 没拿到 10-14 后资源的客户端都这样，非代码 BUG。定性判据：设备 feval `GameCommon.Cfg.CActvGroup.I(172) == null`。
- ✅ 10-20 定性（Datain+git）：超哥(2105947@2370) 10-19 起登录全是 **WebGL 网页版**（ods_user_login app_version='0.10'；client log 带 web_build、res_version=-1、deviceId=n/a、路径 x3-webgl）。线上网页包=「20261019 源码」，`origin/X3NEW-webgl-gold-20261020`（Yuanchao Yao 切，merge-base 与 master=10-13 `14556c77b7c`）的 `ActvGroup.bytes` 是 10-10 旧版、无 172（LFS 实体 12491B，无 `Monopoly_halloween`），比 webgl-master 落后 ~58 张表 ⇒ **所有网页版玩家**的万圣巡航活动都掉进酒馆活动。修法=网页包同步配置重出，不是代码。
- 查某玩家用什么端/DLC：`v1090.ods_pb_client_application_log` 按 user_id(字符串) 分 event_name 看 app_version/res_version/web_build（TRINO_HF）；`ods_user_login` 看最近登录 app_version，'0.10'=网页版，0.10.4xxx 安卓/0.10.3xxx iOS。查分支上某表有没有某行：`git show <br>:<bytes> | git lfs smudge` 再搜 DK 串（bytes 是 LFS 指针，直接 show 只有 130B）。
- 造数复用：脚本思路=备份全 ServerActivity → 非 global 全标 isMergerServerActivity → 目标 cfg 复制 `_id+100000, serverId=源服` → 玩家 basic 加 lastBeMergeServerID/Time；还原=删插入+unset 标记+unset 玩家字段（停服下做）。客户端读页签：反射 `UIActvMainPanel.mActivityDatas`（`UI.WndMgr` 在 Framework 程序集，`UI.UIHelper.GetUIActvMainPanelData(aid,true)` 开组面板）。
