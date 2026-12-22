# 合集网络协议升级与登录影响

发布负责人需要确认：协议从2670升到2671后，旧客户端是否还能登录，以及客户端与服务端如何配套发布。

**结论：有明确的条件拒登，不能写成“未升协议版本”，也不能写成“升版本必然拒登”。** 主代理官方生成回执 `dev_protocol_regeneration.json` / `master_protocol_regeneration.json` 显示，本合集 `MESSAGE_VERSION` 为2671、`MESSAGE_FILE_MD5` 为`9949029301858F5C0AB4D34FA560D82E`；只改MESSAGE两项，保各目标TABLE/MIN，并已官方compare零差异、幂等。本子任务读取了回执，未重复生成。

2026-11-12静态核实，固定dev `cfa0eaae67c9b7629a3357da9498cfcfff724062` 与master `c7ea55679ef42e4babd00f97695219899432ed84` 的下列登录逻辑一致：

|链路证据|实际行为|
|---|---|
|`client/Assets/Scripts/Entity/ClientBoot.cs`，`CreateLoginReq`（约68–70行）|客户端用`VersionControl.MESSAGE_VERSION`填`req.cInfo.msgVer`，并单独上报script/table版本。|
|`server/GameServer/Entity/ServerBoot.cs`，`CheckClientVersion`（约464–488行）|仅当`IS_PUBLIC_VERSION && ENABLE_CHECK_MSG_VERSION && req.cInfo.msgVer != MESSAGE_VERSION`时，返回`ErrCodeVersionNotMatchErr`。比较的是数字版本相等，非MD5。|
|同文件`OnLoginReq`（约130–137行）|版本检查失败即回`LoginAck.errCode`并return，在后续玩家加载/登录之前结束。不是TCP连接建立时就断线。|
|`server/ServerCommon/ServerSwitch.cs`（约16–26、42行）|`IS_PUBLIC_VERSION`取运行时覆盖值或`Config.IsPublicVersion`；`ENABLE_CHECK_MSG_VERSION`源码默认`false`。`ChangeServerSwitch`（约275行）支持反射修改bool开关，源码默认值不能代表线上当前值。|
|`client/Assets/Scripts/Entity/ClientBoot.cs`，`OnLoginAckMsg`（约346–352行）|收到版本错误后弹`Text_Update_Tips`，确认回调为`PlatformUtil.RestartGame`，并`ReconnectedManager.Destroy()`；登录失败分支随后return。错误定义见`CSShared/Common/ErrCode/ErrCode.Login.cs`：1001013。|

因此：**公开版本且消息版本检查开启时，旧2670客户端→新2671服务端会明确拒登；新2671客户端→旧2670服务端也会拒登。** 任一开关不成立，本检查不因这一个版本差异拒登；这不保证能通过其他登录门槛或业务兼容。MIN_SCRIPT仍有独立下限检查，客户端热更patch也有独立检查，不能用“没改MIN/TABLE”推导无升级影响。

发布说明建议写：

> 本合集按官方生成器将网络协议2670升级至2671，更新MESSAGE_FILE_MD5，保留目标分支MIN_SCRIPT/TABLE版本。客户端代码/协议与服务端需配套发布；公开版本开启ENABLE_CHECK_MSG_VERSION时，双方msgVer必须完全一致，跨版本客户端会收到更新提示。发布前需核当前开关和客户端更新分流，避免客户端/服务端混合版本窗口。

**未核项与实际操作注意：** 本轮未连接线上、未查实际开关、未打包/登录实测；线上是否正在拒旧版登录为未核。发布前只读确认目标服`IS_PUBLIC_VERSION`与`ENABLE_CHECK_MSG_VERSION`当前值，并确认2671客户端代码/资源更新可用；若开启严格检查，按维护/分流计划切换，不能只升任一端。不要为绕过更新自行关闭开关。仅改协议版本不会自动证明当前旧客户端业务兼容；!5327还改持久DataModel/非Hotfix协议与配置类，完整部署影响仍见`code_intent/REPORT.md`。

复核：`git -C C:\x3-project show <固定tip>:server/GameServer/Entity/ServerBoot.cs`，定位`CheckClientVersion`；同法读取`server/ServerCommon/ServerSwitch.cs`与`client/Assets/Scripts/Entity/ClientBoot.cs`。以上是源码静态结论，未占用Unity、未造测试数据、未修改项目。
