import hashlib,json,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
def load(name):return json.loads((here/name).read_text(encoding='utf-8'))
rows=[]
for t,iid in [('dev',5490),('master',5483)]:
    v=load(f'{t}_final_verification.json');c=load(f'{t}_final_compile.json');r=load(f'{t}_remote_verify.json');m=load(f'MR{iid}_remote.json')
    assert v['tip']==c['tip']==r['remote_tip']==m['sha']
    assert m['state']=='opened' and not m['has_conflicts'] and not m.get('draft')
    expected=(here/f'{t}_mr_description.md').read_text(encoding='utf-8')
    assert expected.rstrip('\n')==m['description'].rstrip('\n')
    rows.append(f"| {t} | [!{iid}]({m['web_url']}) | `{m['sha']}` | opened / 非Draft / mergeable / 无冲突 |")
text='''# df已合功能提dev/master合集：最终交接入口

目标：挂出两个完整、可审的合集MR，由用户或zhangli合并。本窗口未合并、未部署，未关闭原4单。

| 目标 | MR | 已核实远端tip | 状态 |
|---|---|---|---|
'''+ '\n'.join(rows)+'''

两侧均包含11个源MR、10个唯一merge：!5441、!5451、!5465、!5471、!5450、!5350、!5327（含!5194）、!5466、!5478、!5479。!5194/!5327同一merge仅搬一次；依赖5441→5478→5479满足；每侧净287文件，包含30张TSV。

dev合集替代 !5443/!5456/!5467/!5472。旧4单由leader关闭，本窗口不动。master始终更新原!5483，未另开重复单。

## 验证与证据

| 项 | 结论与复查入口 |
|---|---|
| 本人WT完整ExportTable | 两侧exit0；日志D:/X3Export/bf-df-sync-{dev,master}-20261112-r1/ExportTable.log。dev_export_receipt.json；相应master原报告。 |
| 独立双向审计 | 两侧30表182420key、3478286目标保留cell、7571源最终cell义务，零丢行/零丢值；Text非空校对列全部核；Reward19535组连续ID/DisplayOrder通过，84触及组无克隆/截段。dev_tsv_independent_audit_R1、master_tsv_independent_audit_R2_fullproof及两侧reward_group_structure。 |
| 最终编译 | 两侧final_compile.json均关联最终tip，exit0、0错误；7599源/343引用，各307警告（305 CS+2分析器，未逐条确认是否既有）。日志D:/X3Export/bf-df-sync-{dev,master}-20261112-final-protocol/client_build/client_compile.log。 |
| 真3-way与目标保护 | target_sync.json有2父提交和固定目标；TSV/导表输入未变，30表SHA回读与审计时一致。 |
| 官方协议全生成 | 两侧protocol_regeneration_r2.json：官方compare零差异、重跑幂等。2670→2671和消息MD5来自官方ProtogenCli；MIN7、目标TABLE dev115644/master115649保留。稀疏生成器缺失已补齐，旧“协议钩子不可用”结论作废。 |
| DK/资源 | 最终ref的DK pre-build及官方pre_push_check --dry-run均0；blocking0，4条缺const告警。94GUID三分支无撞，54 LFS对象45811899字节大小/SHA/物化回读通过。 |
| 独立最终验收 | task_checker_final.json：10/10适用客观项通过。仅迁移/三门禁，不重审原经济数值。 |
| 推送与MR | 两侧remote_verify.json为显式ls-remote=本地；MR5490_remote.json、MR5483_remote.json有source SHA/state/draft/conflicts及完整描述读回。GitLab只裁末尾换行，其余逐字一致。 |

导表命令（t=dev/master）：
`python C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/run_daily_recharge_dev_export.py D:/X3Export/bf-df-sync-<t>-20261112-r1 D:/x3p-wt-bf-df-sync-<t>-20261112`
有效cwd：该WT/gdconfig/Tools/table_exporter。未触发Jenkins/jolt。编译命令已逐项保存在final_compile.json。

推送前fetch后，目标又新增HeroChat红点3文件（含TABLE版本）；只读merge-tree对origin/dev37c5234ea08、origin/master12f1c9e8d25均exit0，不改变候选。远端MR回读无冲突。未把目标分支仍未合入的合集宣称为已合。

## 接手后的待办与发布边界

- 用户/zhangli审合两个MR；leader处理被替代的4个dev MR。
- !5478：打包负责人补核BundleConfig的Res/Audio/HeroClubQte进包登记并真打包；带入收集器不等于真包已通过。
- 艾琳娜边框留白不透明，待df资源负责人复核。
- 实机未核：播放、领取、每日刷新、QTE自然结束音频释放/帧注销。GUI ledger保持runtime pending，本单只交付迁移MR，不能报GUI运行验收完成。
- !5327动非Hotfix DataModel/协议，需完整服务端构建及相关进程部署重启，客户端CS/资源同步交付，不能仅服务端Hotfix或Text热更。
- 协议2671需双端配套。公开版本且ENABLE_CHECK_MSG_VERSION开启时，消息版本不等回1001013；源码开关默认false，线上当前值/旧包业务兼容未核。详见protocol_release_impact.md。
- !5466每日名前缀含客户端可选命名格式，Text单独热更不够；标题/描述范围按已定稿源迁移，未扩写。

## 为什么这样搬（可复用入口）

逐行迁移参见promote_tsv.py与官方row_sync日志；5466用apply_5466_fusion.py保留原占位列、目标校对字段，完整证据5466_精确融合方案.md。非TSV按源增量3way，DK/白名单保双方新增，参见promote_non_tsv.py及code_intent/REPORT.md。

VersionControl不能整文件当配置噪音排除：网络协议MD5/MESSAGE_VERSION须由官方ProtogenCli生成，TABLE/MIN保目标。regenerate_protocol_version.py在保留快照上官方完整比对和幂等验证，仅更新官方MESSAGE产物。初次漏项已在两侧纠正并正常跑钩子提交。

C盘写满曾使同步停在index写入前、无MERGE_HEAD；先保留partial.patch，再精确还原仅本轮部分写入文件、顺序重试，临时目录改D盘。无删除、无共享仓代码写入。恢复证据recover_disk_merge.py及target_sync日志。

当前FINAL：README、两侧mr_description、final_verification、final_compile、protocol_regeneration_r2、remote_verify、MR远端JSON与task_checker_final。r1/R2/R3及旧MR描述记录为历史，当前结论以上述FINAL为准。未删除历史产物。
'''
(here/'README.md').write_text(text,encoding='utf-8')
ledger=load('gui-evidence.json');original=dict(ledger['targets']);targets={}
for name in original:
    p=Path(name)
    if p.is_file():targets[name]=hashlib.sha256(p.read_bytes()).hexdigest()
    dev=Path(name.replace('bf-df-sync-master-20261112','bf-df-sync-dev-20261112'))
    if dev.is_file():targets[str(dev)]=hashlib.sha256(dev.read_bytes()).hexdigest()
ledger['targets']=targets
ledger['build']={'status':'pass','path':load('master_final_compile.json')['log'],'exit_code':0,'scope':'Both final MR tips offline GameMainLogic compile; GUI runtime remains unverified','dev_log':load('dev_final_compile.json')['log']}
ledger['acceptance_scope']='MR migration and requested offline gates delivered. Runtime/packaging unverified; no GUI complete claimed.'
(here/'gui-evidence.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
print('archived',len(targets),'GUI source fingerprints; runtime pending')
