# 旧precheck脚本不支持worktree的.git文件

- 日期：2026-11-03
- 现象：build_review自动机检未生成precheck.md，仅留下PC000。
- 根因：precheck的ref取表逻辑只用os.path.isdir(parent/.git)判断monorepo，worktree .git是文件，误用commit:tsv而非gdconfig/tsv。
- 处理：固定干净4a快照在本人WT只读无ref方式重跑，scope九AO，生成2BLOCK/18WARN/17OK且标范围外；未重建代理正在写的台账，PC000记录执行恢复而非冒称全绿。
- 状态：已修正

- 再犯 2026-11-04：官方build_review在隔离WT调用precheck后未产出precheck.md，只生成PC000。

- 再犯 2026-11-24：build_review自动调用precheck，报告显示尝试iGame分页，而本单要求不碰iGame

- 再犯 2026-12-02：只读清点圣诞收藏册时将 ShopItemCfg 表猜成 ShopItem__ShopItemCfg，git show 返回路径不存在
