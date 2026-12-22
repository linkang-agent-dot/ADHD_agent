"""Replace report's daily proposal with source-first reskin; game GUI untouched."""
from pathlib import Path
import json,hashlib,markdown
from bs4 import BeautifulSoup
import render_fishing_with_daily_20261109 as previous
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/每日礼包_案例换皮_2001'
def report(d):
 rows='\n'.join(f'| ${p:.2f} | 当日首个单笔达到$4.99的购买 | 铲子×5 | 鱼饵×5 | 1次/日，各价位共享，不按购买包数叠加 |' for p in [4.99,9.99,19.99,49.99,99.99])
 ids='\n'.join(f'| {x["table"]}.{x["column"]} | {x["candidate"]} | dev / dev_festival / dev_festival_11 / qa均未占用 |' for x in d['candidate_ids'])
 refs='\n'.join(f'- `{k}`：`{v}`' for k,v in d['branches'].items())
 return f'''## 每日礼包：照!5082现成案例换皮（当前提案）

**先克隆机制：每日首次单笔买任意≥$4.99礼包后，额外领5鱼饵；每天最多一次，7天最多35饵。**不新增礼包售价，不额外收一次钱，不把$99.99购买10包算成10份每日奖励。之前“十SKU加20%／减钻换饵”保留历史备选，本案不自动叠加。

### 克隆源查清：103913只有一个门槛

源[!5082]({d['source_mr']}) merge `{d['source_commit']}`：`AO103913（Type39）→Content3911→ActvKvkTask行120→Reward15720006→打捞铲8501001×5`。Task901、Count1、Parameter1=105（PackPrice105=$4.99）。它不是Type29五日连买；没有一个“103913专属Pack”。源嵌入行17把它放在Type5父页101048之下。

钓鱼版原样保留单笔门槛、每日一次、次日刷新和达标未领邮件兜底，只将奖励换成鱼饵9201070，并换标题、说明和图标。客户端/服务端现役`ActivityKvkTaskCondition.OnDayUpdate→RefreshActivities(true)`会寄出已完成未领取奖励，然后清当日进度并重建任务；沿用此流程，不能另做登录即给或累充凑$4.99。

### 逐档对照：不是五个递增奖励档

| 实际购买档 | 判定 | 源额外内容 | 钓鱼版额外内容 | 上限 |
| --- | --- | --- | --- | --- |
{rows}

低于$4.99的单笔不触发，两个$2.99相加也不触发；同一天买$4.99再买$99.99仍只一份。BP$9.99若同期开启并在当日购买，沿“任意合格礼包”规则计入；不新增BP购买第二份，也不承诺BP能每天重复买。免费玩家0份；每天有合格购买的玩家一周7份、直接多35条可钓次数。实际首获返饵、目标轮数与拼图格要逐批联算，不能把35饵直接说成35次目标命中。

### 两边单价：等价换皮与真实收益分账

| 口径 | 海妖铲 | 钓鱼饵 | 用途 |
| --- | --- | --- | --- |
| 同档入口毛成本 | 源Pack208504：$9.99/50铲＝$0.1998/铲 | 基础表5、Pack4903078：$9.99/50饵＝$0.1998/饵 | 5铲×.1998/.1998＝5饵，入口预算$0.999不变 |
| 钓鱼实际玩出价值 | 源挖孔单铲完整EV未在本案同口径重算 | 基础表4：免费竿约$0.256691/饵；已定最高竿约$0.392389/饵 | 5饵约$1.28346／$1.96195；1鱼币仍$.048 |
| 再提高一档的备选 | 原5铲对应入口预算$0.999 | 6饵入口预算$1.1988，7天42饵 | 比等价5饵多20%赠礼预算，不能自动称同ROI，暂不主推 |

毛成本包含整包售价，包里还有5000钻和VIP道具50个；**不把它当剥离钻石后的净价或完整活动ROI**。等价换皮保持的是同档入口数量预算，不是已证明两玩法最终ROI一样。真实EV按基础表引用，不再以入口价格抹掉鱼竿、首返、目标、拼图差异。源挖孔EV与全部联动核完前，最终ROI对齐仍不放行。

活跃提升先来自新增每日额外35饵；若同时采用此前专属$4.99包25→30饵的提案，两者合计直接多70饵/7天（35＋35），但旧提案尚未确认。**不能沿用上一版“加20%仍不跨拼图满奖”的结论**：本案新增35饵后可能跨400阈值，必须把每日付费发生日、奖励领取和拼图一起重放。避免为凑“再上调”把5→6和旧包＋20%两次增加静默叠上。

### 3731每日P1/P2：保留现成案例作参考

| 案例 | 档位与价格 | 原内容 | 本次处理 |
| --- | --- | --- | --- |
| P1 AO103015/3011，800050~54 | 5个SKU各$4.99、逐日解锁各限1 | 每包20钥匙＋10罗盘＋2500钻＋VIP2022×25；买齐100钥匙 | 参考五日连买结构，不把它混成每日额外奖；本案不改 |
| P2 AO103016/3012，800055~59 | 同上 | 每包15铲＋25饵＋10罗盘＋2500钻＋VIP2022×25；买齐75铲＋125饵 | 作为既有同期开包对照，本案不改共享40529/40629 |
| P3 AO103017/3013 | 纯英雄版 | 已定英雄材料 | 不改；不拿P3覆盖钓鱼礼包 |

若后续要单独克隆Type29钓鱼族，先确认实际同开排期，再对其中铲子等价换饵并独立建Reward/Pack；这是另一个模块，不能把本案5饵额外奖塞进某个包Content、导致购买两边各发一次。本次只克隆首选103913，不从零设计第二套五日礼包。

### 需要新增／修改的配置（候选未占号）

| 表及字段 | 候选号 | 本次查重 |
| --- | --- | --- |
{ids}

已fetch后按以上四个远端分支的实际快照检查**行ID和业务组**，28项均未占用；不是占号承诺，43落地前须再查一次。快照：

{refs}

具体落点：新AO103920（Type39、Content3920、TopResource9201070；其余门槛/刷新沿源）；任务行130（Group3920、901/1/105、Reward82062480）；Reward行41009500（RewardID82062480、Item9201070、Num5）。**Pack新增0、修改0，PackPrice新增0、修改0**；复用既有购买事件，不改共享15720006，否则会把挖孔奖励也改掉。

Embedded候选行31：建议父页用现役Type5 `10072109 每日补给`，子103920，Sort0/HideChildEntry1，保持与源“Type5父页嵌Type39”同结构；43先实机确认该父页有相同嵌入呈现，再隐藏子入口。若不支持则保留独立入口，不写钓鱼ID特判。Schedule候选10810：MainActvID10072106、ActvID103920，同主活动起止，沿源DurationType2/StartTime0；确认父/子活动同窗才能计数，不能单靠AO TimeController0认为已部署。等级先沿源6~99，若要与钓鱼Lv5统一另列修改，不静默降门槛。

### 现成素材替换清单（不新做界面）

| 位置 | 源 | 钓鱼版与验证 |
| --- | --- | --- |
| 奖励、顶部资源 | 8501001；铲图标`DK_img_Activity_digkey_icon_shovel` | Item换9201070；现役鱼饵`DK_FishingGame_P2_151104010`／底`DK_FishingGame_P2_15112563`，按Item自动取，不复制铲图 |
| AO入口／嵌入页签 | `DK_img_research_icon10` | 沿钓鱼每日补给现役`DK_FishingGame_Tab_tasks_20261016`；隐藏独立入口后仍验页签 |
| 顶图 | `DK_img_research_bg8`，不是配置上明确命名的海妖图 | 钓鱼现成候选`DK_FishingGame_Head_BattlePass_20261102`（AO10072107已用）；Type39裁切/比例需43实机核，不能仅换DK就宣称适配通过 |
| 研究通用控件／日历底板 | 原Type39通用模板、`DK_img_calendar_arrow_1` | 复用控件，不重做界面；通用底板可保留，含铲/海妖主题的实际图必须换上述钓鱼现成件 |
| 标题与描述 | 每日豪礼／领取打捞铲好礼 | “钓鱼每日豪礼”“每日首次单笔购买任意$4.99及以上礼包，额外领取鱼饵×5；次日刷新。”按正常Text/i18n流程接入 |

本案只查配置与给方案，未改客户端GUI或资源；“现役DK在配置里有引用”不等于本案已经过实机适配。43确认方案后验购买一次、同日多买、跨日刷新、未领邮件、每日饵入账、首返/三目标/拼图消费、嵌入和顶图；再进钓鱼MR。

**当前为案例换皮提案完成，最终ROI/叠加方案/实机验收未放行。未改TSV、游戏代码、资源、导表或部署。**
'''
def main():
 d=json.loads((OUT/'换皮源与ID查重.json').read_text(encoding='utf-8'));md=report(d);previous.main()
 path=ROOT/'正式值_给98_20261109.html';soup=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser');article=soup.select_one('#panel-daily');article.clear()
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 body_html=str(body)
 article.append(body)
 currency=(ROOT/'收口_20261109/鱼币单价_口径纠正_2003.md').read_text(encoding='utf-8')
 ref=ROOT.parent/'第3包_20261030/接手_20261105/数值配置_v1_1502/数值配置_v1说明.html'
 assert ref.is_file()
 currency=currency.replace('../../第3包_20261030/接手_20261105/数值配置_v1_1502/数值配置_v1说明.html',ref.as_uri())
 note=BeautifulSoup(markdown.markdown(currency,extensions=['tables']),'html.parser')
 soup.select_one('#panel-basis h2').insert_after(note)
 for p in soup.select('header p'):
  if '新增每日礼包' in p.get_text():p.string='每日礼包改为首选!5082现成案例：每日合格单笔后额外领5饵；旧20%换材只留历史。本案未叠入基线路径，未改配置。'
 data=soup.select_one('#fishing-daily-combined');combined=json.loads(data.string);combined['daily_previous']=combined.pop('daily');combined['daily_clone']=d;data['id']='fishing-daily-clone-combined';data.string=json.dumps(combined,ensure_ascii=False).replace('</',r'<\/')
 html=str(soup);path.write_text(html,encoding='utf-8');(OUT/'钓鱼数值_含案例换皮_审稿.html').write_text(html,encoding='utf-8')
 old=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8');start=old.index('## 每日礼包（活跃增强提案）');end=old.index('\n\n## ',start+5);new=old[:start]+md+old[end:]
 pos=new.index('\n\n',new.index('## '))+2;new=new[:pos]+currency+'\n\n'+new[pos:]
 (ROOT/'正式值_给98_20261109.md').write_text(new,encoding='utf-8');(OUT/'换皮方案.md').write_text(md,encoding='utf-8')
 css=soup.style.string;solo='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼每日礼包案例换皮</title><style>'+css+'</style><main><article>'+body_html+'</article></main><script id="fishing-daily-clone-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>'
 (OUT/'每日礼包_案例换皮_单文件.html').write_text(solo,encoding='utf-8');meta={'html_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'换皮源与ID查重.json').read_bytes()).hexdigest(),'standalone_sha256':hashlib.sha256((OUT/'每日礼包_案例换皮_单文件.html').read_bytes()).hexdigest()};(OUT/'生成记录.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(json.dumps(meta))
if __name__=='__main__':main()
