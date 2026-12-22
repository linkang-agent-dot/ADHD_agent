# PowerShell把GitLab空MR数组二次包装误判为已有MR

- 日期：2026-08-27
- 现象：GET opened MR实际返回System.Object[] Count=0，但用 @(Invoke-RestMethod ...) 后被当成Count=1并取到空iid
- 根因：Invoke-RestMethod对空JSON数组已返回空Object[]，外层@()在该运行时把它作为单一对象包装
- 处理：保留Invoke-RestMethod原返回值，直接检查其.Count；仅在Count大于0时索引
- 状态：已修正

- 再犯 2026-08-27：MR创建循环输出三行空对象，复核GitLab打开MR数量实际为0。

- 再犯 2026-08-28：调用 GitLab 更新 MR 接口关闭 !1738 时，PowerShell hashtable Body 未被服务端识别，返回 state_event 等参数缺失。

- 再犯 2026-08-31：GitLab MR查询无结果时用数组包装后误入已有分支，随后PUT空iid返回404

- 再犯 2026-08-31：GitLab MR查重调用把查询串写成 =...，Invoke-RestMethod报Invalid URI，但后续创建仍执行

- 再犯 2026-09-01：GitLab查询无匹配MR时Invoke-RestMethod返回null，使用@(...)包装后Count为1，误走existing分支但iid/url为空

- 再犯 2026-09-01：查重接口为空数组时 @(...).Count 仍为1，进入 existing 分支后 MR 字段全空，未创建 MR

- 再犯 2026-09-01：Invoke-RestMethod 对空 JSON 数组返回值经 @() 包装后进入非空分支，输出 MR_REUSED 但 iid/url 为空，实际未创建 MR。

- 再犯 2026-09-01：Invoke-RestMethod PUT -Body hashtable 调 GitLab merge_requests/:iid 返回至少一个参数缺失

- 再犯 2026-09-01：MR 查询返回整页历史记录，mr.iid 变成数组，PUT 路径 404

- 再犯 2026-11-09：MR查询返回[]，@包裹Invoke-RestMethod使Count看似1，误走既有MR核验并失败；没有创建MR。

- 再犯 2026-11-12：只读追溯commit关联MR时，@(Invoke-RestMethod ...)把空JSON数组包成[[]]，result_count误写1；读取原始存档后立即发现。

- 再犯 2026-11-20：检疫案例批次抓取时向Invoke-RestMethod传AsHashtable报参数不存在，并因旧变量未清可能写错新增批次缓存。

- 再犯 2026-11-20：Select-Object同时用count与deleted通配符时deleted_count被重复选择，出现非终止错误。

- 再犯 2026-11-25：GET回读空MR列表被@(Invoke-RestMethod)包装为单个空数组，Count为1，创建前守卫中止

- 再犯 2026-11-26：MR搜索空列表被误判为已有一条，未得到iid

- 再犯 2026-12-07：用 @(Invoke-RestMethod 查询 MR) 判断空结果时，PowerShell 保留空返回数组对象，Count=1 但 IID 全空，第一次未调用创建。

- 再犯 2026-12-10：GitLab 分支过滤列表真实为空，直接用 @() 包 Invoke-RestMethod 却误走已有 MR 分支

- 再犯 2026-12-11：本地测试服已优雅退出，etcd 精确 range JSON 仅含 header，但 PowerShell 检查 .count 得到 1，误认为注册租约仍在。
