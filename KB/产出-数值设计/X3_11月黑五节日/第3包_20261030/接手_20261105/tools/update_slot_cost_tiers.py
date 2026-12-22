"""Publish the no-visit three-tier comparison and restore the visit to its box source."""
from pathlib import Path
import csv,io,json,subprocess,datetime,html,hashlib

R=Path(__file__).resolve().parents[1]
D=R/'单抽成本_三档_不含拜访'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current'],text=True).strip()=='feature/bf-slot-v1-df-20261105'
data=json.loads((D/'测算.json').read_text(encoding='utf-8'))
rel='gdconfig/tsv/ActvVisitPack__ActvVisitPack.tsv'
p=W/rel
raw=p.read_bytes()
source=subprocess.check_output(['git','-C',str(W),'show','origin/dev_festival:'+rel])
def table(blob):
 a=list(csv.reader(io.StringIO(blob.decode('utf-8')),delimiter='\t'))
 return a[5],{r[0]:dict(zip(a[5],r)) for r in a[6:] if r and r[0]}
h,local=table(raw);_,origin=table(source)
assert origin['5610']['StageReward']=='10' and origin['5610']['InvationReward']=='2098'
assert local['5610']['StageReward']=='3791' and local['5610']['InvationReward']=='379801'
# Existing box outputs must still be keys locally: AO -> visit -> existing rewards.
rp=W/'gdconfig/tsv/Reward__Reward.tsv'
_,rewards=table(rp.read_bytes())
for group in ['2097','2098']:
 found=[r for r in rewards.values() if r['RewardID']==group]
 assert found and all(r['ItemID']=='1242' for r in found)
(D/'ActvVisitPack_修改前.tsv').write_bytes(raw)
lines=raw.decode('utf-8').splitlines(keepends=True);changed=0
for n,line in enumerate(lines):
 if line.startswith('5610\t'):
  end='\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
  cells=line.rstrip('\r\n').split('\t')
  for k in ['StageReward','InvationReward']:cells[h.index(k)]=origin['5610'][k]
  lines[n]='\t'.join(cells)+end;changed+=1
