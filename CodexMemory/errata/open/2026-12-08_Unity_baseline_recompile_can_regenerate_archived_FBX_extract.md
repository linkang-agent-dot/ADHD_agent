# Unity baseline recompile can regenerate archived FBX extracted textures after initial restore

- 日期：2026-12-08
- 现象：回滚后临时确认 Git 状态相同，编译结束时 Wonder_Expd_ResTile 四个 tripo 模型贴图再次出现
- 根因：FBX AssetPostprocessor 在 baseline 导入收尾重复 ExtractTextures
- 处理：等待基线编译稳定后按封存的 missing 精确路径逐文件归档再移除，重新双采样 git 和 sha，不发起二次全量重编
- 状态：处理中
