"""Publish the config/code ownership boundary without erasing historical evidence."""
from pathlib import Path
import json,html,hashlib,shutil
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'配置MR拆分'
mr=json.loads((O/'mr_readback.json').read_text(encoding='utf-8'));plan=json.loads((O/'replay_plan.json').read_text(encoding='utf-8'))
url=mr['web_url'];sha=mr['sha'];excluded=plan['ui_owned_excluded']
iid=mr['iid'];exp=json.loads((O/'export_receipt.json').read_text(encoding='utf-8'))
review=O/'review_summary.json';status='436条新快照独立审查进行中；旧0aec审查只作历史证据'
if review.exists():
    v=json.loads(review.read_text(encoding='utf-8'));status=v['summary']
body=f'''## 当前交付：独立配置 WIP MR !5228（2026-11-06）

用户关心：数值能否独立审、程序由谁接、什么时候可以实测。

- [!5228]({url})：`{mr['source_branch']}` → `dev_festival`，WIP未合，提交`{sha}`；远端源分支SHA已和本地逐字核实。!4876仍开着，待ed新界面代码MR建立后再协调关闭。
- 最新配置WT：`D:/X3Worktrees/bf-slot-config-df-20261106`。30个gdconfig文件，只有TSV和必要导表定义/schema；无C#/协议/UI/美术或导表产物。原b776混合WT保留为历史数值/实现参考，不能再当本MR安装包。
- **21档＝16基础＋5返场纪念卡**；保留用户已要求的五卡，未删回16档。有限池152498枚，全满级五卡者有限需求降至120848；1枚兑换币换1分钟通用加速（11001）不限次。普通皮肤（5304403）2500耗币、私密皮肤（5304405）4000耗币，七天主链约$499.80/$799.77，数值不变。
- **正式活动类型主507／每日508**：旧504港湾之夜、505服务器团购、506每日补给均已占号；x3-docs登记提交`a5fa0b6e28357e3358d9c72aaa582ab2822fd81f`已回读。AO103791/103792同步507/508，AO103793仍13，ContentID103791不变。
- 新配置WT全量ExportTable **exit0**（192.96秒），protoc、16语、MD5三签名齐；因稀疏WT没有client目录，DK/会所素材强校验明确跳过。36735个源改动单元核对通过，目标14204340个未改单元保留；216权重、箱均7、币均5.478445、21店档重新实算。{status}。
- **代码/美术归ed；满级停售归eb代码承接**：代码需同改507/508；目标activity.proto tag81已是serverRechargeBargainData，旧slotMachineData=81不可照搬。五卡“已满级”置灰/服务端拒绝依赖eb的365dc451实现与`Text_ActvExchange_MemorialCard_MaxLevel`16语同批；本配置MR没有这段代码/UI key。其余UI key完整清单见[配置与UI文案归属](配置与UI文案归属.md)。
- **没有可玩环境交付**：等待leader排共享3080，beta变更另批。先配置后代码、两个验收再合；当前不部署、不触发jolt、不关闭!4876。新507/508配套程序编译/运行证据待ed；下文旧混合候选双端0错、满级实现、资源验证是历史，不代表本纯配置MR已带入。
- 完整价值仍未核：55000、154002、五张卡及人群/余额分布；不能把已知部分面值当完整ROI。此前单文件的详细奖池、福箱对照、七天、采购、箱来源等数值内容可继续读，但按本段的新分支/归属/验证边界解释。

详细[配置MR说明](MR说明.md)、[导表回执](export_receipt.json)、[逐单元数值复核](配置拆分数值同一性.json)、[正式登记](活动类型登记回执.json)、[MR回读](mr_readback.json)。
'''
body=body.replace('!5228',f'!{iid}').replace('（192.96秒）',f"（{exp['elapsed_seconds']}秒）").replace('36735个源改动单元核对通过，目标14204340个未改单元保留','逐字段同一性与目标未改记录保留通过')
if plan.get('cell_overrides'):
    body+='\n独立复查后修正一处：星璃纪念勋章（3791002）的获取途径从兑换店965208改为主玩法965207；兑换商品仍用965208。新候选仅这一格差量，概率/价格/数量不变；替代旧!5228，新旧审查与差量复核证据分别保留。\n'
