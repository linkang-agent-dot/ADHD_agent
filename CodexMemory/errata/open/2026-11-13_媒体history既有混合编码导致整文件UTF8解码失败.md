# 媒体history既有混合编码导致整文件UTF8解码失败

- 日期：2026-11-13
- 现象：history.jsonl全量read_text utf-8-sig失败，尚未写入task和history时误先执行成功checkpoint。
- 根因：历史日志包含非UTF8字节，且多命令没有依赖前序退出码。
- 处理：按二进制行先筛task_id再解码匹配行，单次O_APPEND写入；回读task与history后更新checkpoint纠正前条，后续依赖操作分开执行。
- 状态：已修正
