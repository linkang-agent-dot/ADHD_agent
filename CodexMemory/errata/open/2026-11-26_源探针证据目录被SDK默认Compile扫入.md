# 源探针证据目录被SDK默认Compile扫入

- 日期：2026-11-26
- 现象：冻结旧源码到独立测试工程下级目录后，旧产品文件误进测试项目编译报类型缺失
- 根因：SDK默认递归编译工程下所有cs，显式Compile链接并未关闭默认glob
- 处理：源探针csproj设EnableDefaultCompileItems=false，仅显式链接测试和算法，冻结旧源只供Roslyn运行时读取
- 状态：已修正
