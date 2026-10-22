# Chrome扩展能列即梦标签但无法claim或tabs.get

- 日期：2026-08-15
- 任务：接管即梦工作区并上传素材
- 现象：openTabs和tabs.list成功，但claimTab及tabs.get后DOM snapshot连续三次超时并重置会话
- 根因：Chrome扩展对页面控制通道异常，不是页面登录或文件路径问题
- 处理：停止重复接管避免破坏页面；保留即梦标签为人工handoff，待扩展恢复后继续上传
- 状态：open
