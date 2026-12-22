"""最终报告入口：基础章节 + 本轮补查随机礼包与明确分母。"""
import build_report as R

random=R.J('random_bait')
s=next(s for s in R.sections if s['key']=='compare')
rows=[]
for p in R.PER:
    for i,x3_bait in [(72,100),(73,250),(74,500)]:
        tpl=str(2013450000+i)
        ds=[r for r in random if r['p']==p and r['tpl']==tpl]
        n=sum(r['events'] for r in ds);q=sum(r['qty'] for r in ds)
        avg=q/n
        rows.append([p,tpl,4903082+i-72,min(r['qty_per_event'] for r in ds),max(r['qty_per_event'] for r in ds),R.num(avg,2),x3_bait,R.pct(1-x3_bait/avg),n])
R.tab(s,['期次','P2随机SKU','X3礼包','P2实得最小','P2实得最大','P2每笔实得均量','X3固定鱼饵','相对旧均量减少','样本到账笔数'],rows,
      note='窗口：春节2026-01-20～01-27（147观察服）、深海2026-06-24～07-01（143观察服）。只看成功到账的鱼饵11112833，reason=iap_pack/inner_iap_pack，按模板精确归类；原始41个数量桶在random_bait.json。这是实际数量分布，不把现成iap_items中的众数误当固定投放。X3钻石/VIP等附赠另列，不能仅凭饵量差断言总礼包价值下降。',
      title='补查发现：P2三档随机饵量浮动，X3三档固定')
R.paragraph(s,'因此X3不是全量照搬P2的付费鱼饵产出：三档随机包直接鱼饵比两期各自实际均量约少28%～57%。这里只指出差异，不认定是故意削量还是搬运遗漏，不擅自改回。礼包总价值还要连同X3附赠钻石/VIP评估。')

for section in R.sections:
    if section['key'] in ['activity','rods','budget','appendix']:
        section['intro']+=' 历史统计窗口：春节2026-01-20～01-27（147观察服）、深海2026-06-24～07-01（143观察服）；X3配置基线114838bf63f。'
first=next(s for s in R.sections if s['key']=='revenue')['blocks'][0]
for row in first['rows']:
    p=row[0];row[-1]=R.pct(R.pm[p]['buyers']/R.pm[p]['users'])
first['note']='分母：付费玩家付费率、付费玩家ARPU使用同窗全部游戏买家，春节N=4,637，深海N=4,066。参与者购买比例仅用确实钓鱼的买家1,417 / 1,580，分母12,270 / 9,622；总买家1,419 / 1,581另含2 / 1名未耗饵买家，其收入差额$136.93 / $1.99。'

from design_v2_report import add
add(R)

if __name__=='__main__':R.main()
