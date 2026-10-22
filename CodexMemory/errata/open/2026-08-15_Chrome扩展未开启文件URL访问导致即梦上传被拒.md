# Chrome扩展未开启文件URL访问导致即梦上传被拒

- 日期：2026-08-15
- 任务：在即梦网页上传参考MP4和商品图
- 现象：文件选择器正常触发，但setFiles对ADHD_agent路径和用户Downloads路径均返回Not allowed。
- 根因：ChatGPT Chrome扩展未启用Allow access to file URLs，浏览器控制层禁止文件上传。
- 处理：保留即梦页面为handoff；让用户在chrome://extensions的扩展详情中开启Allow access to file URLs后继续上传。
- 状态：open
