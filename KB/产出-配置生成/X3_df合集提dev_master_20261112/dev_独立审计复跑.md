# dev 合集独立只读审计复跑

结论：dev授权11项按10个唯一merge审计（!5194与!5327相同merge只计一次），30表182420业务key零差异。3478286个目标保留cell及7571个源最终cell义务满足，Text106011key按末行有效值覆盖状态/备份/16语/非空校对列，忽略尾空padding。30张WT表审计前后SHA256一致。

固定目标为 `3c7ffacc8215b77396294c3ff4cab875f08d6731`，WT为 `D:\x3p-wt-bf-df-sync-dev-20261112`。主报告：`dev_tsv_independent_audit_R1.json` / `.md`。Reward全表结构报告：`dev_reward_group_structure.json`；19486基线组→19535结果组，连续ID/DisplayOrder问题均0，84个源触及组multiset一致，无克隆/截段。

```powershell
$env:PYTHONIOENCODING='utf-8'
python C:\ADHD_agent\KB\产出-配置生成\X3_df合集提dev_master_20261112\audit_bundle_tsv.py --wt D:\x3p-wt-bf-df-sync-dev-20261112 --target 3c7ffacc8215b77396294c3ff4cab875f08d6731 --mrs 5441 5450 5451 5465 5350 5327 5471 5466 5478 5479 --out C:\ADHD_agent\KB\产出-配置生成\X3_df合集提dev_master_20261112\dev_tsv_independent_audit_R1.json
python C:\ADHD_agent\KB\产出-配置生成\X3_df合集提dev_master_20261112\audit_reward_group_structure.py --wt D:\x3p-wt-bf-df-sync-dev-20261112 --target 3c7ffacc8215b77396294c3ff4cab875f08d6731 --out C:\ADHD_agent\KB\产出-配置生成\X3_df合集提dev_master_20261112\dev_reward_group_structure.json
```

两个工具仅写报告；不写项目/WT/Git对象，不触发Unity。主审计使用单个 `git cat-file --batch`，逐表处理压缩payload，58.64秒完成。MR按source_mrs合并时间排序，源base/head及各表SHA均已保存在JSON。非TSV改动、导表、编译、资源引用和实机不在本审计范围，由主流程另验。
