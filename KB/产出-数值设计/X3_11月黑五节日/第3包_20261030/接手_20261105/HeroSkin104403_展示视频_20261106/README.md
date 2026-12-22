# HeroSkin104403英雄展示视频配置

本地提交：`bba54c9cc7128b6706a1ef87d4b10b2eb9364d3b`，分支`feature/bf-slot-v1-df-20261105`。本地官方ExportTable exit0，实际HeroSkin.bytes的DKVideo已读回一致。提交只含Hero__HeroSkin.tsv一格；未推送、未合并。

按表头英文字段定位：`gdconfig/tsv/Hero__HeroSkin.tsv`，ID104403，`DK_Video`从空串改为`DK_video_celeste_skin03_entrance_sbs`；列注释“DK_皮肤视频”。参考同行104404/104405已经使用的同列；道具5304403.UseParameter为104403|-1，目标皮肤正确。

当前只改这一格，完整读回行见104403_读回行.tsv及JSON。视频文件与DK注册归linkang-ed界面MR，必须和配置同批合并/打包，不能先单独合配置。未操作共享Unity、服务器或部署，没有改客户端代码/schema。

导表回执及本地提交回执完成后留在本目录；本轮按leader要求以本地官方ExportTable exit0验收，不把它当视频实机播放已过。当前其它六张在途TSV不进入本次视频提交。
