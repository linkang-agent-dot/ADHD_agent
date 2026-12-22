挖孔补给站读取ContentID=8501，但钓鱼改版3388bff854c误删其全部3条货架；恢复后挖孔商店可再次取得原商品配置。

### 8501误删修正（本轮最终状态）

已逐字节恢复850101/850102/850103，来源origin/master `12f1c9e8d25`；原ID、兑换价格和限购不改。8501为挖孔108501/108502无人机补给站货架，不是钓鱼8502。由官方x3_row_sync_branch搬行；本轮净增3行、0删、0改已有行，去掉新增3行后整表字节与本轮改前完全相同。

按用户/leader本次定稿，采纳[ad兼容复核 note892465](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5483#note_892465)：仅8501必须补；8502换号、鱼竿/Catch按可接受取舍放行，Reward删组与ResourceMgr缺签名为误报。旧兼容评论中的8501缺失问题已由本tip修复，其余待定状态由这次定稿取代。未自行合并。

本轮tip：`0e2f9f6c071a39f3d815b8addbdcc3797e241a8e`。本人WT完整ExportTable exit0，日志`D:\X3Export\restore8501-df-20261112-r1\ExportTable.log`，三成功签名齐；有效cwd `D:\x3p-wt-bf-digkeys-shop8501-df-20261112\gdconfig\Tools\table_exporter`。单表双向审计通过，原有行/其他字节全部保留，3行SHA与master原行一致；AO→Content8501→Item两层引用通过。

导表命令：`C:\Python314\python.exe C:\ADHD_agent\KB\产出-数据分析\X3_万圣_分R投放偏好_20261111\run_daily_recharge_dev_export.py D:\X3Export\restore8501-df-20261112-r1 D:\x3p-wt-bf-digkeys-shop8501-df-20261112`。

MESSAGE_VERSION=2671保持，未重复升号；dev/master合集已有的官方协议补丁随最终MR保留。本df小MR仅恢复3行配置，未改CS/资源/协议，不另做客户端编译；两个合集的代码与前轮相同，沿用其原编译及协议证据。最终配置导表本轮已分别重跑。QTE真包/进包、边框和实机待验项继续保留。

证据：`C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/restore8501/`。

## 唯一文件与逐字节源行

`gdconfig/tsv/ActvExchange__ActvExchange.tsv`

```tsv
850101	8501	1	8501001	能量铲	1	8501002	500	200	980						
850102	8501	1	8501001	能量铲	10	8501002	4500	20	990						
850103	8501	1	11002	5分钟通用加速	1	8501002	4000	0	970
```