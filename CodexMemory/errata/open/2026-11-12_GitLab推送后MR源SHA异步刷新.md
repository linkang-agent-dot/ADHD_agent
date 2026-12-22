# GitLab推送后MR源SHA异步刷新

- 日期：2026-11-12
- 现象：master补回提交远端34b69be31db已存在，描述PUT后立即GET仍短暂读到旧SHA，断言退出；稍后GET已一致，MR一直opened。
- 根因：GitLab推送后MR metadata刷新存在延迟，未等待SHA收敛。
- 处理：保留已推提交和描述，手动ls-remote与API一致后只续close/reopen不重复push；后续API按预期SHA轮询。
- 状态：已修正
