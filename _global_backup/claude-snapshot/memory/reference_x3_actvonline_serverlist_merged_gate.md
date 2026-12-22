---
name: reference_x3_actvonline_serverlist_merged_gate
description: X3 ActvOnline 圈服(OpenServerList/CloseServerList)含已合并服→导表 PostProcessData 直接 abort 整个导表;圈服快照必须排除 Server.MergedServers。做"圈服绕行"活动配置前必读
metadata:
  node_type: memory
  type: reference
  originSessionId: 5bcaa8dc-9303-4a6f-9fad-2d5ac7365882
  modified: 2026-07-24T08:22:40.648Z
---

# X3 圈服绕行的隐形雷:OpenServerList/CloseServerList 含已合并服 → 导表整体 abort

2026-07-24 士兵装备活动服龄门(zouhanling/soldier-equip-gate-60d, ActvOnline 105701-06)验证实测。

## 现象
ActvOnline 的 `OpenServerList` / `CloseServerList` 里只要含**一个已被合服的服务器 id**,本地/Jenkins 导表都会在极早期抛:
```
Exception: ActvOnline配置错误：包含已经被合并的服务器 {105701:[1000,1010,...], ...}
```
→ **整个导表 abort,一个 bytes 产物都不生成**(ActvOnline.bytes / i18n bytes / 所有表都没了)。不是只跳过这张表。

## 根因(代码锚点)
`Tools/table_exporter/PostProcessData.py` `deal_actv_online_data()`:
- line 1677: `mergedServers = Utils.getTableRowDataByPrimaryKey("Server","MergedServers").MergedServers` —— 已合并服名单来自 **gdconfig 的 `tsv/Server__Server.tsv`**(入库表),所以**本地和 Jenkins/jolt 读同一份 → 会同样失败**,不是本地环境误报。
- line 1743-1749: `serverIds = item.OpenServerList + item.CloseServerList` **两个列表都查**,任一元素命中 mergedServersSet 就记进 `includeInvalidServerIds`。
- line 1901-1902: 收尾若非空 → `raise`。
- 校验发生在 `process_data()` 早期(ExportTable line 90),**在序列化/生成 bytes 之前**,所以连累后面所有产物。

## 关键点
- **jenkins_tsv_schema_gate / i18n_check PASS ≠ 能导表**。schema gate 是轻量列结构检查,**不跑 PostProcessData 的语义校验**。圈服含已合并服这类错只有完整 ExportTable(robot/jolt 跑的那套)才抓得到。验"导表产物"必须真跑 ExportTable,不能只看静态门。
- **"圈死存量服"用机械区间(如 1000~2570 步10 + 9998)取快照极易踩雷**:老服区段里通常已有一批被合服,机械区间会把死服号也圈进去。正确做法=从**当前存活服**列表取,或对机械快照**扣掉 Server.MergedServers**。本案 159 服快照里就有 43 个已合并服(1000~1520 段)。
- **CloseServerList 含已合并服也报错**(哪怕排除死服在业务上无害,工具照样拒)。
- **"塞一格上百 ID"本身不截断**:工具逐个读了全部 159 个才挑出 43 个非法的;剔掉 43 后重导,ActvOnline.bytes 反序列化出 116 个 int 完整无损(首尾/中段抽查全对)。所以大数组塞一格是安全的,雷只在"含已合并服"这个内容语义上。

## 验证手法(本地导表产物验证通用姿势,不依赖 Unity)
1. `git worktree add --detach <wt> origin/<分支>` 建只读沙箱。
2. `python scripts/sync_xlsx_tsv.py --from-tsv --all`(重建 xlsx 视图,~1min,否则 ExportTable 的 verify_xlsx_tsv orphan abort)。
3. `cd Tools/table_exporter && python ExportTable.py` —— 报错即在此暴露;成功则产物在 `<wt>/temp_dev/ProtoGen/*.bytes` + pb2 在 `<wt>/temp_dev/python_pb/`。
4. 解 bytes: `sys.path.insert(0,"temp_dev/python_pb"); import ActvOnline_pb2; m=ActvOnline_pb2.CActvOnline(); m.ParseFromString(open(".../ActvOnline.bytes","rb").read())`。顶层 `m.Configs` 是 **map<int,CActvOnlineCfg>**(382 项),`m.Configs[105704].OpenServerList/CloseServerList/RequireFunction` 直接读。python protobuf 读 packed/unpacked 都行,数组计数不受 GenProto packed 坑影响。
5. i18n bytes(`temp_dev/ProtoGen/i18n/{cn,en,kr,ru,...}.bytes`):key 是**原文串非哈希**,条目结构 `0x0a<len>key 0x12<vlen>value`;合并键组 `A|B` 会被 gen_i18n 拆成独立条目(gen_i18n.py:143),所以克隆活动补的新键在 bytes 里是独立条目=不裸奔。
- `FunctionType.cs` 由 `PostProcessData` 早期的 `GenNumericCode.gen_function_type` 生成(写 Tools/table_exporter/cwd),**即使 ActvOnline 后续 abort 它也已落地**,可直接 grep 验枚举(`SoldierEquipActvGate = 8004`);出现两次=完整枚举+服务器使用子集两个块,非冲突。

## 相关
[[reference_x3_tsv_export_migration]] [[reference_x3_config]] [[reference_x3_actvtype_enum]] [[reference_x3_unity_mcp]]

