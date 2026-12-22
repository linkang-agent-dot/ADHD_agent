已解码当前提交的客户端配置，确认圣诞倒数日历仍引用旧图标；新图标也未进入资源白名单。当前提交不能独立交付这项改动。

Review comment:

- [P2] 同步圣诞倒数日历图标的导表产物 — D:/X3Worktrees/xmas-bg-polish-20261202/gdconfig/tsv/ActvOnline__ActvOnline.tsv:1020-1020
  直接用当前提交打包时，活动 `10072151` 的页签仍会显示周年庆图标：已提交的 `ActvOnline.bytes` 仍指向 `DK_img_Activity_anniv_checkin_icon`，而新图标也不在打包使用的 `tableResInfo.txt` 中。请重新导出 `ActvOnline`，并同步提交客户端配置和资源白名单，确保新图标既被页签选中，也被收进资源包。见 [gdconfig/CLAUDE.md:5](gdconfig/CLAUDE.md#L5)。