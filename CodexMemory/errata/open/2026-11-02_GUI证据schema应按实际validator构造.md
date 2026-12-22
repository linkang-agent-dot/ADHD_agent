# GUI证据schema应按实际validator构造

- 日期：2026-11-02
- 现象：targets误写成list且runtime误写dict，finish先因schema失败
- 根因：未先读validator实际types而凭惯例填ledger
- 处理：按真实schema改targets路径到hash字典 runtime数组 build.path，重跑finish仅剩三视图原生runtime未取证，保留pending不伪造通过
- 状态：已修正

- 再犯 2026-11-05：报告finish校验提示三个截图缺路径，实际图片存在；runtime用了path字段。

- 再犯 2026-11-13：填写runtime截图用path导致finish提示missing path

- 再犯 2026-11-19：本地线上6份测试PASS后GUI finish因两个新增检查节点缺layout字典失败。

- 再犯 2026-11-19：探索r2清单时直接list(d)输出了整行资源并对list调用items失败

- 再犯 2026-11-19：GUI finish提示build log missing path

- 再犯 2026-11-27：R2脚本把targets写成path/hash对象列表，inspect被拦。
