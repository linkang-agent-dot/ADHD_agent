按用户11-19最新口径，将三项已定稿改动合成一个master MR；dev不再合。分支fix/bf-bundle-master-20261119从origin/master@977a5d3e0467945a7cd3747fda7c08a9260cce72新建，未cherry-pick、未整支合df。

1. 阿迪娜至尊底板v2-2：df commit e72133eba54ac5abba867689e20a010dd5cc77df，leader14:36验收通过。按git checkout该df commit仅搬原名PNG，198×72 RGBA、对比5.27/最暗下限3.48；批准SHA256 da9934577c2bf6ea20cd20c49f22602128002d4532bcf70ab4d4c6e78be30950，meta/GUID af0828c8acea41ccad32e3cbee2c76a0不变。旧单项master!5904由本合集替代。

2. 拜访礼包105609换老虎机币：df MR!5893，merge commit f0414c9c337251954935fc2a2064f15261f83c57；逐行源commit6ce6c2748d6e18bf359a85f6a2ce87ea2e345367（base e72133eba54）。新Reward10560901=币3791001×8、10560902=币×1，157~160及5610.InvationReward指新组；旧2097/2098保留。四阶段全领且7天每日5函理论67币。

3. W3每日礼包103017/ActvPack3013老虎机主题：df MR!5900，source commit242bbea2508f783f372ed4ea2e9945547ce3d522（base f0414c9c337），该df MR继续独立保留由leader合。Pack800060~64各$4.99、限1，每包罗盘1057×10+币3791001×25+钻1002×2500+VIP道具2022×25，买齐最终奖仅币125；五包合计250币/50罗盘/12500钻/VIP道具125。新组10301701/02，旧40528/40628/40530/40630不动，英雄经验/信物/书从新链去掉。五Pack及AO备注改老虎机主题，AO英雄背景回P1通用黑五背景；五Pack名同步16语，AO原译文和其他Text别名（含既有重复值）保持。按用户要求继承Tag2300%；采购锚重算单包6.006x、含大奖7.006x，不将标签称为已验证ROI。旧A/B均已作废，25/125已确认。

两份TSV源改动均先官方baseline_check确认master相关行等于源基线、零冲突，再分别x3_row_sync_branch逐字节搬行、零不一致。diff仅7张TSV+1PNG，23增15删，不夹带df其他内容；源旧Reward组、其他行及全部其他文本键每次出现值不变。

本合集master WT完整官方ExportTable exit0，protoc/localization/MD5三签名齐、0错误、358条警告，非复用df/阿迪娜单项旧导表。命令python -X utf8 -u <KB合集目录>/run_official_export.py；cwd D:/X3Worktrees/bf-bundle-master-20261119/gdconfig/Tools/table_exporter；输入本WT/gdconfig/tsv，X3_CLIENT_ROOT本WT/client；日志D:/X3Export/bf-bundle-master-20261119/export.log，所有生成物隔离未提交。合集commit=58e11d7d8715820ed37f9fa69d557a277ad4cec2。

本MR就绪后旧master!5904及dev!5891/!5894/!5901留言合集去向并关闭，不删除任何源分支；若已由他人合入，只报告事实，不回滚。W3 df!5900不关闭、不代合。独立配置核验若记录旧清单条款冲突/全服人数N未知，将在KB报告透明保留，不宣称清单全绿；无真实配置引用缺失或seq不连续结论。

交用户或zhangli合master。配置须W3提单前合入、11-30开期前热更；图片需另走客户端资源/DLC发布。未直接推master、未执行合并/热更/DLC、未碰共享Unity。提交与本地导表不等于实机或线上已生效。
完整证据：KB/产出-数值设计/X3_11月黑五节日/11-19合集_master_20261119/README.md、verification.json及各MR回执。
