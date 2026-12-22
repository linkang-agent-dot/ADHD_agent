"""只写KB决策材料和草稿附件；不写产品仓、MR或外部应用。"""
from pathlib import Path
import json,csv,re
from collections import Counter
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
snap=json.loads((HERE/'三分支与MR完整现查.json').read_text(encoding='utf-8'))
source=snap['MR5466']['Text']
old=json.loads((BASE/'MR与分支核对_20261112/16语每日文案_改前改后_草稿.json').read_text(encoding='utf-8'))['records']
oldmap={(r['language'],r['target']):r['after_draft'] for r in old}
prefix=json.loads((BASE/'任务名每日化_20261112/变更说明.json').read_text(encoding='utf-8'))['languages']
suffix={'cn':'每日刷新','en':'resets daily','sp':'se reinicia a diario','fr':'réinitialisation quotidienne','id':'direset setiap hari','de':'wird täglich zurückgesetzt','kr':'매일 초기화','zh':'每日刷新','ru':'сброс ежедневно','ua':'щоденне скидання','jp':'毎日リセット','it':'si azzera ogni giorno','pl':'reset codziennie','po':'reinicia diariamente','tr':'her gün sıfırlanır','th':'รีเซ็ตทุกวัน'}
neutral={
 'cn':['航海充值礼','黑五充值礼'],'en':['Voyage Top-Up Rewards','Black Friday Top-Up Rewards'],
 'sp':['Recompensas de recarga de Travesía','Recompensas de recarga del Black Friday'],
 'fr':['Récompenses de recharge du Voyage','Récompenses de recharge du Black Friday'],
 'id':['Hadiah Isi Ulang Pelayaran','Hadiah Isi Ulang Black Friday'],
 'de':['Reise-Aufladebelohnungen','Black-Friday-Aufladebelohnungen'],
 'kr':['항해 충전 보상','블랙 프라이데이 충전 보상'],'zh':['航海儲值禮','黑五儲值禮'],
 'ru':['Награды за пополнение плавания','Награды за пополнение Чёрной пятницы'],
 'ua':['Нагороди за поповнення плавання','Нагороди за поповнення Чорної п’ятниці'],
 'jp':['航海チャージ報酬','ブラックフライデーチャージ報酬'],
 'it':['Ricompense ricarica del Viaggio','Ricompense ricarica del Black Friday'],
 'pl':['Nagrody za doładowanie Rejsu','Nagrody za doładowanie Black Friday'],
 'po':['Recompensas de recarga da Viagem','Recompensas de recarga da Black Friday'],
 'tr':['Yolculuk Yükleme Ödülleri','Kara Cuma Yükleme Ödülleri'],
 'th':['รางวัลเติมเงินการเดินเรือ','รางวัลเติมเงินแบล็กฟรายเดย์'],
}
records=[]
for lang in prefix:
 for scheme in ['A','B','C']:
  for ident,index,theme in [('100653',0,'航海'),('100652',1,'黑五')]:
   daily_id='103911' if ident=='100653' else '103912'
   if scheme=='C':
    titlekey='TXT_ActvOnline_ActvName_'+ident
    title=oldmap[lang,theme+'宿主标题']
    desckey='TXT_ActvOnline_ActvDesc_'+ident
    desc=oldmap[lang,'混合页备用描述']
    scope='纯文案备选：只改当前页面标题/描述，列表行名保持中性；旧客户端可读既有Text，不新增UI分区'
   else:
    titlekey='TXT_ActvOnline_ActvName_'+ident
    title=source[titlekey][lang] if scheme=='A' else neutral[lang][index]
    desckey='TXT_ActvOnline_ActvDesc_'+ident
    desc=oldmap[lang,'混合页备用描述']
    scope='现有每日+累计混排宿主；标题/描述仅供选择，不默认改'
   for label,key,after in [(theme+'标题',titlekey,title),(theme+'描述（含日刷）',desckey,desc)]:
    records.append({'scheme':scheme,'language':lang,'position':label,'reference_key':key,'scope':scope,'before':source[key][lang],'after_draft':after})
  for tt,label,oldtarget in [('901','低档任务119/122','每日低档任务119/122'),('902','积分任务121/123','每日积分任务121/123')]:
   key='TXT_TaskType_EventTxt2_'+tt;before=source[key][lang]
   if scheme=='A':after=prefix[lang].format(before)
   elif scheme=='B':after=before+('（'+suffix[lang]+'）' if lang in ['cn','zh','jp'] else ' ('+suffix[lang]+')')
   else:after=before
   assert Counter(re.findall(r'\{\d+\}',before))==Counter(re.findall(r'\{\d+\}',after))
   records.append({'scheme':scheme,'language':lang,'position':label,'reference_key':key+'（共享来源，不代表允许直接改该key）','scope':('C保持旧客户端列表行名；只改页面/活动名与现有描述' if scheme=='C' else '精确只改这4条名称需逐任务覆盖支持；只改共享Text会影响其他任务'),'before':before,'after_draft':after})
