# -*- coding: utf-8 -*-
import json, csv, io, shutil, os

OUT = r'C:\ADHD_agent\KB\产出-补发邮件\X3'
rows = json.load(open(r'C:\ADHD_agent\KB\_自动流水\X3尼罗榜补发\_work\tickets_2750.json', encoding='utf-8'))

TIERS = [(1,1,30481,1,30),(2,2,30482,1,25),(3,3,30483,1,20),(4,5,30484,0,15),
         (6,10,30485,0,11),(11,20,30486,0,7),(21,50,30487,0,5),(51,100,30488,0,3)]
def tier(r):
    for lo,hi,rid,skin,hrs in TIERS:
        if lo<=r<=hi: return rid,skin,hrs
    return None

# 边界同分全收：若第100名分数在101+还有并列则一并纳入
cut = rows[99]['tickets']
n = 100
while n < len(rows) and rows[n]['tickets'] == cut:
    n += 1
top = rows[:n]
print(f'第100名票数={cut} 第101名票数={rows[100]["tickets"]} → 实际纳入 {n} 人')

# 内部档位边界同分情况（仅记录，排序沿用游戏口径：分降序/last_t升序）
for b in (3,5,10,20,50):
    if b < len(rows) and rows[b-1]['tickets'] == rows[b]['tickets']:
        print(f'  档位边界 {b}/{b+1} 同分 {rows[b]["tickets"]}：{rows[b-1]["user_id"]} vs {rows[b]["user_id"]}')

skin_owner = {'2680910', '2682889'}

detail, csv_rows = [], []
tot = {'skin':0, 'hrs':0}
for i, r in enumerate(top, 1):
    rid, skin, hrs = tier(i)
    items = ([f'5302301*1'] if skin else []) + [f'11014*{hrs}', f'11024*{hrs}', f'11034*{hrs}']
    csv_rows.append(['2750', r['user_id'], '[' + ', '.join(items) + ']', '', '', ''])
    tot['skin'] += skin; tot['hrs'] += hrs
    detail.append({'名次':i,'玩家ID':r['user_id'],'积分(抽奖次数)':r['tickets'],'RewardID':rid,
                   '皮肤5302301':skin,'建造11014':hrs,'招募11024':hrs,'研究11034':hrs,
                   '已有皮肤(将折10000钻)':'是' if (skin and r['user_id'] in skin_owner) else '',
                   '首次抽奖':r['first_t'],'末次抽奖':r['last_t']})

# 1) 奖励导入 CSV：GBK / CRLF / 无表头
buf = io.StringIO(newline='')
w = csv.writer(buf, lineterminator='\r\n')
w.writerows(csv_rows)
p_reward = os.path.join(OUT, '2026-09-16_尼罗榜169漏发_2750_奖励导入.csv')
open(p_reward, 'wb').write(buf.getvalue().encode('gbk'))

# 2) 人看的名单 CSV：UTF-8-BOM
p_list = os.path.join(OUT, '2026-09-16_尼罗转盘榜169结算漏发_2750服Top100_补发名单.csv')
with open(p_list, 'w', encoding='utf-8-sig', newline='') as f:
    dw = csv.DictWriter(f, fieldnames=list(detail[0]))
    dw.writeheader(); dw.writerows(detail)

# 3) 多语言 content：与 2740 完全一致（文案与服号无关）
p_src = os.path.join(OUT, '2026-09-15_尼罗榜169漏发_多语言content.json')
p_content = os.path.join(OUT, '2026-09-16_尼罗榜169漏发_2750_多语言content.json')
shutil.copyfile(p_src, p_content)

print('人数', len(csv_rows), '| 皮肤', tot['skin'], '| 三种加速各', tot['hrs'], '小时')
print('已有皮肤将折钻:', [d['玩家ID'] for d in detail if d['已有皮肤(将折10000钻)']])
b = open(p_reward,'rb').read()
print('reward csv bytes', len(b), 'rows', b.count(b'\r\n'))
print(p_reward); print(p_list); print(p_content)
