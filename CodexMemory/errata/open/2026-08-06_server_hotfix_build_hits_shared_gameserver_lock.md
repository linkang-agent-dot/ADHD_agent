# hotfix-only 构建仍命中运行中 GameServer 主程序锁

- 日期：2026-08-06
- 任务：服务端验收航海奖励随机修复。
- 现象：`server_build.py build --hotfix-only --scope game` 还原成功，但构建依赖 `GameServer.csproj` 时复制 `GameServer.exe` 失败；文件被两个本地 GameServer 进程锁定。
- 根因：改动文件属于 CSShared 并编进 GameServer 主程序集；即使入口选 GameServer.Hotfix，项目引用仍会构建主工程，运行中进程锁住 apphost 输出。
- 处理：识别各本地服进程，按非 Hotfix 变更走目标服完整重启/停服构建，不再重复 hotfix-only 原地构建。
- 状态：open。

- 再犯 2026-09-01：读取 server\Tests\GameServer\GameServer.Tests.csproj 报文件不存在。

- 再犯 2026-10-30：直接读取server/GameServer.Hotfix/Module/RankMgr.cs不存在

- 再犯 2026-10-31：记录Game回调正常采到767帧，Bridge探测10053中断；finally成功停录，但未捕获异常导致后续build/compose未执行

- 再犯 2026-11-05：对不存在的Hotfix Server目录执行rg

- 再犯 2026-11-09：补changedItemIDs字段时前轮build已编完GameServer依赖，Hotfix却读取新版源而报字段缺失；另有缺GameEvent using和嵌套分析器失败

- 再犯 2026-11-11：rg将不存在的CSSharedHotfix/Game/DataModel混入根目录，单项报错

- 再犯 2026-11-13：rg同时传入不存在的GameServer.Hotfix/GM目录

- 再犯 2026-11-20：给rg混入不存在的CSShared/Game/Meta/ShopCardGallery目录，正确服务端搜索仍返回但带路径错误

- 再犯 2026-11-21：先手工查热更与重启记录，未及时发现仓内x3-svr-hotfix可直接对齐master镜像构建提交与线上基线，用户指出后才调用。

- 再犯 2026-11-23：ProduceReferenceAssembly=false已解决三份引用缺失，但复制引用项目apphost.exe因obj已清理而MSB3030

- 再犯 2026-11-24：诊断Hotfix MVID差异时猜server/DllLoader和HotfixModule.cs不存在
