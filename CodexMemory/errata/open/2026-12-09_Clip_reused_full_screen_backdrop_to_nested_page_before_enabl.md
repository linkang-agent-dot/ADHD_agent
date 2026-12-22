# Clip reused full screen backdrop to nested page before enabling it

- 日期：2026-12-09
- 现象：P06 录制中三宝箱与三条正常，但复用原件的 FullBg 盖掉宿主顶部资源条
- 根因：原件 FullBg 锚点铺满全屏且额外放大 400×800，作为嵌页激活后越过已安装的宿主顶栏。实际底板上沿2201.2，高过顶栏1920
- 处理：仅对 P06 实例的 FullBg 重设 Stretch，清除原件负边距。中德文测实际底板上沿低于宿主顶栏，并核像素
- 状态：已修正
