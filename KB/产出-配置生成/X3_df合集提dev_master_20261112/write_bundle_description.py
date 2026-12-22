import argparse,json,subprocess
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['dev','master']);a=ap.parse_args();t=a.target
here=Path(__file__).resolve().parent
def read(n):return json.loads((here/n).read_text(encoding='utf-8'))
inv=read('source_mrs.json');v=read(f'{t}_final_verification.json');c=read(f'{t}_final_compile.json');p=read(f'{t}_protocol_regeneration.json')
wt=fr'D:\x3p-wt-bf-df-sync-{t}-20261112'
net=subprocess.check_output(['git','-C',wt,'diff','--name-only',v['target'],v['tip']]).decode().splitlines()
assert c['tip']==v['tip'] and c['errors']==0
parts=[f'将df已合的黑五功能集中同步到{t}，保留目标分支已有修复；由用户或zhangli合并，本窗口不合并、不部署。']
if t=='dev':parts+=['','替代 !5443/!5456/!5467/!5472；旧4单由leader关闭，本窗口不操作。']
parts+=['','## 源MR与范围','','| df源MR | 内容 | df合并提交 |','|---|---|---|']
for m in inv['mrs']:parts.append(f"| !{m['iid']} | {m['title']} | `{m['merge_commit_sha'][:12]}` |")
parts+=['','共11个源MR、10个独立合并提交；!5194与!5327共用合并提交，只搬一次。依赖满足!5441→!5478→!5479；源截止!5479 `f5fbe3c97a9`。',
'','## 搬运与保护','',
'- TSV使用官方x3_row_sync_branch逐业务键搬行，!5466按完整三方证据精确融合；无cherry-pick，无批量选边。',
'- !5466已有Item180200/Reward67130~67132不重复添加。复用任务表原空占位列TaskNameFormat，只给119/121/122/123增加每日格式；100653~656补8包；103912的中文源文及16语只删错误奖励句。标题不改，不加ItemRecycle或团购6包。',
'- ActivityMeta捐赠红点、StorageMeta.Item聊天背景券、Tools WebGL登记及目标新修复保留；客户端按源增量三方融合，DK/资源白名单保留双方增量，meta与LFS配套。',
f"- 真3-way同步目标 `{v['target']}`，合并记录 `{v['anchor_three_way_merge']}`（2父）；当前tip `{v['tip']}`，净变更{len(net)}文件。",
'- !5327确实改变网络协议。已在各自WT物化官方ProtogenCli，官方完整再生成并逐文件比对通过、二次生成幂等；MESSAGE_VERSION 2670→2671，MESSAGE_FILE_MD5更新为9949029301858F5C0AB4D34FA560D82E。',
f"- 不整文件覆盖源VersionControl：保留本目标MIN_SCRIPT_VERSION={p['generated']['MIN_SCRIPT_VERSION']}、TABLE_DATA_VERSION={p['generated']['TABLE_DATA_VERSION']}。不带导表bytes/其他无关配置产物；CfgProtoTextEx.cs与官方导表结果逐字节一致。",
'','## 验证','','| 门禁 | 结果 |','|---|---|',
f'| 本人{t} WT完整本地ExportTable | exit0；D:/X3Export/bf-df-sync-{t}-20261112-r1/ExportTable.log |',
'| 独立双向TSV审计 | 30表、182420 key；3478286目标保留cell与7571源最终cell全部满足，零丢行/零丢值；含Text全部非空校对列；Reward19535组连续ID/DisplayOrder通过，84触及组无克隆截段 |',
'| 最新目标输入复核 | 30表SHA与导表/审计时一致；目标新增修复未改TSV、导表器或proto输入 |',
f"| 最终离线客户端编译 | exit0，{c['sources']}源/{c['refs']}引用，0错误；共{c['warnings_total']}警告（305条CS＋UNT0006/RA1006各1），未逐条证明是否既有；日志`{c['log']}` |",
'| GUID / LFS | 94GUID无三分支跨路径撞号；54对象共45811899字节，大小/SHA及物化回读通过 |',
'| 官方协议再生成 | 官方compare零差异，重跑幂等；正常提交钩子通过，无跳过 |',
'| 最终ref DK pre-build / 官方pre_push_check --dry-run | 均exit0；DK objPath/完整性blocking0，4个缺const告警保留 |',
'',f'Export命令：`python C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/run_daily_recharge_dev_export.py D:/X3Export/bf-df-sync-{t}-20261112-r1 D:/x3p-wt-bf-df-sync-{t}-20261112`；有效cwd为WT/gdconfig/Tools/table_exporter。未触发Jenkins/jolt。',
'',r'完整证据入口：C:\ADHD_agent\KB\产出-配置生成\X3_df合集提dev_master_20261112\README.md。',
'','## 已知遗留与发布方式','',
'- **!5478需打包负责人补核BundleConfig的`Res/Audio/HeroClubQte`进包登记并真打包。** 本次带原有收集器/Tools/BundleMark，不将Editor直读等同真包验收。',
'- **艾琳娜边框图留白不透明待df资源复核。** 本次按已合源搬运，不自行改美术。',
'- !5479已带入：自然播完、配乐淡出后释放音频节点并注销帧驱动；2个CS与固定df源逐字节一致。实际播放/领取/刷新状态未实机。',
'- !5327含非Hotfix DataModel/共享配置/协议，需完整服务端构建和相关进程部署重启，不能只发Hotfix；范围由发布owner确认。',
'- **协议2671须客户端与服务端配套发布。** 静态登录条件为公开版本且ENABLE_CHECK_MSG_VERSION开启时，不等消息版本回1001013；源码该开关默认false，线上实际开关未核，不能断言必拒旧版或必兼容。',
'- 客户端CS与资源配套交付，DLC/整包由发布owner结合基线判定；!5466每日任务名前缀仅Text热更不够。',
'- 离线客户端编译不代表服务器编译、Editor打包代码或实机验收；未占共享Unity、未部署，GUI runtime仍pending。',
'- 本次验收为已合源内容迁移及三门禁，不重算原源方案经济价值，不宣称全数值设计审查通过。',
'','## 各源MR完整文件清单','','已在目标相同的项幂等跳过，最终净清单见末尾。']
for m in inv['mrs']:parts+=['',f"<details><summary>!{m['iid']}（{len(m['files'])}个源路径）</summary>",'','```text',*m['files'],'```','','</details>']
parts+=['','<details><summary>本MR最终净文件清单</summary>','','```text',*net,'```','','</details>','']
out=here/f'{t}_mr_description.md';out.write_text('\n'.join(parts),encoding='utf-8');print(out,len(net),out.stat().st_size)
