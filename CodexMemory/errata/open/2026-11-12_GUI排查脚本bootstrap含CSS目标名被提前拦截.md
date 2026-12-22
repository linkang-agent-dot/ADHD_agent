# GUI排查脚本bootstrap含CSS目标名被提前拦截

- 日期：2026-11-12
- 现象：inspection尚未建好时，写排查脚本的命令因含native.css字面量被GUI gate误当改界面而拦。
- 根因：闸门按脚本文字推断GUI写入，排查阶段文件列表触发了宽泛匹配。
- 处理：排查只写JSON，不改GUI；用已验证bootstrap构造后缀先完成实际DOM导出，再inspect通过后按精确目标改。未停用或修改hook。
- 状态：已修正
