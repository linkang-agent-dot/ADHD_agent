# MR 生效检查    c9f29fb577b..514c545c4d5 → dev_festival（1 个文件）

- 目标分支对应环境：节日/功能分支：beta 没有现成镜像，测试走本地服；要上 beta 用内网 kadmin workflow 1295 建镜像（分支名不能带 /）

## 服务器
- 不用动服务器

## 客户端
**发 DLC**：
- ✅ 代码·热更（1 个）：`client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs`

**结论：服务器 不动 × 客户端 DLC**

## 其他生效环节

## 工具查不了、要人跟的
- DLC 什么时候出；出完用 x3_dlc_has_fix.py 确认 DLC 号含本次提交
- 真机/本地服验一遍改动本身
