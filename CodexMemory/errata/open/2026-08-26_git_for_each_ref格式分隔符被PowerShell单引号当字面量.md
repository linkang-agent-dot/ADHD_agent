# git for-each-ref格式分隔符被PowerShell单引号当字面量

- 日期：2026-08-26
- 现象：format中的反引号t未展开，整行被当分支名，merge-base连续打印usage
- 根因：PowerShell单引号不展开反引号转义，字段解析得到空SHA
- 处理：for-each-ref使用竖线等普通分隔符并按竖线拆分，调用merge-base前校验SHA非空
- 状态：已修正

- 再犯 2026-08-28：git cat-file -e SHA^{commit} 在PowerShell命令串中被错误解析，git收到异常开关并失败

- 再犯 2026-08-31：git diff .. 在PowerShell中未形成有效revision参数，git diff连续报usage。

- 再犯 2026-11-02：独立验收指出L4日志since2026-11-02为0个合并，原汇报误称无撞号。