data={'status':'未定稿、仅供业务review、不可直接导入','before_basis':'以新增命名格式前旧客户端所读的共享模板/既有AO文本为改前；df现已含未批准格式支持，详见一页现况','languages':16,'records':records}
(HERE/'中文三套_16语改前改后_待定稿.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
with (HERE/'中文三套_16语改前改后_待定稿.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
text='''# 中文三套候选：16语改前/改后附件（未定稿）

仅供用户选词和范围，不是可直接导入的配置。任务名改前为旧客户端当前共享模板；df已包含被叫停的新增命名支持，不把它当成用户已批准基线。任务901的{0}=购买次数、{1}=动态本地价格，902的{0}=200/500积分；参数原样保留。`reference_key`仅标来源，不表示要全局修改它。

A：保留现有宿主标题，任务名前加每日；描述明确每日刷新与全程累计。
B：宿主标题用中性充值礼，任务名后加每日刷新；描述同A。
C：纯文案备选，当前页面标题用每日充值，描述明确每日与累计两种周期；列表行名不改，不新增UI区域，旧客户端可读已有Text。

标题/描述按leader要求附候选，默认仍只讨论任务名；用户明确选中哪些字段才实施。16语均为草稿，未做母语/新界面字宽验收。中文A/B描述统一采用“每日任务次日刷新；累计档位按活动期间总积分计算。”。

'''
for lang in prefix:
 text+='## '+lang+'\n\n| 套 | 位置 | 改前 | 改后草稿 |\n|---|---|---|---|\n'
 for r in records:
  if r['language']==lang:text+='| '+' | '.join(r[k].replace('|','／').replace('\n',' ') for k in ['scheme','position','before','after_draft'])+' |\n'
 text+='\n'
(HERE/'中文三套_16语改前改后_待定稿.md').write_text(text,encoding='utf-8')
assert len(records)==288
root=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\功能总览_20261111')
approval=json.loads((HERE/'叫停后MR实况.json').read_text(encoding='utf-8-sig'))
page='''# !5466 一页决策稿（叫停后，仅供用户定稿）

**已停止追加代码、配置、提交和推送。源tip `5f36cc3595b8cf38c3d42f2c96b16068a76493d4`。重要状态变化：API现查!5466已于14:45:56（+08:00）合入df，merge=`a757240…`，账号linkang；本窗口未执行merge。原“维持暂不合”前提已变，不自行回退。是否进入构建/发布未核。**

**1．MR与三分支**

| MR | 判断 |
|---|---|
| !5442（merged→dev） | 数值对：每日200→箱1、每日500→勋章1500；原103912“兑换币”描述不对，且没有独立每日任务名。 |
| !5444（merged→dev） | 对：用户选定紫金宝箱及注册链。 |
| !5466（现已merged→df） | 原同步/补包/删错句符合此前要求；**62bd追加的客户端命名支持未经依赖说明和定稿，不应直接落地，现已叫停**。 |

| 分支（本轮固定tip） | 新每日任务/83条Reward/宝箱 | 103912错句 | 新TaskNameFormat代码/4个Text key |
|---|---|---|---|
| dev DEV | 都有，不缺新数值行 | 仍有 | 无 |
| dev_festival DF | 都有 | 已删，日刷句保留 | 已有（来自!5466） |
| master MASTER | 都有，不再是旧快照的“缺新档” | 仍有 | 无 |

相对df，dev/master差的是103912删句及这套尚待批准的命名支持，**不默认要求补未批准代码**。详细MR历史判断沿用[核对报告](C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/MR与分支核对_20261112/先报_MR与三分支结论.md)，其中旧分支快照以本页和[最新快照](C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/待用户定稿_20261112_叫停后/三分支与MR完整现查.json)为准。

**2．中文候选（标题/描述仅供选，不默认扩大“只改任务名”的范围）**

原任务名为“购买1个本地$4.99门槛以上礼包”及“通过节日礼包获取充值积分200/500”；实际价格继续本地化。

| 套 | 任务名 | 标题候选 | 含日刷的描述候选 |
|---|---|---|---|
| A 最小措辞 | 原任务名前加“每日” | 保留航海累充/黑五累充 | 每日任务次日刷新；累计档位按活动期间总积分计算。 |
| B 规则直写 | 原任务名后加“（每日刷新）” | 航海充值礼/黑五充值礼 | 同A，明确两种周期。 |
| C 纯文案备选 | 列表行名保持中性 | 航海每日充值/黑五每日充值 | 同A，明确每日与累计两种周期。 |

**先明确“任务名”指哪里：**截图上方“航海累充/黑五累充”是页面/活动名（100653/100652），直接改已有Text即可；“购买…/通过…”是列表行名（共享901/902模板）。我此前按后者理解才加客户端支持。下方100/400/1000是全程累计，描述须区分周期。**日刷句原在子AO描述，嵌入时未带出，不是!5466删错句时删除。**

附件：[16语三套逐项改前/改后](C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/待用户定稿_20261112_叫停后/中文三套_16语改前改后_待定稿.md) · [CSV](C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/待用户定稿_20261112_叫停后/中文三套_16语改前改后_待定稿.csv)。16语×3套×6项=288项，参数保留，均待定稿；本轮未据此改表。

**3．代码与优先纯文案路径**

62bd改了两处客户端：生成`CActvKvkTaskCfg.TaskNameFormat`本地化getter；`ActivityKvkTaskCondition.GetSubActivityDesc`先生成原名再包格式，仅四行非空。这样保留动态价格和其他累计任务名；但旧客户端没有此读取入口，**需客户端代码与配置一起交付，单发新增Text key不会让旧客户端显示前缀**。这是我选择的实现路线，不是所有日刷说明都必须改代码。

| 路径 | 旧客户端/范围 | 判断 |
|---|---|---|
| 纯文案：改已有页面/活动名与描述Text，中文源同步 | 若“任务名”指上方大标题，这条就是直接改名，旧客户端可生效；列表行仍中性 | 优先考虑C；但是否指这个位置，必须由用户定，不能再替用户解释。 |
| 纯Text：直接改共享901/902列表行名 | 静态影响55条901、210条902（含208条普通累计） | 不能精确只改四条，会误标其他任务，不推荐。不能通过改PreTrace选另一文案槽，因为那会改变计数起点。 |
| 精确四条命名覆盖（已入df，待批准） | 满足只改指定任务名；需客户端更新 | 若用户接受依赖再选词；新名字/长文本/语言切换仍未实机。 |

**待用户定：改页面/活动名还是四条列表行名、选词及是否接受客户端依赖。** 若拒绝客户端依赖，定稿后再由leader明确撤出未批准代码和纯文案范围；当前不先revert、不再push。原MR已merged，后续承载及发布处理也需leader按现状明确，本窗不自行开新MR/回退主线。此前认可三图不包含这次新命名代码，不能当其验收。
'''
page=page.replace('DEV',snap['dev']['sha'][:11]).replace(' DF ', ' '+snap['dev_festival']['sha'][:11]+' ').replace('MASTER',snap['master']['sha'][:11])
dest=root/'5466_待定稿_一页决策稿_20261112.md';dest.write_text(page,encoding='utf-8')
(HERE/'README.md').write_text('唯一决策入口：['+dest.name+']('+str(dest).replace('\\','/')+')\n\n当前仅KB草稿。!5466已被合入df，本窗没有执行merge；停止一切源码/配置/MR写入，等用户定稿及leader确认后续承载方式。\n',encoding='utf-8')
print(json.dumps({'decision_page':str(dest),'draft_records':len(records),'languages':16,'status':'stopped, pending user decision','mr_current_state':approval['state']},ensure_ascii=False))
