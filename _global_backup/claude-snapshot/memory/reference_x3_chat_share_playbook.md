---
name: reference-x3-chat-share-playbook
description: X3 聊天分享（ChatShareType）新增一种分享类型的完整四改点 + protogen 注释坑
metadata:
  type: reference
---

# X3 聊天分享类型新增手册（ChatShareType）

X3 早有一整套「分享到聊天」基建，**加一种新分享 = 照抄模板改 4 处，服务端零改动**。
最新两个可抄的先例：`WishCard = 16`（X-016 集卡心愿卡）、`MeteorWarMine = 17`（#30 陨石矿点）、
`HeroSkin = 18`（2026-09-15 至尊皮肤获得界面分享）。

## 四个改点（缺一个就有功能空洞）

| # | 文件 | 改什么 |
|---|------|--------|
| 1 | `client/Assets/TFWConfig/Protobuf/social.proto` | `ChatShareType` 加枚举值、加 `ChatShareXxxInfo` message、`ChatShareInfo` 加同号字段 |
| 2 | `UI/Tools/UIHelper.Chat.cs` | 加 `ShareXxxToChat(...)`：`FunctionType.Chat.IsUnlock(true)` → `CheckShareTime()` → 组 `ChatUserDefineInfo` → `WndMgr.Show<UISharePopup>`（选频道弹窗）→ `ShareNomalInfoToChatImp` |
| 3 | `UI/Chat/Content/UIShareXxxUnit.cs`（新建）+ `UIChatMessageUnit.cs` 注册 | 气泡渲染单元，实现 `IUserDefineContentUIBase`（`Refresh` + `Jump`，Show/Hide 由 `UIWidget` 给） |
| 4 | **`CSShared/Common/ProtosExtension/SocialEx.cs`** | ⚠️**最容易漏**：`ChatShareInfo` 里有 **两个** switch（`Content` 和 `Title`），管会话列表/最近消息的短文本预览；不加分支 = 聊天列表那条消息显示空白 |

**服务端零改动**：`grep ChatShareType server/` 只有 `UnionMapMarkMeta`/`UnionMembersMeta` 两处**主动构造**
分享消息，没有任何按 shareType 的分发或白名单，所以新增类型不用碰服务端（协议版本除外，见下）。

## ☠ 坑一：protogen 只吃 message 上方的**第一行**注释
`.proto` 里给 message 写多行 `//` 注释，生成的 C# 只有第一行进 `<summary>`，**第二行起原样裸贴在 class 上方**
→ 一片 `CS0116/CS1022/CS1056 意外的字符"："`。看起来像生成器坏了，其实是注释写法问题。
⇒ **message 上方只写一行**，详细说明写进消费它的 C# 类文档注释里。字段行尾注释多行无所谓。

## 改 proto 的连带影响：协议版本会自增
`ProtogenCore` 会改 `CSShared/Common/Version/VersionControl.cs` 的 `MESSAGE_FILE_MD5` + `MESSAGE_VERSION(+1)`，
以及 `TFWConfig/Protobuf/msgid.def` 加一行新 message 的 msgid。
⇒ **客户端和服务端必须一起出包**，不能只热更一边（版本校验会拦）。
⚠️ 反复跑 protogen 会**每次都 +1**（2622→2623→2624）。跑多了就 `git checkout -- VersionControl.cs` 再跑一次，
让它从基线重新算，保证「一次改动 = 一个版本号」。

### ☠ 判「版本号跟上了没」不能看 git status —— 要跑一次 protogen（2026-09-18 实撞）
改完 `.proto` 后 `VersionControl.cs` **可能压根不在改动列表里**，而 proto 改动还在 —— 这时不是「不用改」，
是版本号被冲掉了（09-16 那次 checkout 事故就把它单独还原了，见 [[workflow_x3_multiagent_worktree]]）。
`git status` 对「该改而没改」的文件天然沉默，只看它必漏。

**判据 = 直接跑一次 `ProtogenCli`，看它有没有动 `VersionControl.cs`**：`WriteMessageVersion` 只在
算出的 MD5 与文件里写的不一致时才把 `MESSAGE_VERSION` +1。跑完 `VersionControl.cs` 变了 = 原先是陈的（本次
2624→2625，MD5 `32CDBF19…`→`40906223…`）；没变 = 本来就是最新，且**不会**误加版本号，所以这个探测是安全的。

☠ **别试图手工复算 MD5 来判**（我这次就栽在这）：`WriteMessageVersion` 里 `filePaths.Sort()` 走的是
`List<string>.Sort()` = **culture-sensitive 比较**，用 Python 的 ordinal 排序复算，文件顺序不同 ⇒ 哈希必然对不上
（复算 `2DAA65EB…` vs 真值 `40906223…`，而且拿 origin 基线复算也对不上，等于这个"判据"根本没校准过）。
「拼串再哈希」的算法看着好抄，坑在排序规则，别抄。

## 不开 Unity 生成 proto
`cd server/Tools/ProtogenCli && dotnet build && dotnet run` —— 纯 .NET 跑，Editor 开着也能生成
（等价 Unity 菜单 `Framework/ProtoBuf/Generate ProtoBuf Script`）。
生成后 `Protos/*.cs` 会全量重写，但 `git diff --numstat` 里 **0-0 的那些是 CRLF 幻影**，不是真改动。

## 气泡 prefab 走「节点契约」而不是 Auto 字段
`UIChatMessageUnit` 现有的 `mGoCoordShareWishCard` 这类字段来自 `Auto_UIChatMessageUnit.cs`，那份由 Unity 的
prefab 工具**整份重生成**，手写进去会被清掉。新类型改用 runtime 取节点：
`UIHelper.GetChild(GameObject, "Root/contentTypes/coordShareXxx")`，取不到就跳过注册。
好处 = **代码可以先合、prefab 后补**，两边不互相阻塞；老包收到新类型消息只是不渲染，不会崩。
气泡单元内部节点同理用 `UIHelper.GetComponent<T>(go, path)`（`UIShareWishCardUnit` 已开此先例）。

## 关联
- 至尊皮肤分享的落地案：[[project_x3_supreme_skin_share]]
- 离线编译验证这些客户端改动：[[reference_x3_project_repo]] §「纯客户端 .cs 可以离线编译验证」
- prefab 分工：[[feedback_gui_split_code_vs_prefab]]
