# AWM 真机诊断：当前卡点

> 后续已按 leader 21:28 指令换用 Infinix 跑通预览，最新结论看 [Infinix 重试报告](Infinix_重试_20261117/README.md)。以下保留三星网络阻塞历史，不代表目前仍完全未进入预览。

尚未进入行军皮肤预览，不能判断底部缺哪层，也不能判定仅 Editor 异常。未改产品、未发 GM、未占共享 Unity。

## 已跑通

AWM 身份 oauth.1957/developer；独立工作区 x3-codex-march-fx-01a1e214。借用三星 SM-F946U1（RFCW70RHYGA，Android 14，截图 904×2316）。复用手册已验证任务 20261117-114326-f79402 的 APK 和六个热更 DLL，未自行编译候选，未叠未发布 prefab/配置；输入来源与哈希见 JSON。

第一次运行 20261117-125053-3afb25：装包成功，六 DLL 手机端 SHA 一致，env=beta，server=330，测试号 16809，OnLoginAckMsg=0，DLC main/ondemand=4783。随后参考 shell 的 `$srv）` 中文相邻变量在 set -u 下报 `srv�: unbound variable`，是脚本收尾失败；任务自动卸包。已对变量统一加花括号修正，无游戏产品改动。该次截图是登录后的引导画面，不能当套装预览证据。

第二次运行 20261117-125344-ced6a4：装包与 DLL 哈希均通过，但网络预检三次未收全 DLC 清单，原样输出：

`网络预检不过（200 16384，Wi-Fi tap4fun-guest）：环境问题，不判 MR`

`exit code 6 after 2m24.586s`

同一清单前次正常为 HTTP 200、452470 字节，本次仅 16384 字节；对应手册中 tap4fun-guest 大文件截在前16KB的已知故障。未绕过网络预检，未把这种状态当皮肤资源缺失。

## 下一步所需条件

手机须能完整下载 CDN DLC 清单；网络恢复或管理员提供可用测试网络后再借机。届时先读实际 UID/SID 和引导状态，再按真实配置给予测试皮肤并打开套装预览、UISkinPreview、船只套装页、航迹页和大地图行军，取底部特写与连续录屏。

早上三个关闭节点的假设已被同材质启用粒子对照降级，仍以父目录 README 为准。当前没有底部特效的新像素证据，不选择修法、不改 prefab。

## 释放与未覆盖

AWM 日志确认卸载本任务安装的 X3；设备 ready、job=null，见设备释放回执.json。未覆盖其他手机已有 X3；OnePlus 只读探测未改账号。

未完成：套装预览/UISkinPreview/船只个性化套装与航迹/大地图行军截图、底部特写、真机录屏与缺层结论。没有开始录屏，不存在待停止的录制会话。

原始任务产物保留在 D:/X3AWM/march-bottom-fx-20261117/。第二轮输出中 out/game.log、out/screen.png 为前轮残留，未用作本轮现场证据；本轮截图仅采用 awm-device/screen.png，运行结论采用对应任务独立日志。
