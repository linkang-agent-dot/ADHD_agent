# !4996合入df11验证

用户20:30明确放行合入。源SHA117038934cc为最后已验版，远端/API一致，无新增提交、无冲突。MR已去WIP并合入dev_festival_11。

- [API merged回读](MR_merged_readback.json)：merge commit f771e1a92cd1729e6c2cb6d0dd8ec225fec9ddfa。
- [整树合并审计](merge_content_audit.json)：双父8914a697、117038934cc；目标是源祖先，结果整树等于已验源，零吞行/值变化。
- [干净临时工作区](clean_worktree.json)：D:/X3Worktrees/bf3733-merged-df11-20261103，detached df11合并快照，导表前git status为空；保留该WT，不开Unity、不自动删除。

合后本地导表已exit0、0错误，343条警告（342未用proto import＋1稀疏WT会所素材检查跳过；会所资源未检查）。

命令：`C:/Python314/python.exe -X utf8 ExportTable.py`，cwd：`D:/X3Worktrees/bf3733-merged-df11-20261103/gdconfig/Tools/table_exporter`，commit：`f771e1a92cd1729e6c2cb6d0dd8ec225fec9ddfa`。

- [本轮导表结果](export_result.json)、[原始日志](ExportTable.log)：三项成功签名齐，六源SHA保持不变。
- [导出bytes反查](exported_bytes_verify.json)、[关键配置完整反解](key_config_decoded.json)：两期101049/8210、101051/8212均为2/5/10 → 蓝230012／紫230013／万能传奇信物52003，各×1；第三门槛10，二期$4.99档1057罗盘×12。两期均9货架、每场每档限1，五份累充白名单含8个新现金包。
- [最终交付回执](delivery_receipt.json)：API merged，导表前后临时WT均干净。保留临时WT，不清理。

录屏/真实支付/防重/换场/重登仍未实机，本轮不碰Unity、Bridge、本地服或iGame，不排Jenkins、不部署。源码与配置已合入df11不代表已投放到线上。

