# 只读Git资源审计写JSON被GUI钩子误判

- 日期：2026-11-04
- 现象：git show读取anim/prefab并只向KB写JSON的Python被GUI SOP拦截，未执行，资源未写。
- 根因：命令同时含资源路径和write_text报告写入，被命令文本匹配当成界面实现；本单实际是leader要求只读资源核查和MR留言。
- 处理：严格拆开纯读取与报告归档，不声明GUI完成、不伪造实机ledger，不写资产。
- 状态：open

- 再犯 2026-11-05：GUI迁移排查读取R6源WT的UIGiftCouponSelect.prefab失败，源Git提交有文件但稀疏WT未检出该路径。

- 再犯 2026-11-12：本轮guard准备脚本断言当前prefab与前次read_text/write_text快照逐字节一致失败，未写源码时停止。

- 再犯 2026-11-17：读取GUI SOP时误执行python GUI开发与验收SOP.md，触发SyntaxError。

- 再犯 2026-11-17：用户看返回候选02认为拉出线后仍看不见钩子；leader指出11x10px过小且出水悬空段缺钩

- 再犯 2026-11-20：原帧像素证据放大组合被GUI SOP闸门阻断

- 再犯 2026-12-02：新 UI partial 写入被 GUI SOP 拦截，另有两次补丁锚点大小写与组件类型不符
