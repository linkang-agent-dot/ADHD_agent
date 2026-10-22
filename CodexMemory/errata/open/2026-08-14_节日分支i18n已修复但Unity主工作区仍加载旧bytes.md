# 节日分支i18n已修复但Unity主工作区仍加载旧bytes

- 日期：2026-08-14
- 现象：远端dev_festival和干净配置提交已包含Preview三组16语，但本地Unity界面仍裸显Text_MemorialCard_Preview_*。
- 根因：最终验收只核对远端LFS生成物，未核对实际运行Unity主工作区的i18n bytes；主工作区仍停留在8月13日旧生成物。
- 处理：运行态验收前增加本地bytes与目标分支产物的key覆盖比对；确认目标16文件无在途修改后同步正式语言bytes并触发Unity重导入。
- 状态：已修正
