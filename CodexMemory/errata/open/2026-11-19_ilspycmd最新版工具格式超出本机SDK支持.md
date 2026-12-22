# ilspycmd最新版工具格式超出本机SDK支持

- 日期：2026-11-19
- 现象：dotnet tool install ilspycmd最新版本返回工具设置文件格式版本过高，未安装
- 根因：未先对照本机SDK和NuGet工具目标框架，latest已升级工具格式
- 处理：核dotnet --list-sdks与官方NuGet旧版目标框架，固定兼容版本到D目录，不改全局SDK
- 状态：已修正
