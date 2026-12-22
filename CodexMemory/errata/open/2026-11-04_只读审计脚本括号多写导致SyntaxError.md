# 只读审计脚本括号多写导致SyntaxError

- 日期：2026-11-04
- 现象：Reward迁号提案生成的stdin Python多写一个右括号，未写入文件即SyntaxError
- 根因：复杂函数嵌套未先拆为raw和rows两个变量
- 处理：拆开读取与csv解析，重跑只读审计，不改变WT
- 状态：已修正

- 再犯 2026-11-04：只读查询脚本SyntaxError未执行

- 再犯 2026-11-16：补路径预检时写成_,_in inputs触发SyntaxError

- 再犯 2026-11-20：临时嵌套集合查询少括号报SyntaxError，未修改源数据。
