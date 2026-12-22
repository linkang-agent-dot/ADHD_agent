"""Record the user's confirmed numbers and the narrowly scoped recovery correction."""
from pathlib import Path
import json,markdown
R=Path(__file__).resolve().parents[1];D=R/'数值确认与回收核对_20261106'
main=R/'数值配置_v1_1502/数值配置_v1说明.md';hp=main.with_suffix('.html')
md=main.read_text(encoding='utf-8');ht=hp.read_text(encoding='utf-8')
start=md.index('### 到期回收');end=md.index('\n## ',start+3);old=md[start:end].strip()
new='''### 到期回收

**用户11-06确认：当前数值先这样，不补每抽额外固定1枚兑换币。** 这里继续按现行5478.445勋章/1000抽、单抽$0.70330736计算，不把福箱的固定1枚移植进来。

|道具|本期结束处理|实际引用与区别|
|---|---|---|
|星璃老虎机币3791001|每1币补1钻石1002|R2100；入场道具|
|星璃纪念勋章3791002|每1枚补1分钟通用加速11001|R82062012；与本店1勋章换1分钟的不限次档相同|
|未开星璃兑换币宝箱3791003|按原本地方案每1箱补1钻|R2100；单列保守兜底，不按均值7勋章赔7钻，不把它误称入场券|
|星璃养成资源箱3791005|不回收，活动后仍可开|不添加到ItemRecycle|
|星璃美酒双倍券3791004|不新增钻石/加速补偿|对应购买资格结束；失效与残留清理仍待实际程序验收|

已读周年/万圣兑换币误赔事故X3NEW-3673及11-04新规则：**绝不把勋章接到R2022（每个100钻）**，也不因福箱旧钥匙曾配100钻就复制。共享R2100/R82062012内容不改，只引用。

预购D14链106911→Chain876→Pack19406→Reward379803，实际给75枚老虎机币和5枚万能传奇信物。已在本地106911补两处引用：ItemRecycle追加3791001,2100；ExpiredItemReplace追加3791001,1,2100。保留原230015回收及1242过期替换引用，信物奖励不变。主动晚领和结束补发中的75币都应替换成75钻，避免X3NEW-3729那种“背包回收了、补发又塞回过期币”。

回收链静态核实：背包先成功扣币再发补偿；结束补发按本AO映射转换附件。预购与老虎机必须同服、同一实际结束秒（业务结束日12-06），不允许预购/BP/累充提前关闭并清掉仍可使用的币；实际SID/秒及在线/离线/重登/晚领由leader排环境验证。未在抢购101051每小场关闭时挂全背包回收。

敞口按实际剩余量计算：N枚勋章只补N分钟，不是N×100钻；1万枚勋章就是1万分钟。预购D14每号限1份，本次币项最多75钻/号，不能把伴生信物也当回收币。当前未上线，无真实期末持有量/人数，不虚构总发行。只按本方案已列渠道，七天主链9982＋抢购6750＋已有预购75＝16807币（拜访已取消）；每耗币最极端可得40勋章，另计阶段180/每日最多175，逐物品互斥上界为672635分钟，不是实际人均或真实余额，也不是所有来源/支付回调的运行硬顶。

本轮只补预购两格，不改变已确认奖池、箱内34.5%技能书/0.5%信物、2500/4000皮肤门槛、兑换价格或供币数。共享环境、合并和部署均未操作。'''
old_html=markdown.markdown(old,extensions=['tables']);new_html=markdown.markdown(new,extensions=['tables'])
assert ht.count(old_html)==1,ht.count(old_html)
(D/'数值说明_回收更新前.md').write_text(md,encoding='utf-8');(D/'数值说明_回收更新前.html').write_text(ht,encoding='utf-8')
main.write_text(md[:start]+new+'\n'+md[end:],encoding='utf-8');hp.write_text(ht.replace(old_html,new_html,1),encoding='utf-8')
report='# 数值确认与回收核对\n\n'+new+'\n\n依据和改前备份见同目录回收核对与差量.json；导表与独立只读差量复核分别留回执，不能把静态配置正确冒充实际结算通过。\n'
(D/'README.md').write_text(report,encoding='utf-8')
css='body{max-width:1100px;margin:32px auto;padding:0 25px;font:17px/1.7 sans-serif;color:#132d47;background:#faf7ef}table{border-collapse:collapse;width:100%;margin:20px 0}td,th{border:1px solid #d1c4ac;padding:10px;text-align:left}th{background:#e9dfcd}h1,h3{color:#7d541e}'
(D/'回收核对.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>老虎机数值确认与回收核对</title><style>'+css+'</style><body>'+markdown.markdown(report,extensions=['tables'])+'</body></html>',encoding='utf-8')
for p,rel in [(R/'README.md','数值确认与回收核对_20261106/README.md'),(R/'数值配置_v1_1502/README.md','../数值确认与回收核对_20261106/README.md')]:
 s=p.read_text(encoding='utf-8');first,rest=s.split('\n',1);mark='<!-- user-confirmed-no-fixed-medal -->';assert mark not in s
 note=mark+'\n## 用户已确认：数值先保留，不补固定1；回收已按新规则核对\n\n奖池/箱内概率/门槛/兑换价格保持当前版本，不额外加每抽固定1勋章。勋章回1分钟加速、入场币回1钻；另补预购D14过期领取与结束补发的老虎机币替换两格。[确认记录与回收证据]('+rel+')。实际同服同结束秒及在线/离线结算仍待环境，未推不合。\n\n'
 p.write_text(first+'\n\n'+note+rest.lstrip('\n'),encoding='utf-8')
p=R/'数值配置_v1_1502/决策记录_按模块.md';s=p.read_text(encoding='utf-8');first,rest=s.split('\n',1)
note='''## 本轮数值确认与回收：不补固定1

用户原话“**不用补这块，就这样；数值先这样吧，我觉得没问题了，回收记得对齐一下，兑换币回收一定要看看踩坑记录**”。本期老虎机不增加每抽固定1勋章，之前发给leader的补固定1建议已明确撤销；保留主池每币5478.445/1000抽及$0.70330736。技能书34.5%、箱内信物0.5%作为当前数值确认，数值确认不等于GUI/部署/全活动ROI验收。回收遵11-04分类，兑换币按1分钟加速、抽奖币按1钻；发现预购D14晚领及结束补发缺少老虎机币映射，仅补106911两格，保留伴生信物和其它原引用，不改共享Reward。需同服同结束秒，避免提前清币。详见[回收核对](../数值确认与回收核对_20261106/README.md)。

'''
p.write_text(first+'\n\n'+note+rest.lstrip('\n'),encoding='utf-8')
p=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');s=p.read_text(encoding='utf-8');key='X3星璃老虎机随机养成箱数值确认'
assert key not in s
s+='\n- **'+key+'** → 四线随机箱保$1.60/箱，技能书34.5%/传奇信物0.5%/金属17.5%/木板13.5%/海妖14%/加速20%；同舟碎片按用户$1/片，两同2/三同6；本期不补每抽固定1兑换币。对比福箱须分主池直接与箱内产出、兑换价/数量/限购及产币速度；回收勋章1分钟、入场币1钻，检查跨AO晚领/补发和同结束秒。数值稿已确认，实机/GUI/部署另验。入口=`'+str(D/'README.md')+'`。（2026-11-06 用户“数值先这样…没问题”）\n'
p.write_text(s,encoding='utf-8')
print('当前数值确认、回收主体表、接手入口和成功配方已更新。')
