# Unity prefab 树上下文漏读父节点导致克隆路径少一层

- 日期：2026-08-26
- 现象：安装器报 Prefab node missing: Root/Animation/Common/BtnClubInteract
- 根因：从筛选后的 prefab tree 上下文读取节点时遗漏 RightUpper 父层
- 处理：改用完整路径 Root/Animation/Common/RightUpper/BtnClubInteract，并在调用前按完整父链核对
- 状态：已修正
