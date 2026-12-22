# demo上传目标须包含Demo-tap4fun前缀

- 日期：2026-11-19
- 现象：上传已存在图库到upload/gamelab-skin-library_c201返回403，服务端明确禁止写共享根目录。
- 根因：把访问URL末段直接当上传target，漏掉技能文档中的Demo-tap4fun父目录。
- 处理：遵照服务端提示与既有目录结构改用upload/Demo-tap4fun/gamelab-skin-library_c201，无clean参数不删除旧文件。
- 状态：已修正

- 再犯 2026-11-19：POST upload/gamelab-skin-library_c201被403拒绝，接口明确提示禁止写共享根目录
