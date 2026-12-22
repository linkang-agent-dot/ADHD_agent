# PowerShell 逐文件 C# 上下文扫描超时

- 日期：2026-08-06
- 任务：巡检 X3 非航海之路的累计权重反向遍历问题
- 现象：对 client/server 全量 `.cs` 逐文件 `Get-Content` 并逐行构造上下文，30 秒内未完成，被工具超时终止。
- 根因：PowerShell 对数千文件逐行解释执行开销过大，没有先用高性能文本索引缩小候选集。
- 处理：改为 `rg` 两阶段筛选：先定位含反向遍历的文件，再在候选文件中核对权重/随机上下文。
- 状态：open；大仓静态扫描默认先 `rg` 限定候选，避免 PowerShell 全仓逐行循环。

- 再犯 2026-09-01：定向搜索后直接Get-Content一个并不存在的ActivityMeta.API.cs

- 再犯 2026-11-09：Get-Content client/AGENTS.md及def/defs.py路径不存在

- 再犯 2026-11-09：rg Task文件清单混入不存在server/GameCommon而产生os error2，client候选成功返回

- 再犯 2026-11-11：已列server/Tools启动脚本后仍读取不存在start_gs.py，Get-Content报路径不存在。

- 再犯 2026-11-13：Get-Content对不存在的UI/Actv/UIBtnGift.cs报错

- 再犯 2026-11-16：validate_lastz断言帮手集合仅3个失败，源表实际还有第4条241633

- 再犯 2026-11-17：已知远端目录有continuous_recharge.csv，但本地未下载就Get-Content导致文件不存在。

- 再犯 2026-11-20：NovaDistortionCounter源码文件名带命名空间的猜测路径不存在，Get-Content失败
