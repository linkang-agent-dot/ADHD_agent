# X3 GameServer.Hotfix 关闭项目引用编译并不自洽

- 日期：2026-08-11
- 任务：纪念卡升级本地联调
- 现象：为绕过另一 SID 锁文件，使用 `BuildProjectReferences=false` 单编 Hotfix，出现 9 个公共生成类型缺失。
- 根因：当前工作树另有 FlashSale/Mecha 等在途生成代码，Hotfix 编译依赖同步更新的公共项目产物；旧依赖 DLL 不包含这些类型。
- 处理：不再把单编 Hotfix 当通用绕锁方案；本轮改用旧二进制起 3080 + 客户端测试态注入验证 UI 内容，完整服务端编译留到可停全部本地 SID 时执行。
- 状态：已修正

- 再犯 2026-08-21：客户端ServerID=3080，但只检查GameServer进程并把配置热重载到3090；实际3080以dotnet GameServer.dll运行，监听26080。

- 再犯 2026-09-01：首次执行 GameServer.Hotfix build -p:BuildProjectReferences=false 报缺少 GameServer obj ref DLL。
