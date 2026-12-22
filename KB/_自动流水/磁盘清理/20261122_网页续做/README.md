# 网页续做：空间恢复最终交接

受众最关心：已有空间是否够继续测试、到底回收多少、内容与历史记录是否保留。

## 当前结果（2026-11-22T13:01:23.804137+08:00）

- C/D/E实测：**2.494 / 5.501 / 0.764 GiB**。
- C达到2GiB受控Unity阈值后已直接通知root及coupon_daily；最后压缩达到约2.5GiB并退出，所有本窗压缩互斥参与进程均已结束。D达到5.5GiB后停止。
- E由2.2847骤降到约0.76GiB；root已核Win32_PageFileUsage：E:/pagefile.sys分配量29608→30646MiB，约1.014GiB为系统分页自动扩容，另约0.5GiB来源未核，不能全归其他窗口业务写入。本窗0写E业务、不改分页设置；root已核物理可用6.38GiB、commit余量10.19GiB，无需重复探测。
- **本窗0删除、0迁移**；root另以官方npm客户端仅清_cacache，逻辑968,314,415B（约0.902GiB）独立分账，Whisper/VS缓存等保留。

## 实际收益（按每文件allocated差，不把并发净变当释放）

| 本窗操作 | 文件 | 实际回收字节 | GiB |
|---|---:|---:|---:|
| D普通NTFS压缩旧JSON快照 | 11 | 1,278,521,344 | 1.190716 |
| C WOF-LZX旧停用JSONL | 398 | 1,835,606,016 | 1.709541 |
| C先前普通NTFS阶段（2份后已转WOF，WOF只计追加差额） | 2阶段路径 | 16,060,416 | 0.014957 |

本窗压缩合计3,130,187,776B=2.915215GiB；C合计1,851,666,432B。独立追加写入测试文件及报告占用未计为释放；source独立文件共409，C两次普通阶段与最终WOF重合，不重复计文件数。

## 验证与回退

全部已完成源文件的SHA256、逻辑长度、文件ID、mtime及JSON/JSONL解析当场PASS；完成后不再次全量复验。普通NTFS明确改变COMPRESSED属性（32→2080）；WOF由官方WofIsExternalFile确认HRESULT0/external=true/provider2/LZX1。本机应用层Tag仍0、可见ADS隐藏，原样记录，不能伪造tag或把主stream0当全部省；全可见DATA AllocationSize已与官方compact stored-size首份查询一致校准。

WOF小样实际`/U /EXE`→API false→`/C /EXE:LZX`→API true往返PASS。回退命令：`compact.exe /U /EXE /A /Q <精确文件>`，回退前仍需核原长度额外空间；普通NTFS回退用`/U`不带EXE。独立生成JSONL验证追加后透明解压成普通文件，内容等于原字节+追加字节，257记录可解析。

微软官方文档：[compact](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/compact)、[WofSetFileDataLocation](https://learn.microsoft.com/en-us/windows/win32/api/wofapi/nf-wofapi-wofsetfiledatalocation)、[WofIsExternalFile](https://learn.microsoft.com/en-us/windows/win32/api/wofapi/nf-wofapi-wofisexternalfile)。FILE provider在未来写入时透明还原，已用独立测试实证，真实旧记录未追加/改文。

## 接管决策

- 普通LZNT1适合D纯JSON快照（约69%节省），对base64图片日志仅约1–2%，后者改WOF-LZX；源码、所有.git、uv、活动SQLite/WAL、活跃/排队线程和memory目录不碰。
- 旧日志需尾部真正事件≥24h；Claude末尾cost-state/last-prompt没有timestamp，应反查前一个带时间的真实事件，不能只用Windowsmtime。
- WOF可见reparse/ADS不是应用API必然保证，使用官方provider/algorithm确认。CREATE_NO_WINDOW下compact人类输出变中文OEM，终端可为英文；不再依赖人类文案正则作为硬前置。
- 三缓存原生PS事务两次自动策略拒绝后未再重试/换执行器，本窗从未删除。root自行审计官方npm cache.js后按明确单目录提交并成功执行，其收益独立。
- Git只读可达性审计：168577散对象、54,003,206,148B全部可达，旧不可达0；不能把50GiB当可剪枝垃圾，未改.git。

## FINAL产物目录

- `FINAL_space_recovery.json`：唯一机器汇总；本README为冷启动入口。
- `wof_lzx_verified_pilot_receipt.json`：官方API/回退/追加测试证据（FINAL）。
- `wof_lzx_batch_receipt.json`＋`wof_lzx_batch_small_receipt.json`及对应manifest：C逐路径前后SHA/ID/mtime/allocated（FINAL）。
- `ntfs_d_pilot_receipt.json`＋`ntfs_d_batch_receipt.json`＋`ntfs_d_batch2_receipt.json`：D逐路径证据（FINAL）。
- `ntfs_rollout_plan.json`等初期扫描/待批清单、初版WOF失败断言回执：历史诊断，不代表当前授权/执行状态；`ntfs_pilot_receipt.json`首普通试点最初少计932B，已由后来实际/U allocation机器证据校正。
- `disk_wof_rollout_compress.py`与`disk_ntfs_rollout_compress.py`是本案现役精确scope工具，运行须携带现役guard登记的mutex-participant标记且先检其他cleanup进程；不是自动定时任务。`specialist_mutex_lease.py`为拒绝事务的只读辅助准备，从未启动，不据此重新执行删除。

主对话下一步：继续已放行的Unity受控验收/网页工作；不再追加本轮压缩，持续关注E紧急余量以及C仍低5GiB预警。
