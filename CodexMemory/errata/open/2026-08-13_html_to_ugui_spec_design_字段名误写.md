# html-to-ugui spec design 字段名误写

- 日期：2026-08-13
- 现象：gen_batch.py 读取 design.w/design.h 时 KeyError w；spec 写成 width/height
- 根因：没有按生成器实际 schema 写 design 字段
- 处理：把 design 改为 {w:1080,h:1920} 后重跑
- 状态：已修正

- 再犯 2026-11-19：LastZ15回溯核对时索引preview_image无sha256键，核对器KeyError，实际媒体未损坏

- 再犯 2026-11-20：新1052机位准备按新版schema读取expectedScripts触发KeyError。

- 再犯 2026-11-21：只读SS后半5来源诊断直接取records时KeyError，源/队列/现网未改

- 再犯 2026-12-15：标称 1080×1920 的条目被选中，实际 GameView RT 只有 554×985
