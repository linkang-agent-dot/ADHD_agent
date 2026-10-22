# GRFal 返图台账

> 由 x3-media / x2-media 的 media-worker 自动写入。规则真源 = `~\.claude\skills\x3-media\references\dispatch-protocol.md` §9。

## 目录结构

```
GRFal返图台账\
  <yyyyMMdd>\
    <task_id>\
      <GRFal结果时间戳>_<index>_<实测宽x高>.png
```

## 规则摘要

- **无论任务验收成功还是失败，每张 GRFal 返图都先下载落到这里**，文件名带实测尺寸。
- task json 的 `result.candidates` 与这里逐张对应（url / local_path / width / height）。
- `failed` 只表示"未自动定稿"，图不作废；用户随时可从这里捞图定稿。
- 定稿后由主 agent 把选中图**原样复制**进正式产出目录（KB 项目路径），台账留档不删。
- 台账按日期自然归档；超过 30 天的日期目录可人工清理（定稿图已在 KB，不受影响）。

## 背景

2026-08-11 柳柳纪念卡事故固化：成品级好图因"原生尺寸≠目标尺寸"被整单判 failed 且只留 TEMP，
用户被迫自己去 GRFal 网页翻图。此后返图一律先落此台账再谈验收。
