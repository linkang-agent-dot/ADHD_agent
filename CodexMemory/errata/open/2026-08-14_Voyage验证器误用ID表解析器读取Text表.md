# Voyage验证器误用ID表解析器读取Text表

- 日期：2026-08-14
- 现象：verify_voyage_anniv_nile.py 调用 prepare.load 读取 Text__Text.tsv，因表头主键为 Key 而非 ID 报 expected one ID header
- 根因：把只面向活动ID表的通用加载器错误复用于i18n Key表
- 处理：验证器对Text TSV使用独立csv读取并定位Key表头，不改变配置产物
- 状态：已修正

- 再犯 2026-08-14：验证尼罗 MemorialCardPreviewID 空值时直接按列索引访问，compact 行省略尾部空列导致 IndexError

- 再犯 2026-08-14：Text表字段行是空列、空列、Key、Value...，验证器固定检查 row[0]==Key 导致找不到表头

- 再犯 2026-08-18：纪念卡等级表真实表头为Id，复用prepare_voyage_anniv_nile.load时断言找不到ID表头。

- 再犯 2026-08-18：纪念卡迁移脚本在最终i18n查重阶段长时间无输出，需要手动终止。

- 再犯 2026-08-19：只改纪念卡文本键却产生Text表5.6万行diff，所有未触及行尾空列被裁掉

- 再犯 2026-11-04：读Text和CardGallaryBook时固定找ID/Id/Key首列触发StopIteration。

- 再犯 2026-11-04：R4只读Text审计在目标已有重复key处触发唯一性断言；配置未改

- 再犯 2026-11-05：宝箱名称差量校验对全表断言key唯一，因旧TXT_Item_Subtitle_2022重复失败；另一次误发空patch被拒绝，均未改配置
