# GitLab评论按钮语义选择未加exact

- 日期：2026-08-18
- 现象：getByRole button name=Comment 同时命中 Reply to comment、Comment、Comment & close 等4个按钮，严格模式拒绝点击。
- 根因：语义选择器使用模糊名称，未按 DOM 提示增加 exact:true。
- 处理：复用已填评论正文，改用 getByRole('button',{name:'Comment',exact:true}) 提交。
- 状态：已修正
