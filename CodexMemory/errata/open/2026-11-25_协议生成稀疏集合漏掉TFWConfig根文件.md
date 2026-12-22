# 协议生成稀疏集合漏掉TFWConfig根文件

- 日期：2026-11-25
- 现象：只展开TFWConfig/Protobuf后读取ProtobufConfig.cs失败
- 根因：未按已读ProtogenCli.csproj展开GameConfig与ProtobufConfig依赖
- 处理：展开TFWConfig全目录及三处生成产物路径，再执行官方CLI；未碰主仓
- 状态：已修正

- 再犯 2026-12-02：df 合 dev 提交时协议门禁降级：ProtogenCli.csproj 未检出，MSB1009
