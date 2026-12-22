"""Presentation-only item names. Never assigns IDs or changes the numeric model."""
import re
ITEMS={
'3791001':'星璃老虎机币','5304403':'星夜女巫·星璃','5304405':'星夜私语·星璃',
'5304411':'魔法女神赫卡忒·高级皮肤','5304412':'魔法女神赫卡忒·主题头像框',
'82046':'秘法·璀璨冠（头衔）','82047':'秘法·黄金冠（头衔）','82048':'秘法·白银冠（头衔）',
'5304702':'月下猎手·艾琳娜','5304704':'月下私语·艾琳娜',
'19003':'传奇技能书','4302':'养成材料自选宝箱','52003':'万能传奇信物',
'55100':'高级木板','55101':'神秘金属','55102':'保护液','11004':'1小时通用加速',
'1002':'钻石','2022':'100 VIP点数','7002':'异国美酒','1008':'冒险阅历',
'1142':'驯养经验','1143':'渊海秘币','55015':'同舟共济碎片','55004':'航海屏障碎片',
'1057':'航海罗盘','1058':'海神罗盘','1202':'节日航海代币','1074':'随机菜品餐盘',
'166004':'传奇英雄装备宝箱','165905':'英雄装备材料袋','180100':'月下梳妆（纪念卡）',
'15165':'黑帆掠夺者（永久）','15170':'黑帆航迹（永久）','15091':'天际彩飨（永久）',
'81157':'星辉蛋糕城（永久）','81111':'周年庆典（永久）',
'1222':'弹珠造型·路障锥','1223':'弹珠造型·星辉','1224':'弹珠造型·冬青','1225':'弹珠造型·南瓜',
'11116304':'万能英雄碎片·橙色（P2）','11118201':'通用机甲芯片（P2）',
'11119666':'周年庆自选宝箱（P2）','111130223':'月亮球·兑换券（P2）',
'111130224':'机甲核心·升级材料（P2）','111130233':'满月宝箱（P2）',
}
PROPOSAL={'E':'星璃兑换币','H':'星璃大奖核','B':'星璃补给箱'}
ALIASES={
'3791001':['星璃老虎机币','入场币S'], '19003':['传奇技能书','传奇书','英雄技能书'],
'4302':['养成材料自选宝箱','养成自选箱','自选宝箱','自选箱'], '52003':['万能传奇信物','通用信物'],
'55100':['高级木板','木板'],'55101':['神秘金属','金属'],'55102':['保护液'],
'11004':['1小时通用加速','1小时加速'],'7002':['异国美酒'],'1002':['钻石'],
'2022':['100 VIP点数','100VIP点数'],'5304403':['星夜女巫·星璃','基础传说','基础皮','基础'],
'5304405':['星夜私语·星璃','星璃私密','私密皮肤','私密皮','私密'],
'5304411':['魔法女神赫卡忒·高级皮肤'],'5304412':['魔法女神赫卡忒·主题头像框'],
'55015':['同舟共济碎片','同舟共济'],'55004':['航海屏障碎片','航海屏障'],
'1143':['渊海秘币','秘币'],'1142':['驯养经验'],'1008':['冒险阅历','阅历'],
'1057':['航海罗盘','普通罗盘'],'1058':['海神罗盘','精准罗盘'],
}
def full(i):return ITEMS[str(i)]+'（'+str(i)+'）'
def marker(i):return '§'+str(i)+'§'
def materialize(text):
 """Translate visible prose only; paths, schema keys and embedded JSON remain exact."""
 paths=[]
 def keep(m):paths.append(m.group());return '§路径'+str(len(paths)-1)+'§'
 text=re.sub(r'[A-Za-z]:[/\\][^|\n]+',keep,text)
 text=text.replace('A/B','两组对照')
 text=text.replace('2000基础/3000私密/4000整套','2000枚老虎机币得星夜女巫·星璃（5304403）×1；3000枚得星夜私语·星璃（5304405）×1；4000枚保证魔法女神赫卡忒·高级皮肤（5304411）×1等4件，完整清单见顶部')
 text=text.replace('2000S基础','2000S得星夜女巫·星璃（5304403）×1')
 text=text.replace('2800=2100+500+200','星璃大奖核2800枚：2100枚兑魔法女神赫卡忒·高级皮肤（5304411）×1＋500枚兑主题头像框（5304412）×1＋200枚兑秘法·璀璨冠（82046）×1')
 # Freeze IDs first, with their adjacent short/full names stripped once.
 for i in sorted(ITEMS,key=len,reverse=True):
  aliases=ALIASES.get(i,[ITEMS[i]])
  prefix='(?:'+'|'.join(re.escape(x) for x in sorted(aliases,key=len,reverse=True))+')?'
  pat=prefix+r'\s*[（(]?(?:ID\s*[:：]?\s*)?(?<!\d)'+i+r'(?!\d)[）)]?'
  text=re.sub(pat,lambda m,i=i:marker(i),text)
 # Clear duplicate prose names around an already resolved ID.
 for i,aliases in ALIASES.items():
  for a in aliases:
   text=text.replace(a+marker(i),marker(i))
 # Source and discussion identifiers are labels, never prize tiers.
 text=text.replace('来源S编号','来源编号')
 text=re.sub(r'(?<![A-Za-z0-9_])S(\d+)',lambda m:'来源'+m[1],text)
 # Amount + code -> item + quantity, preserving every numeric character.
 number=r'[0-9][0-9,.]*(?:[～/~–—][0-9][0-9,.]*)*'
 for code in ['S','E','H','B']:
  target=marker('3791001') if code=='S' else marker({'E':'新币一','H':'新核二','B':'新箱三'}[code])
  text=re.sub(r'(?<![A-Za-z0-9_])('+number+r')\s*'+code+r'(?![A-Za-z0-9_])',lambda m,t=target:t+'×'+m[1],text)
  if code!='S':
   text=re.sub(r'(?<![A-Za-z0-9_])'+code+r'('+number+r')',lambda m,t=target:t+'×'+m[1],text)
  text=text.replace('每'+code,'每枚'+target)
  text=re.sub(r'(?<![A-Za-z_])'+code+r'(?![A-Za-z0-9_])',lambda m,t=target:t,text)
 # Bare words without an ID receive a concrete item name and ID.
 bare={a:i for i in ITEMS for a in ALIASES.get(i,[ITEMS[i]]) if a not in ['基础','私密','入场币S']}
 pat='|'.join(re.escape(x) for x in sorted(bare,key=len,reverse=True))
 text=re.sub(pat,lambda m:marker(bare[m.group()]),text)
 text=text.replace('书/箱/信物',marker('19003')+'/'+marker('4302')+'/'+marker('52003'))
 text=text.replace('书／箱／信物',marker('19003')+'／'+marker('4302')+'／'+marker('52003'))
 text=re.sub(r'(?<!技能)书(?=[0-9/／（])',lambda m:marker('19003'),text)
 text=re.sub(r'(?<=[、：，])箱(?=[0-9])',lambda m:marker('4302'),text)
 text=re.sub(r'(?<!传奇)信物(?=[0-9/／])',lambda m:marker('52003'),text)
 text=re.sub(r'('+number+r')箱',lambda m:marker('4302')+'×'+m[1],text)
 text=re.sub(r'('+number+r')书',lambda m:marker('19003')+'×'+m[1],text)
 text=text.replace('箱选',marker('4302')+'选').replace('箱至多',marker('4302')+'至多')
 text=text.replace('选书','选'+marker('19003'))
 text=re.sub(r'(?<!互动)信物',lambda m:marker('52003'),text)
 text=text.replace('主池81.17','主池'+marker('52003')+'×81.17')
 text=text.replace('店≤10','店最多可换'+marker('52003')+'×10').replace('榜≤20','榜最多发'+marker('52003')+'×20')
 # Explicit purchase goals in every value/threshold/decision context.
 text=text.replace('私密预算',marker('5304405')+'×1预算').replace('基础固定',marker('5304403')+'×1固定')
 text=text.replace('私密固定',marker('5304405')+'×1固定').replace('私密门槛',marker('5304405')+'×1门槛')
 text=text.replace('基础2000',marker('5304403')+'×1，消耗2000').replace('私密3000',marker('5304405')+'×1，消耗3000')
 text=text.replace('基础/私密',marker('5304403')+'×1/'+marker('5304405')+'×1')
 text=text.replace('基础／私密',marker('5304403')+'×1／'+marker('5304405')+'×1')
 text=text.replace('两款私密',marker('5304405')+'×1与'+marker('5304704')+'×1')
 text=text.replace('两私密',marker('5304405')+'×1与'+marker('5304704')+'×1')
 text=re.sub('完整至尊|整套',lambda m:marker('套装四'),text)
 # Plain labels for analytical abbreviations; machine keys and paths are unaffected.
 text=text.replace('P50','中位数（50%分位）').replace('P90','90%分位').replace('P10','10%分位')
 text=text.replace('ARPC','付费玩家人均花费').replace('ROI','材料价值/实付倍数').replace('EV','期望产出')
 text=text.replace('USD','美元').replace('DP','整数采购枚举').replace('SE','均值标准误')
 text=re.sub(r'(?<![A-Za-z0-9_])N(?![A-Za-z0-9_])','实际参与人数',text)
 text=re.sub(r'(?<![A-Za-z0-9_])D(\d+)',lambda m:'第'+m[1]+'天',text)
 text=text.replace('H-E','英雄方案').replace('S1','来源1')
 for i in ITEMS:text=text.replace(marker(i),full(i))
 for k,v in PROPOSAL.items():text=text.replace(marker({'E':'新币一','H':'新核二','B':'新箱三'}[k]),v)
 text=text.replace(marker('套装四'),'赫卡忒四件套〔'+full('5304411')+'×1等4件，见顶部全清单〕')
 # Avoid accidental duplicate generic names retained before an ID.
 for i in ITEMS:
  text=text.replace(ITEMS[i]+full(i),full(i))
 text=text.replace('采购整数采购枚举','整数采购枚举').replace('材料材料价值/实付倍数','材料价值/实付倍数')
 text=text.replace('nS','消耗枚数×'+full('3791001'))
 text=text.replace(full('3791001')+'='+full('3791001')+'入场币',full('3791001')+'用于入场')
 text=text.replace('BonusItemIDs=['+full('7002')+']','BonusItemIDs=[7002]（异国美酒×10为基数）')
 text=text.replace('10瓶酒','异国美酒（7002）×10').replace('20瓶','异国美酒（7002）×20')
 for j,p in enumerate(paths):text=text.replace('§路径'+str(j)+'§',p)
 return text