num=json.loads((O/'独立数值复查.json').read_text(encoding='utf-8')) if (O/'独立数值复查.json').exists() else None
mapping='未核独立价值的实际物品：通用技能碎片（55000）×1、幸运家具木匣（154002）×1，以及返场纪念卡绿茵之星（180079）×1、远航之歌（180080）×1、幻紫魅影（180083）×1、鎏金魅影（180084）×1、王后的私局（180088）×1。'
if num:
    body+='\n### 本轮数值独审人工项（原文）\n\n'+mapping+'\n\n'+'\n'.join('- '+x for x in num['human_review'])+'\n\n完整[独立数值JSON](独立数值复查.json)与[配置问题合并处置](审查问题处置.md)。\n'
(O/'README.md').write_text('# 星璃老虎机：当前配置MR接管入口\n\n'+body,encoding='utf-8')
body_e=body
for relative in ['配置与UI文案归属.md','MR说明.md','export_receipt.json','配置拆分数值同一性.json','活动类型登记回执.json','mr_readback.json','独立数值复查.json','审查问题处置.md']:
    body_e=body_e.replace('('+relative+')','(配置MR拆分/'+relative+')')
keys=[x['key'] for x in excluded if 'key' in x]
text='# Text文案分工与ed/eb承接清单\n\n目标：两个MR不争抢同一批key，配置可先审，代码随其消费者承接。\n\n'
text+='配置MR !5228只带TXT_配置字段文案；并显式排除TXT_SlotMachine_Title_3791。保留目标分支原有UI key，不删除或改写。UI新key前缀尚待leader转达，在收到前不新增UI key。\n\n'
text+='以下'+str(len(keys))+'个旧候选UI key不在本MR；完整16语值可从0aec46ef:gdconfig/tsv/i18n/Text__Text.tsv读出，Text_GiftCoupon_*中文源还在该候选LocalLanguage__配置.tsv。ed/eb只按自己的真实消费者接入，不直接复制整张旧Text。\n\n'
text+='|key|承接边界|\n|---|---|\n'+''.join('|`'+k+'`|'+('eb满级停售C#同时承接16语' if k.endswith('MemorialCard_MaxLevel') else 'ed代码/UI；是否使用以实际消费者为准')+'|\n' for k in sorted(keys))
text+='\n返场商品消费者实际使用五个自动键TXT_ActvExchange_Label_3791017～3791021，已在配置MR完整16语；通用Text_ActvExchange_ReturningCommemorativeCards不替代这五键。活动名、道具名、礼包名、兑换标签、返场获得提示均归配置MR。\n'
(O/'配置与UI文案归属.md').write_text(text.replace('!5228',f'!{iid}'),encoding='utf-8')
replacements={
 '②504/505占号登记与3791号段依据':'②主507/每日508已正式登记，配套代码与协议tag仍待ed同步，3791业务号段依据保留核对',
 '新类型504/505的中央登记缺回执，不能以源码写了枚举就假称登记。':'主507/每日508已正式登记（x3-docs a5fa0b6e）；旧504/505分别被港湾之夜/服务器团购占用，代码与协议需ed另MR同步，不能沿用旧枚举。',
 '未推合、未部署或录屏。':'配置源分支已推并建WIP !5228，目标未合、未部署或录屏。',
 '主仓已混合合入dev_festival，但仍有其他功能和在途改动；':'共享主仓状态须在owner批准排窗后重新核实，仍有其他功能和在途改动；',
 '服务端编译（同代码基线）':'服务端编译（历史混合候选；不在本配置MR）',
 '客户端离线编译（同代码基线）':'客户端离线编译（历史混合候选；不在本配置MR）',
 'export_attempt9.log；会所素材检查被跳过，仍待实机':'历史export_attempt9.log；当前独立配置MR的新导表为配置MR拆分/export_config_split_attempt1.log，exit0；资源检查仍待ed实机'
}
marker='<!-- config-mr-boundary-begin -->';end='<!-- config-mr-boundary-end -->'
replacements['配置源分支已推并建WIP !5228']=f'配置源分支已推并建WIP !{iid}'
notice=f'''{marker}<aside id="config-mr-current" style="margin:16px auto;max-width:1180px;padding:22px;background:#f5ead2;border:3px solid #8b542c;border-radius:12px;color:#172b3c;overflow-wrap:anywhere"><h2>当前配置交付：WIP !5228 · 507／508 · 21档（16＋5）</h2><p><a href="{url}">配置MR !5228</a> → dev_festival，提交 <code>{sha}</code>，已推源分支，未合、未部署。</p><p>30个gdconfig文件；全量新WT导表exit0、36735源单元同一性。普通皮5304403／2500耗币约$499.80，私密皮5304405／4000耗币约$799.77；21兑换档含5返场卡，有限池152498枚。</p><p><strong>界面＋美术＋代码归ed。</strong> 507／508已正式登记，旧504／505已被其他功能占用；目标协议tag81也已用于服务器团购，旧老虎机协议须另选tag并官方生成。满级禁兑需要eb的C#与MaxLevel文案一起进代码MR，本配置MR不包含这些实现。</p><p>{html.escape(status)}。完整活动价值仍未核。下文旧0aec／a468双端编译、满级及资源实现证据保留为历史，不能当作纯配置MR已集成。</p><p>仍等leader安排3080实测；不启动共享Unity/部署beta。不关闭!4876，等ed新MR后协调。</p></aside>{end}'''
notice=notice.replace('!5228',f'!{iid}').replace('36735源单元同一性','逐字段同一性')
if plan.get('cell_overrides'):notice=notice.replace('</aside>','<p>独立复查已修正3791002获取途径：965208兑换店 → 965207主玩法。仅一格修正，价格与投放不变；本MR替代旧!5228。</p></aside>')
if num:
    extra='<details><summary>独立数值复查：9/10，四项人工问题原文</summary><p>'+html.escape(mapping)+'</p><ul>'+''.join('<li>'+html.escape(x)+'</li>' for x in num['human_review'])+'</ul></details>'
    notice=notice.replace('</aside>',extra+'</aside>')