assert changed==1
new=''.join(lines).encode('utf-8');p.write_bytes(new)
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'user_decision':'拜访只在福箱期，老虎机期不做','path':rel,'row':'5610','changes':{'StageReward':['3791','10'],'InvationReward':['379801','2098']},'source_ref':subprocess.check_output(['git','-C',str(W),'rev-parse','origin/dev_festival'],text=True).strip(),'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(new).hexdigest(),'scope':'Only restore two links; unused slot-specific reward groups retained, no record deletion. Schedule/iGame owner must remove W3 visit and keep box period.'}
(D/'拜访恢复福箱_配置回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
rows=[]
labels={'pure':'纯锚点：只计直购币','cum':'直购＋累充','bp_cum':'直购＋双BP＋累充'}
for key,label in labels.items():
 vals=data['recommendation_A_no_visit'][key]
 vals=[r for r in vals if r['budget_USD'] in [500,800,2000]]
 rows.append('|'+label+'|'+'|'.join(f"${r['USD_per_coin']:.4f}/币（{r['coins']}币，实付${r['cash_USD']:.2f}）" for r in vals)+'|')
md='''# 单抽成本：纯锚点／带累充／带BP与累充

用户已定：**拜访只放福箱期，老虎机期不做拜访**。所有新表剔除拜访供币，旧文含拜访的价格仅作历史，不再用作当前报价。

## 同一版本的三档成本

下表统一使用“补BP与累充、主链/抢购给币减少20%”推荐草案；**尚未合入当前基座**。纯锚点约$0.25/币；当前基座未削减给币，仍约$0.20/币，不能混成同一条价格曲线。

每币现金成本＝该路线全部实付÷获得的星璃老虎机币（3791001）。不含拜访、预购和每日免费7币；第三档计入高级BP$9.99＋至尊BP$19.99，按实际等级领取，含BP免费轨。钻石、VIP及BP其他实物不从现金分子扣价。累计充值是同一笔付费触发的返币，不再重复收费。

|同一推荐草案的供币口径|约$500预算|约$800预算|约$2000预算|
|---|---|---|---|
'''+ '\n'.join(rows)+'''

约$500档的币量拆分：纯直购2000；带累充2000＋332＝2332；带双BP1880＋332＋224＝2436。第三档先花$29.98买双BP，故直购币相应减少，不能在2000币上白加224币。

**低预算BP未满级时不一定更便宜**：约$50预算，不买BP带累充是$49.90/240币＝$0.2079/币；硬买双BP时只到2级，$49.94/146币＝$0.3421/币，其他BP实物单列。

## 去掉拜访后的皮肤采购价格

以下另计正常七日免费7币，仍不计拜访/旧预购；包含合法主链、六场抢购及声明的累充/BP来源。没有拜访随机后，这里不再把P50/P90作为不同的拿皮价格。

|版本|普通皮5304403，2500耗币|私密皮5304405，4000耗币|
|---|---:|---:|
|当前基座，无BP和专属累充|$499.67|$799.62|
|推荐草案，仅直购＋累充，不领BP|$544.64|$844.59|
|推荐草案，直购＋BP＋累充，选最省购轨|$514.65|$814.60|

用户约$500/$800的目标不变，但原推荐草案依赖拜访，删掉后目前高约$15。后续应在累充或货架中重新分配缺口，**本轮未擅改累充档数、币量或皮肤门槛**。

## 当前配置和排期

本地WT的ActvVisitPack5610已恢复dev_festival原福箱引用：StageReward=10、InvationReward=2098，对应Reward2097/2098发黑五钥匙1242；原老虎机专属奖励组保留为未接入历史，不删除共享记录。AO105609排期由leader统一保留福箱期、去掉W3实例，本窗口未操作共享环境/iGame。

BP两案旧冻结WT及旧含拜访测算保留历史，后续重放必须叠加本次恢复引用和无拜访口径，不能直接按旧草案部署。六图案、新箱、奖池概率与兑换商店不变。

来源：[精确测算与全部现金/币量分解](测算.json)、[拜访两处恢复回执](拜访恢复福箱_配置回执.json)。复用tools/calculate_coin_unit_value.py的procurement/option_arrays/choose，七日合法顺序、六场抢购、全期五款通用包、BP返币反馈固定点；未触发其旧main或旧拜访分布。
'''
(D/'三档单抽成本.md').write_text(md,encoding='utf-8')
# Report HTML is self-contained, with no image or external dependency.
import markdown
body=markdown.markdown(md,extensions=['tables'])
css='body{max-width:1180px;margin:40px auto;padding:0 28px;background:#111827;color:#e5e7eb;font:17px/1.7 sans-serif}h1,h2{color:#f8ce7c}table{border-collapse:collapse;width:100%;margin:20px 0}th,td{border:1px solid #4b5563;padding:10px;text-align:left}th{background:#253047}a{color:#93c5fd}strong{color:#ffdb8b}'
(D/'三档单抽成本.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>老虎机单抽成本·不含拜访</title><style>'+css+'</style><body>'+body+'</body></html>',encoding='utf-8')
marker='<!-- slot-cost-no-visit-20261106 -->'
end='<!-- /slot-cost-no-visit-20261106 -->'
note='''# 当前成本口径：三档拆分，老虎机不做拜访

拜访仅保留福箱期。推荐草案约$500预算：纯锚点$0.2498/币，带累充$0.2143/币，带双BP＋累充$0.2051/币；BP费用已计入。当前基座仍约$0.20/币；推荐草案未选。去掉拜访后，推荐草案两皮最低$514.65/$814.60，约$500/$800目标仍需重分配供币。后文含拜访测算仅作历史。

[最新三档对照与皮肤价格](../单抽成本_三档_不含拜访/三档单抽成本.html)／[MD与口径](../单抽成本_三档_不含拜访/三档单抽成本.md)。
'''
main=R/'数值配置_v1_1502/数值配置_v1说明.md';old=main.read_text(encoding='utf-8');assert marker not in old
main.write_text(marker+'\n'+note+end+'\n\n'+old,encoding='utf-8')
main=main.with_suffix('.html');old=main.read_text(encoding='utf-8');assert marker not in old
import re
banner=marker+'<section style="padding:24px;margin:20px;background:#fff2ce;color:#172131"><h2>最新：三档单抽成本；老虎机不做拜访</h2><p>拜访仅保留福箱期。推荐草案约$500预算：纯锚点$0.2498/币；带累充$0.2143/币；带双BP＋累充$0.2051/币。BP费用已计入。当前基座仍约$0.20/币；推荐草案未选。</p><p>去掉拜访后，推荐草案两皮最低$514.65/$814.60，约$500/$800目标仍需重分配供币。后文含拜访数字仅作历史。</p><a href="../单抽成本_三档_不含拜访/三档单抽成本.html">查看完整三档表和来源</a></section>'+end
new,count=re.subn(r'(<body\b[^>]*>)',lambda m:m.group(1)+banner,old,count=1,flags=re.I);assert count==1;main.write_text(new,encoding='utf-8')
print(json.dumps({'visit_config_changed':receipt['changes'],'report':str(D/'三档单抽成本.html'),'configuration_export':'pending'},ensure_ascii=False))
