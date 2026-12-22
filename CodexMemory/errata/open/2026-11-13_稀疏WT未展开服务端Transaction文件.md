# 稀疏WT未展开服务端Transaction文件

- 日期：2026-11-13
- 现象：主仓存在的Transaction.cs在稀疏WT未展开，直接读取失败
- 根因：沿用主仓物理路径而未先核WT materialization
- 处理：仅扩展该源码文件的稀疏pattern，再精确读取修改
- 状态：已修正
