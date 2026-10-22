# html-to-ugui spec design 字段名误写

- 日期：2026-08-13
- 现象：gen_batch.py 读取 design.w/design.h 时 KeyError w；spec 写成 width/height
- 根因：没有按生成器实际 schema 写 design 字段
- 处理：把 design 改为 {w:1080,h:1920} 后重跑
- 状态：已修正
