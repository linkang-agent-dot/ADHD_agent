# X3 纪念卡并行检索使用了不存在的仓库根路径

- 日期：2026-08-11
- 任务：纪念卡客户端与服务端数据链预研
- 现象：并行检索中使用了不存在的 `C:\x3-project\proto` 与 `client\Assets\Scripts\GameCommon`，`rg` 返回 exit 1，并使同组其它输出未正常交付。
- 根因：按常见仓库布局猜测路径，未先用 `rg --files` / 顶层目录验证 X3 实际布局；又把可能失败的搜索放进同一 Promise 组。
- 处理：后续先按文件名定位 `MemorialCardMeta.cs`、proto 与配置生成目录，再对真实路径逐项读取；允许无命中的 `rg` 单独执行。
- 状态：open

- 再犯 2026-08-12：搜索CDialogue时同时传入实际Scripts目录和不存在的Assets\Scripts\GameCommon，rg输出了有效命中但整体exit1。

- 再犯 2026-08-13：纪念卡剩余引用检索同时传入 client/Assets/Scripts/UI/Dialogue，但该目录不存在，导致 rg 在给出有效结果后仍 exit 1

- 再犯 2026-08-18：收窄检索时仍凭目录名猜测 client/Assets/Scripts/GameCommon 与 Scripts/TFW，两个路径均不存在。

- 再犯 2026-08-28：rg 同时搜索了不存在的 C:\\x3-project\\client\\Assets\\Scripts\\UI\\UIHelper.Mecha.cs，导致命令 exit1