GLOSSARY='''### 名词对照：本页直接说物品

|旧代号或简称|本页实际物品与数量|怎样获得、用途与完整清单|
|---|---|---|
|原入场币 S|星璃老虎机币（3791001）×1|转动一次消耗1枚；五档礼包给25/50/100/250/500枚。|
|原普通币 E|星璃兑换币×1〔拟新增，ID待分配〕；实际兑换例：传奇技能书（19003）×1|累计80枚可换1本书；完整5种货架见第6页签，不能把10枚说成已换到1本。|
|原大奖核 H|星璃大奖核×1〔拟新增，ID待分配〕；实际兑换例：魔法女神赫卡忒·高级皮肤（5304411）×1|累计2100枚换高级皮肤×1；另500枚换主题头像框（5304412）×1、200枚换秘法·璀璨冠（82046）×1。|
|原随机箱 B|星璃补给箱×1〔拟新增，ID待分配〕|每箱开出星璃兑换币20/40/80枚，累计80枚可换传奇技能书（19003）×1等5种；不含老虎机币或大奖核。|
|“约400美元基础档”|星夜女巫·星璃（5304403）×1|累计消耗星璃老虎机币（3791001）×2000；对应七天最低399.78美元。|
|“约600美元私密档”|星夜私语·星璃（5304405）×1|累计消耗星璃老虎机币（3791001）×3000；对应七天最低599.75美元。5304405实际名称为星夜私语，5304403才叫星夜女巫。|
|“约800美元赫卡忒整套”|星夜女巫·星璃（5304403）×1、魔法女神赫卡忒·高级皮肤（5304411）×1、魔法女神赫卡忒·主题头像框（5304412）×1、秘法·璀璨冠（82046）×1，共4件|累计消耗星璃老虎机币（3791001）×4000，阶段累计2800枚大奖核保证支付3件兑换物；不把私密皮肤算入这4件。|
|原“养成箱”|养成材料自选宝箱（4302）×1|六选一：万能传奇信物（52003）×1、保护液（55102）×1、高级木板（55100）×20、神秘金属（55101）×10、1小时通用加速（11004）×4、传奇技能书（19003）×1；六项互斥。|
|原3740券|礼包2倍券×1〔拟新增，ID待分配〕；实际加购物：异国美酒（7002）×20|只用于19.99美元礼包（11600），原10瓶翻至20瓶，额外10瓶；获得券不等于免费发酒。|
|小R/中R/大R/超R|玩家付费分群，不是奖池品质或道具|本页金额为指定预算情景，不能当作人群预测；中位数、90%分位、材料价值/实付倍数均写中文。|

币、大奖核、补给箱和券的真实道具ID尚未分配。本次只补齐物品展示及兑换对象，不借文案修订占号或更换数值。P2、X3为项目名称；资料编号和配置字段只用于追溯，不是投放物品。
'''
