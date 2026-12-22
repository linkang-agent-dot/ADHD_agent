# 覆盖Unity当前打开的场景会触发模态框阻断bridge

- 日期：2026-11-03
- 现象：用户指出GameBoot.unity modified externally模态框会卡bridge，要求拷场景前先卸载。
- 根因：R2文件还原只考虑磁盘预像，没有先卸载已打开的Scene。
- 处理：R3按共享workflow新经验不保存/叠加.unity，QA启动参数只改内存；确需拷回时严格退出Play、卸载目标、拷回、重新打开。17:39磁盘GameBoot=HEAD字节且1318status；他窗占用下不探加载态。
- 状态：已修正

- 再犯 2026-11-03：leader17:35转用户硬规则：第二次modified externally后，禁止写盘或拷回任何.unity。
