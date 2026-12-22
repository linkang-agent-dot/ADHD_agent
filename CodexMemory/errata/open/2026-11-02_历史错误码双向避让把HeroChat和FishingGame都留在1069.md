# 历史错误码双向避让把HeroChat和FishingGame都留在1069

- 日期：2026-11-02
- 现象：df导表1404的code_tid4827全量扫描失败，重复1069001至1069006；原df11合df未改ErrCode。
- 根因：df基线既有7e2f9cd将HeroChat迁1069，后f156acc要求FishingGame避让线上HeroChat1066而迁1069，却未恢复HeroChat原值。
- 处理：核origin/dev及master六项均1066001至6，恢复HeroChat1066并保留Fishing1069，同步段登记；官方扫描修前复现修后1716 keys通过。df修复MR4847待合，另同步df11，CI待重验。
- 状态：open

- 再犯 2026-11-02：发现df既有HeroChat和Fishing重复1069后曾表示要同步修df11；切到df11才发现HeroChat文件不存在且官方全量扫描通过。
