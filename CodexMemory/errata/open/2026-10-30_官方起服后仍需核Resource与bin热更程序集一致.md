# 官方起服后仍需核Resource与bin热更程序集一致

- 日期：2026-10-30
- 现象：本轮make三服编译exit0但Resource/Hotfix最新DLL与三个bin实际加载目录SHA不同，尚未业务验收
- 根因：主项目CopyResource在Hotfix最终产物部署前执行，命中既有本地启服经验坑
- 处理：按已存KB配方所有目标停完，备份并精确同步各自dll/pdb/md5.json共9项，MD5/SHA双验；仅no-build重启，不重复编译
- 状态：已修正
