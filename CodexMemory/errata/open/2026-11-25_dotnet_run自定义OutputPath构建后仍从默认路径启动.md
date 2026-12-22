# dotnet run自定义OutputPath构建后仍从默认路径启动

- 日期：2026-11-25
- 现象：比较工具传OutputPath到D盘，编译产物存在但dotnet run尝试启动项目bin/Release程序导致Win32Exception2
- 根因：run启动路径与自定义MSBuild输出属性不同步
- 处理：改为dotnet build后显式dotnet实际DLL路径；两版本保持独立输出及obj，核文件再执行
- 状态：已修正

- 再犯 2026-11-25：dotnet run构建输出bin/compat但仍启动bin/Release/net8.0，不存在启动文件

- 再犯 2026-11-25：Config测试编译通过但dotnet run启动默认bin/config路径报Win32Exception2

- 再犯 2026-11-25：Preview夹具已构建但dotnet run按bin/Release/net8.0找不到exe
