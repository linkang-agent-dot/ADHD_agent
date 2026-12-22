# PowerShell JSON日期自动对象再Parse丢UTC造成排队时长偏8小时

- 日期：2026-11-20
- 现象：17:50将17:37开始的自有队列算成492.5分钟，提前12分34秒取消自己未分配任务；未动其他作业/未装工具
- 根因：ConvertFrom-Json已把ISO Z转日期对象，再DateTime.Parse时经字符串丢Kind，ToUniversalTime二次减8小时
- 处理：排队计时改Python json字符串datetime.fromisoformat及aware UTC比较；提前取消仅自有未分配队列，证据释放本地预登记后换空闲设备
- 状态：已修正
