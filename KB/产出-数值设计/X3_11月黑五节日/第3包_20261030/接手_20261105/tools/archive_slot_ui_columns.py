"""Register the local additive schema commit for ed without changing reports/config."""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=R/'UI配置列_2105';c=json.loads((O/'追加提交回执.json').read_text(encoding='utf-8'))
body=f'''## v5界面配置列：基座本地追加（21:05单）

ed关心：读哪些生成属性、从哪个SHA接、有没有顺手改数值。

- 当前本地基座增量：`{c['commit']}`，父提交`{c['parent']}`，分支`{c['branch']}`；WT clean。**未推送/未合并**，!5230远端仍是之前基座，不能把本地新SHA说成已在远端。
- `CActvSlotMachineCfg.SupremeSkinID=104404`，`DKLegendVideo`空，`DKSupremeVideo=DK_video_celeste_skin04_entrance_sbs`；TSV的DK两列带下划线，生成属性去下划线，bytes保留DK_前缀。四个指定三同`SReward=true`，其余212个false；详见[字段契约与四行记录](UI配置列_2105/README.md)。
- 只改2张TSV＋2个官方CfgProtos（4文件）；ConstCfg及另外561个生成类逐字节相同。新config proto tag13/14/15及6，旧字段号不挪；.proto/bytes留导表证据，生成类与TSV同批提交。既有奖池权重、奖励量、付费/阶段门槛均未改。
- 本轮导表exit0、隔离GenCSharp exit0、真实bytes反查通过，双端编译0错、44单测通过；客户端为7452源码冻结离线编译，不连接共享Unity。438条标准配置独审与最终回执以[本单目录](UI配置列_2105/README.md)为准；UI读取/录屏由ed继续，原14处目标整合冲突仍待leader协调。

'''
mark='<!-- slot-ui-columns-current -->';end='<!-- /slot-ui-columns-current -->'
for p in [R/'README.md',E/'README.md',E/'决策记录_按模块.md',E/'换皮清单.md']:
 text=p.read_text(encoding='utf-8');text=re.sub(re.escape(mark)+r'.*?'+re.escape(end)+r'\s*','',text,flags=re.S)
 b=body if p.parent==R else body.replace('(UI配置列_2105/','(../UI配置列_2105/')
 n=text.index('\n')+1;p.write_text(text[:n]+'\n'+mark+'\n'+b+end+'\n'+text[n:],encoding='utf-8')
print('UI_COLUMNS_HANDOFF_REGISTERED',c['commit'])
