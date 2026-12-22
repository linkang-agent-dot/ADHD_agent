import json,html
from pathlib import Path
R=Path(__file__).parent
def load(n):return json.loads((R/(n+'.json')).read_text(encoding='utf-8'))
s=load('stats_summary');r=load('reach_summary');v=load('source_versions');sett=load('settlement_check')
b=s['bf'];h=s['hw']
pct=lambda x:f'{x:.1%}'
money=lambda x:f'${x:,.2f}'
tr=lambda xs:'<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in xs)+'</tr>'
core=''.join(tr([name,ns,money(x['revenue']),x['buyers'],pct(x['penetration']),money(x['arpc']),money(x['arppu'])]) for name,ns,x in [('黑五第一轮',93,b),('万圣第一轮',102,h)])
rank=''.join(tr([name,x['qualified'],money(x['rank_revenue']),pct(x['qualified']/x['payers']),money(x['rank_revenue']/x['payers']),money(x['rank_arppu']),pct(x['rank_share'])]) for name,x in [('黑五第一轮',b),('万圣第一轮',h)])
days=''.join(tr([x['day'],x['visitors'],x['clickers'],x['clicks'],pct(x['rate'])]) for x in r['daily'])
title='第一轮黑五福箱：互动入口触达与排行榜收入'
page=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<style>body{{margin:0;background:#f4f5f7;color:#202a39;font:16px/1.7 system-ui,"Microsoft YaHei",sans-serif}}main{{max-width:1080px;margin:42px auto;padding:0 24px 60px}}h1{{font-size:32px;line-height:1.3}}h2{{margin-top:38px}}.note,small{{color:#607080;font-size:13px}}.bigcon,.vc{{padding:16px 20px;border-left:4px solid #d3a332;background:#fff8df;border-radius:6px}}.vc{{border-color:#557aa4;background:#edf3fa}}table{{width:100%;border-collapse:collapse;background:white;font-size:14px}}th,td{{padding:10px 12px;text-align:left;border-bottom:1px solid #e3e7ed}}th{{background:#e8edf3;white-space:nowrap}}.scroll{{overflow-x:auto}}a{{color:#2b619b}}</style>
<main><h1>{title}</h1><p class="note">2026-11-23 查询。黑五：11-13 08:00—11-23 08:00（北京时间），93服；本轮已结束。</p>
<div class="bigcon">先看 <a href="#reach">互动入口</a>：抽样福箱访客中，{r['clickers']:,}/{r['visitors']:,} 人点过，触达率 {pct(r['rate'])}。再看 <a href="#rank">排行榜</a>：42位达标玩家贡献福箱核心线的75.5%；前20名花费较万圣增6.2%，整体付费面收窄。</div>
<h2 id="reach">互动入口：福箱页“互动预览”</h2><p class="note">模块窗口：11-13 08:00—11-23 08:00，黑五93服对应活动实例7707290246860505093。分母=同窗内在 ui_tape 中实际出现 UIActvCrafting 操作/窗口记录的去重访客 {r['visitors']:,} 人；分子=窗口归属 UIActvCrafting、C行路径以 /BtnInteractPreview 结束的去重玩家。每日按北京时间08:00日切。</p>
<p class="vc">样本里有 {r['clickers']:,} 人点过互动入口，共 {r['clicks']:,} 次，人均 {r['clicks']/r['clickers']:.2f} 次。入口点击率为 {pct(r['rate'])}。这是抽样访客比例，不能直接外推为全服触达人数，也不能当作按钮曝光后的点击率。</p>
<div class="scroll"><table><thead><tr><th>UTC活动日（北京08时起）</th><th>采样福箱访客</th><th>互动入口点击人数</th><th>点击次数</th><th>访客点击率</th></tr></thead><tbody>{days}</tbody></table></div>
<p class="note">分子分母同为 ui_tape 采样组，避免把仅采窗口汇总的另一组放进分母；日志有上传上限，未记录不等于未点击。当前没有入口曝光事件，无法逐访客确认按钮是否已经随DLC显示。视频播放同时可能来自俱乐部，未混作福箱入口点击。没有上一期同一互动入口的可比基线，不能把节日HUD触达拿来比较。</p>
<p class="note">来源：①黑五福箱UITape分析（20261113）；②UIActvCrafting.InteractPreview / HeroClubQtePreviewEntry，按钮不要求拥有皮肤，需配置QTE且非审核服；③reach_aggregate.sql → reach_aggregate.json → reach_summary.json（数仓端直接汇总11行）。</p>
<h2 id="rank">排行榜：头部保住，付费面收窄</h2><p class="note">黑五窗口：11-13 08:00—11-23 08:00，93服；万圣：10-16 15:46—10-26 08:00，102服，都是第一轮完整活动。窗口长度略不同、服数不同，绝对金额仅列规模，主要比较ARPC/ARPPU/比例。分母分别为该窗全游戏付费人数：黑五2572、万圣2361。</p>
<p class="vc">福箱每付费玩家收入（ARPC）从 {money(h['arpc'])} 降至 {money(b['arpc'])}（{pct(b['arpc']/h['arpc']-1)}）；购买率26.2%→18.1%，买家ARPPU反而增长9.8%。下降主要出在买的人减少。</p>
<div class="scroll"><table><thead><tr><th>活动</th><th>服数</th><th>核心线收入</th><th>买家</th><th>付费玩家购买率</th><th>ARPC</th><th>ARPPU</th></tr></thead><tbody>{core}</tbody></table></div>
<p class="note">核心线=6档付费连锁+5档钥匙锚点+2档福箱BP；收入=sum(pay_price)，pay_status=1。限时抢购/省省卡/每日礼包/预购等跨模块钥匙来源未计入核心线，不能称“全部钥匙相关收入”。ARPC分母=窗口全游戏付费人数，ARPPU分母=本行买家。</p>
<p class="vc">上榜门槛2500次，黑五42人达标（万圣51人），占100席的42%。这42人核心线消费 {money(b['rank_revenue'])}，占75.5%，人均 {money(b['rank_arppu'])}。这属于榜上人群消费，不能把全部金额解释为排行榜新增收入。</p>
<div class="scroll"><table><thead><tr><th>活动</th><th>达标玩家</th><th>达标者核心线收入</th><th>占窗口付费玩家</th><th>人群贡献ARPC</th><th>人均核心线消费</th><th>占核心线收入</th></tr></thead><tbody>{rank}</tbody></table></div>
<p class="note">本表分母同上：2572/2361名窗口全游戏付费玩家。人群贡献ARPC=达标者核心线消费÷窗口全游戏付费人数。不是全游戏消费（黑五这42人全游戏消费另为$129131.34）。黑五本服榜未绑定，只有跨服榜2034生效；2035配置存在不等于正在跑。</p>
<p>按开箱积分排序的前20名花费：万圣 {money(h['rank_top20_rev'])} → 黑五 {money(b['rank_top20_rev'])}，增长6.2%；第20名积分7,673→6,683（下降12.9%）。黑五榜首25,640次 / 核心线消费$4,774.25。头部强度更多集中在更靠前的几人，不能据此说整个榜竞争更强。</p>
<p class="note">名次以钥匙消耗累计积分重建，非付费额排序。结算后35位已领取玩家的加速数量指纹与重建名次段全部一致、0处冲突，另7位未观察到领取；领取不是发放。来源：①万圣福箱对比周年两期README；②ActvOnline101047→Crafting1521 / Rank2034，ActivityMeta.Crafting总次数加分；③bf/hw_* SQL及rank_settlement.sql。开场master {v['start']['ref'][:12]} / 收尾master {v['end']['ref'][:12]}，上述绑定一致。</p>
<h2>设计与实际对账</h2><ul><li>互动预览用于让未拥有至尊皮的玩家先体验：已确认玩家主动点入口；是否提升购买，需要对照实验，目前未验证。</li><li>本服榜改4000次保底：本轮达到4000次37人；跨服榜仍保留2500次门槛。两者不能混称排行榜。</li><li>跨服榜用于拉动头部：前20名付费略增，达标人数和整体购买率下降。互动、保底、奖励和其他消费活动同时变化，无法单独归因。</li></ul>
<p class="note">未核：全量入口曝光/点击人数、互动完成率、因互动或排行榜带来的因果增收。不要用宣传CG播放或自动展示视频替代互动入口触达。</p></main></html>'''
(R/'第一轮福箱_互动入口与排行榜.html').write_text(page,encoding='utf-8')
print('WROTE',R/'第一轮福箱_互动入口与排行榜.html')