## ★同一个雷的第二个入口：**iGame 提单的服列表**也会含已合并死服（2026-09-09 周年庆实证）
上面讲的是 `ActvOnline.OpenServerList/CloseServerList` 含死服 → **导表 abort**（有硬闸，跑不过去）。
但**iGame 提单时填的 `servers`没有任何闸**，含死服照样提交成功、静默生效。

**实证**：周年庆 W1 在 iGame 上有两套服列表——A 组 96 服（13 张单用）、B 组 121 服（3 张跨服单用：酒馆 `14731`/福箱 `14720`/许愿池 `14727`）。
B 组比 A 组多的 **25 个服全部 `MergeTo` 非空**，合服时间 08-03/08-10/08-20，**比 09-04 提单早了 15~32 天**。
成因＝先用旧快照提了 B 组、后来补提干净的 A 组，**B 组三张没撤，status 仍 7 生效** ⇒ 同一跨服活动挂了两个跨服组。

### 判据（提单前必跑，别信历史单里的服列表）
```python
# 在 gdconfig worktree 里
import csv,io
srv={r[0]:r for r in csv.reader(io.open('tsv/Server__Server.tsv',encoding='utf-8'),delimiter='\t') if r and r[0].isdigit()}
merged={k:v[2] for k,v in srv.items() if (v[2] or '').strip()}   # col2=MergeTo，非空=已合并
deploy=open('要提单的服列表.txt').read().strip().split(',')
print('死服:',[(s,'->'+merged[s]) for s in deploy if s in merged])
print('不在Server表:',[s for s in deploy if s not in srv])
```
- `Server__Server.tsv` 列：`0=ID / 1=ServerName / 2=MergeTo / 3=OpenTime / 7=合服时间`。
- **历史单里的服列表可能是几个月前的快照**，直接照抄就会把活动部到早已不存在的服上。
- 从 iGame 拿现役服列表：`activity/config_list/getList` 里挑一张**最近的、服数最多且经比对无死服**的单，或走 `serverMgr` 模块查（⚠️ `serverMgr/serverList/getServerList`=`/ark/flow/servers` 只返回导量流程相关的 85 服，**不是全量服**，别拿它当全集）。

### 🪤 再补两条（2026-09-10 提单前复核时踩到）
- **`Server__Server.tsv` 的合服名单会滞后于实际合服**：09-10 明知当天要合服，拉最新 `origin/dev_festival` 的 Server 表
  仍是「190 服 / 68 已合并」，与前一天**逐字相同** ⇒ 配置仓这份是"已落配置的合服"，不等于"今天的实际状态"。
  ⇒ **提单当天要确认合服执行没有**，别以为 Server 表没变就等于没合。
- **iGame `serverMgr/serverMerge/getMergeRecord` 只返回在途/待审的合服记录**，已完成的查不到（09-10 实测 total=0）。
  想知道"现在到底哪些服活着"，更实用的旁证＝看 `activity/config_list/getList` 里**最近几天别人提的单用了哪些服**
  （09-10 实测已有 `2640/2650/2680/2690` 在开活动 ⇒ 服号已开到 2690，任何"上限到 XXXX"的口径都要按当下重新确认）。

### 🔴 2026-09-18 实际发生的一次：`1400` + `1570` → `1620`（周年庆 S96 名单已污染）
判据链见 [[reference_ai_to_sql]]「合服唯一硬判据」段（09-17→09-18 玩家 join：`1400→1620` 36 人 / `1570→1620` 33 人，
迁入首登 `10:28:33`，1620 DAU 101→167）。
- **`Server__Server.tsv` 当天查 1400/1570/1620 的 `MergeTo` 全是空** —— 第三次印证配置表滞后，
  ⇒ 上面那段"提单前必跑"的 python 判据**只能筛出往期死服，筛不出当天刚合的**，必须再叠一次玩家 join。
- 污染面：周年庆所有单用的 `S96` 服列表里**同时含 1400 和 1570**（是 09-04 的快照）
  ⇒ W3 已提的 8 张（`14832`~`14839`）+ W2 全部在售单都带这 2 个死服号。
  **危害是"空转"不是"玩家进不去"**：目标服 1620 也在名单里，迁入玩家照常参与；死服号只是没人的成员。
- 干净名单 = **94 服**（S96 剔 1400/1570，⚠️合服目标 1620 在 `GRAY10` 灰度组里，别一起剔掉）：
```
1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630
```
- 另查实：**没有任何 `ActvOnline` 行在 `Open/CloseServerList` 里硬圈 1400/1570（0 命中）** ⇒ 导表那道硬闸没被触发，本次雷只在 iGame 提单侧。
- 跨服活动侧的连带：W3 批里 `101032`(福箱池2, `CrossServerRank=1`/`RankID=2012`/榜100名/`RankCondition=2500`) 与
  `105015`(许愿池, `ActvType=50` 在 `CrossServerActivityTypes` 白名单) 由 Center 建**单一** 跨服实例
  (`CenterServer/Module/CrossActivityMgr.Ark.cs:131-171` 把整组吃成 `arkServerIds`)，
  且**跨服活动完全跳过 ServerMergeShield**（`GameServer/Modules/ActivityMgr.cs:255`）
  ⇒ 迁入玩家经 1620 进同一个跨服池竞争，死服号只是给这个榜挂了永远空的成员。见 [[reference_x3_server_merge_shield]]。
- 撤单口径：`status=2 待审核` 走 `activity/operation/recall`（**单 id、要循环**）；`status=5/7` 才用 `cancel`（可批量+reason）。
