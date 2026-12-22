# 资源组件搜索不能夹带猜测的PackageCache路径

- 日期：2026-11-25
- 现象：离线找TFWSpriteRawImage时把未验证的包版本/Packages路径夹进多根rg，污染命令exit1
- 根因：凭包名猜目录，未先做文件名枚举
- 处理：已从实际存在的Assets/TFWCore枚举找到组件；后续只搜已验证根目录，按包缓存实际版本读取
- 状态：已修正