for suffix in ['html','md']:
    p=E/f'数值配置_v1说明.{suffix}';s=p.read_text(encoding='utf-8');archive=O/f'拆分前说明.{suffix}'
    if not archive.exists():shutil.copyfile(p,archive)
    for old,new in replacements.items():s=s.replace(old,new)
    if marker in s:
        a=s.index(marker);b=s.index(end,a)+len(end);s=s[:a]+s[b:]
    if suffix=='html':s=s.replace('<body>','<body>'+notice,1)
    else:s=marker+'\n'+body_e+'\n'+end+'\n\n'+s
    p.write_text(s,encoding='utf-8')
top=f'''# 3791星璃老虎机／3740多倍券：唯一接手入口

当前看[数值配置v1 HTML](数值配置_v1_1502/数值配置_v1说明.html)／[独立配置MR接管](数值配置_v1_1502/配置MR拆分/README.md)。

**当前配置MR [!5228]({url})，WIP、目标dev_festival，提交`{sha}`；仅30个gdconfig文件。主507／每日508已登记。兑换21档＝16基础＋5返场卡，数值保持约500/800两皮及原箱均值；新WT全量导表exit0。**

客户端界面、美术和代码由Claude linkang-ed负责；旧504/505和协议tag81均存在并行占用，代码MR须适配新编号并承接eb满级停售与文案。配置与UI key分工见当前接管入口。

!4876尚未关闭；先配置后代码，两个都验收后合。源分支已推并逐SHA验证，目标未合；未部署、未实机录屏，3080排窗仍由leader安排。完整价值与游戏运行未核。

旧0aec/a468混合实现、P2箱来源、先前编译与独立9/10价值复查均保留作历史；不能再把旧WT/ZIP/整包bytes当当前环境安装器。数值详细表、用户已定项、推荐项仍在上面的单文件页。
'''
top=top.replace('!5228',f'!{iid}')
for p,new in [(R/'README.md',top),(E/'README.md','# 当前数值v1：配置／程序分工\n\n'+body_e)]:
    old=p.read_text(encoding='utf-8');backup=O/(('接手入口' if p.parent==R else 'v1入口')+'_拆分前.md')
    if not backup.exists():backup.write_text(old,encoding='utf-8')
    p.write_text(new,encoding='utf-8')
for name in ['决策记录_按模块.md','换皮清单.md']:
    p=E/name;s=p.read_text(encoding='utf-8');tag='<!-- config-mr-split-decision -->'
    if tag not in s:
        title,rest=s.split('\n',1);s=title+'\n\n'+tag+'\n## 当前分工优先于下列历史实现记录\n\n'+body_e+'\n'+rest;p.write_text(s,encoding='utf-8')
    else:
        a=s.index(tag);b=s.index('<!-- p2-exchange-chest-current -->',a)
        s=s[:a]+tag+'\n## 当前分工优先于下列历史实现记录\n\n'+body_e+'\n\n'+s[b:]
        p.write_text(s,encoding='utf-8')
(O/'说明页当前哈希.json').write_text(json.dumps({'path':str(E/'数值配置_v1说明.html'),'sha256':hashlib.sha256((E/'数值配置_v1说明.html').read_bytes()).hexdigest(),'mr':iid,'source_commit':sha,'game_runtime_verified':False},ensure_ascii=False,indent=2),encoding='utf-8')
print('Published config MR boundary and UI key handover; historical evidence retained')
