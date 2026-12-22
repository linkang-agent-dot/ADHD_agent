# 复用旧客户端Rsp漏六个业务partial导致基线假错误

- 日期：2026-11-04
- 现象：新鲜离线baseline/patched均54类错误，检查发现旧Rsp含新生成Auto类却漏UIActvUnionRechargeBargain六个业务文件
- 根因：沿用历史显式源文件清单未对当前程序集实际文件全集做差集
- 处理：按程序集目录排除子asmdef和Unity忽略目录核全集，补六业务源到两侧Rsp后重新编译，不改业务源码掩盖编译器
- 状态：已修正
