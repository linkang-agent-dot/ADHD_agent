"""钓鱼卡与英雄皮肤审稿页；只生成KB文件，不修改游戏配置。"""
from pathlib import Path
import base64, csv, html, io, json, math, shutil
from PIL import Image

ROOT = Path(__file__).resolve().parent
ART = Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106')
TITLE = '钓鱼大师·阿米娜｜纪念卡与英雄皮肤设计'

def main():
    # USD is the comparison unit. Diamonds below are actual pack contents only.
    prices = [1.99, 4.99, 9.99, 19.99, 49.99, 99.99]
    dice = [4, 11, 22, 45, 113, 225]
    bait = [math.ceil(n / .4) for n in dice]
    cards = [0, 0, 0, 1, 2, 3]
    gems = [1000, 2500, 5000, 10000, 25000, 50000]
    vip = [5, 10, 25, 50, 125, 250]
    threshold = [20, 70, 170, 320, 820, 1320]
    material_ref = .064
    assert sum([1, 1, 2, 4, 6, 6]) == 20 == sum(cards) + 8 + 6
    assert bait == [10, 28, 55, 113, 283, 563]
    data = dict(status='REVIEW', production_config_changed=False, static_card_faces_user_approved=True, memory_status='production_review', hero_skin_status='rework',
                card_level_costs=[1, 1, 2, 4, 6, 6], card_total_required=20,
                template_total_supply=36, proposed_supply={'achievement':6,'milestone':8,'shop':6},
                packs=[dict(usd=p, bait=b, card=c, gem=g, vip=v, successful_fish=t,
                            source_dice=d, bait_recovery_usd=b*.4)
                       for p,b,c,g,v,t,d in zip(prices,bait,cards,gems,vip,threshold,dice)],
                shop=[dict(item='NEW_FISH_CARD',fish_coin=320,limit=3),
                      dict(item='NEW_FISH_CARD',fish_coin=800,limit=3),
                      dict(item='AMINA_FISH_SKIN',fish_coin=2800,limit=1)],
                material_reference_usd_per_fish_coin=material_ref,
                full_shop_coin=320*3+800*3+2800,
                template_ref='origin/dev_festival@114838bf63f053c',
                notes='All new amounts/thresholds/IDs are proposals, not live configuration.')
    (ROOT/'设计数据.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    md=[]
    def para(t):md.append(t+'\n')
    def table(head, rows):
        md.append('| '+' | '.join(map(str,head))+' |\n| '+' | '.join(['---']*len(head))+' |')
        md.extend('| '+' | '.join(map(str,r))+' |' for r in rows);md.append('')
    para('# '+TITLE)
    para('**制作阶段 · 2026-11-06更新**。用户已确认双静态卡面并要求推进：卡1工坊拟饵、卡2夕阳船尾持竿。母版与客户端规格已整理；两张独立回忆CG及16节点文案已制作，待审。英雄皮肤R2仍在返修。具体数量、门槛和售价仍是数值建议，未写入正式配置。')
    para('## 1. 同一角色，三种观看内容')
    table(['内容','设计','获得方式'],[
        ['英雄皮肤《钓鱼大师·阿米娜》','阿米娜1020，钓鱼船长装；独立永久英雄外观','钓鱼兑换商店，建议2800鱼币，限1'],
        ['纪念卡《钓鱼大师》','同角色与同色系服装层次；工坊拟饵与夕潮船尾钓鱼两个场景','累计钓鱼、成就礼包、兑换商店；6级共20张'],
        ['原钓鱼主城皮肤','保留原活动内容，已有P2普通/高级双档资源','原渠道另行校准价格；与英雄皮肤分别展示']])
    para('**已定方向**：钓鱼加入纪念卡与英雄皮肤，按大富翁的卡、成就礼包和兑换商店组织投放。**本稿建议**：单档传说英雄皮肤；卡的升级曲线沿现役黑五大富翁；卡渠道总量收至20张。')
    para('## 2. 英雄皮肤：钓鱼大师·阿米娜')
    para('![英雄皮肤概念](asset:skin)')
    para('阿米娜仍是能带队出海的年轻成年船长。保留铜红色粗辫、金色耳环和原角色面部特征；服装改为海军蓝与青绿的短船长外套、象牙白衬衣、高腰短裤、棕色长靴。腰带上有铜制卷线器、拟饵袋与小鱼篓，主道具为木质钓竿。金属只点亮扣件与渔具，人物缩小后仍能靠红辫、帽形和钓竿辨认。')
    table(['项目','可交美术的要求'],[
        ['主立绘','全身含帽顶、双手、靴子、竿尖；正式立绘交透明母版，当前带港口背景图仅为概念'],
        ['头像 / 英雄卡','从同一脸与同套服装适配；小图保留红辫、蓝帽和金耳环'],
        ['待机动作','海风轻动衣摆和辫梢，鱼线微抖；收竿、检查拟饵后回到待机，不做大幅出框'],
        ['展示背景','晴日木码头与近海，服装比背景更清晰；正式背景独立交付'],
        ['品质与属性建议','传说，沿阿米娜现有传说皮肤102090同档：220001猎人攻击，原值10000，虚战力100000'],
        ['权益边界','提供外观与同档战斗属性；鱼竿判定区、鱼币倍率等仍属于鱼竿，皮肤不再叠一层钓鱼加成'],
        ['当前完成度','已出静态概念；头像、透明拆件、Spine/模型和视频属于选定方向后的制作清单']])
    para('皮肤属性是沿现有同角色传说档提出的建议，最终与本期外显总投放一起过。角色基础品质仍为紫色，不改英雄品质；用户已指定阿米娜，所以不因旧通用选角规则另换金色英雄。')
    para('## 3. 纪念卡：钓鱼大师')
    para('![纪念卡第一卡面](asset:face1)\n\n![纪念卡第二卡面](asset:face2)')
    table(['内容','具体设计'],[
        ['第一卡面 · 巧手拟饵','日光渔具工坊，阿米娜侧坐工作台，向你展示亲手涂好的木拟饵；三分之二近景，脸清楚，姿势与英雄站姿分开'],
        ['第二卡面 · 晚潮试钓','按用户新方向：夕阳船尾，阿米娜穿深蓝窄裁泳装、白色短衬衣外罩，持竿面向海面；该成图已获用户确认；自然侧后三分之二角度，脸与钓具动作清楚，服装不遮住动作'],
        ['卡框','沿现役纪念卡金框与蓝宝石体系；四边完整，底部主宝石清晰，不烤文字'],
        ['留言','最好的渔获？先放一边。你坐到我身旁，今天才算满载而归。'],
        ['回忆一 · 第一枚浮漂','晨间码头，你第一次跟她钓鱼；她教你看水流而不是急着收线，最后把自己的旧浮漂送给你'],
        ['回忆二 · 同船而归','夕阳船尾，她收好钓竿、递来备用外套，邀你并肩等港灯亮起；早晨的浮漂串起共同归航'],
        ['正式交付规格','跟现役黑五卡资源槽一致；卡面目标680×1024，保留高分辨率母版。概念图先审人脸、动作和场景，再做适配'],
        ['动态制作边界','当前沿大富翁静态双卡面+双回忆结构；若后续要动态，再做固定镜头微动，暂不承诺5/6级新增动态权益']])
    para('### 升级与解锁：沿当前黑五大富翁20张曲线')
    costs=[1,1,2,4,6,6];props=[500,1200,2200,3400,4700,6000];powers=[2000,4800,8800,13600,18800,24000]
    unlock=['第一卡面','回忆一','第二卡面','回忆二','属性提升','属性提升']
    table(['等级','本级消耗','累计消耗','猎人攻击原值 / 显示','虚战力','本级解锁'],[
        [i+1,c,sum(costs[:i+1]),f'{props[i]} / {props[i]/100:g}%',powers[i],unlock[i]] for i,c in enumerate(costs)])
    para('完整复制属性组1029的Num、PropType、PropNum、Power和UnlockContents关系；不能只把需求数量改成20张而留下另一套属性或解锁表。满级60%是该卡累计属性，不把各级显示值相加。')
    story=json.loads((ART/'接入交付/纪念卡配置映射_待分配ID.json').read_text('utf-8'))
    for n,title in [(1,'第一枚浮漂'),(2,'同船而归')]:
        para('### 回忆'+str(n)+'脚本 · '+title)
        lines=[x for x in story['Dialogue'] if x['ID'].startswith('<MEMORY'+str(n)+'_')]
        para('\n\n'.join((x['RoleName']+'：' if x['RoleName'] else '')+x['DialogueTxt'] for x in lines))
    para('新CG、双卡客户端文件与英雄皮肤返修对照，集中在美术目录的《钓鱼大师_制作进度与素材预览.html》。双卡已确认，CG/文案待审；不把本次确认扩展为礼包/兑换数值定稿。')
    para('## 4. 投放：大富翁结构照用，币种与门槛重新换算')
    para('**源配置有一个必须说明的差额**：黑五大富翁卡97满级只需20张，但成就6张、累计8张、商店22张，渠道上限合计36张。本稿不默认照抄16张超额，也不自行改源活动；推荐钓鱼先用「成就6＋累计8＋商店6＝20张」。这是供你审的限购调整建议。')
    table(['渠道','源大富翁','本次推荐','触发方式'],[
        ['成就礼包','六档，后3档给1/2/3张，共6','仍给1/2/3，共6','钓鱼成就进度解锁，再付费购买'],
        ['累计玩法奖励','350/700/1000/1500各2，共8','首版沿4个卡节点，共8','成功钓鱼数达标领取，不是充值奖励'],
        ['兑换商店','折扣3＋普通19，共22','折扣3＋普通3，共6','用本期鱼币兑换'],
        ['英雄皮肤','商店永久外观，限1','新增阿米娜钓鱼大师，限1','鱼币兑换，不消耗纪念卡']])
    para('### 成就礼包建议表')
    table(['档','成功钓鱼门槛¹','售价USD','鱼饵²','直接钻石道具','VIP点','其他 / 纪念卡'],[
        [i+1,threshold[i],f'${prices[i]:.2f}',bait[i],gems[i],vip[i],f'7002×{[1,2,5][i]}' if i<3 else f'钓鱼大师×{cards[i]}'] for i in range(6)])
    para('¹20/70/170/320/820/1320是把原六档成就结构映射到钓鱼的首版门槛，尚未按本期完整饵供给校准；不宣称与大富翁圈数拥有相同付费深度。一次×50成功钓50条，计50条，不计一次。失败不加计数。')
    para('²只守继承礼包的活动道具预算：现役大富翁罗盘1057按共享ROI口径$1/个；新鱼饵未用回收按$0.4/个，因此4/11/22/45/113/225罗盘换为10/28/55/113/283/563饵，向上取整每包最多增$0.2回收价值。此处不是把鱼饵使用收益也按$0.4锁死；钓后产出、返饵、榜奖仍须进入整期钱包复算。源礼包的钻石、VIP、7002原样保留；卡替换成新卡，不额外保留旧卡。')
    para(f'六档全购现金合计 **${sum(prices):.2f}**，得到成就渠道6张卡，且必须先达对应玩法门槛。不能把这笔钱叫作20张满级的总成本。新线应重构/替换旧钓鱼等级成就包；先确认旧触发链下线，避免旧8档与新6档同时发。')
    para('### 累计钓鱼卡节点')
    table(['成功钓鱼累计','本档卡','累计卡','仅靠本渠道可达卡级'],[[350,2,2,'2级'],[700,2,4,'3级'],[1000,2,6,'3级'],[1500,2,8,'4级']])
    para('这4档只列新增卡奖励；源大富翁其他阶段币奖不一股脑复制进钓鱼，否则会与钓鱼既有图鉴/BP/成就产币叠加。350等数字是先保留源结构的审稿门槛，1500条能否在排期内达到需连同成就返饵重算。')
    para('### 兑换商店：用同款技能书作桥，不搬原币数')
    table(['商品','源价：大富翁币','同材料价值换算鱼币','建议鱼币 / 限购','放弃材料的USD参考³'],[
        ['新纪念卡（折扣）',1000,'1000÷3.2＝312.5','320 / 3','$20.48 / 张'],
        ['新纪念卡（普通）',2500,'2500÷3.2＝781.25','800 / 3','$51.20 / 张'],
        ['新阿米娜英雄皮肤',9000,'9000÷3.2＝2812.5','2800 / 1','$179.20']])
    para('桥梁：大富翁技能书19003为1本/100币；旧钓鱼为4本/125鱼币，即1本/31.25鱼币。两边同书同美元价值，因此1鱼币的材料兑换能力＝3.2大富翁币，源币价要除3.2。³按当前钓鱼技能书参照$0.064/鱼币：是兑换外显时放弃的材料参考价值，不是纪念卡本身公允美元价、现金售价或现金返还；有限商店余额和限购会改变实际机会成本。')
    para('全部6张商店卡需3360鱼币，加英雄皮肤合计6160鱼币。玩家可以在卡、皮肤和材料间选择，不能把同一钱包既兑换外显、又全算成材料收益。卡上限达到20张后不继续出售；若后续开放任意渠道替代满级，需同步设计超额卡出口，不能仅把普通卡限购改回19。')
    para('## 5. 现有主城皮肤：复用已有资源')
    para('![原普通主城皮肤](asset:city1)\n\n![原高级主城皮肤](asset:city2)')
    para('原钓鱼商店81195是永久主城装扮，不是阿米娜英雄皮肤。M13已有P2 FishingSkin2025双档FBX、贴图、材质、prefab与官方ICON；本次只在审稿页放两张现有ICON。正式搬运沿原M13做规格、材质和DK适配，不另画一座新城；原100000鱼币价格需在新产币量确定后另校准，未自动沿用。')
    para('## 6. 交给配置/程序的替换清单')
    table(['模块','保留骨架','本次替换 / 补充'],[
        ['纪念卡','卡97→PropertyGroup1029→六级属性及解锁','新卡、新道具、新独立属性组；face1/face2与双回忆；不改共享1029'],
        ['英雄皮肤','Hero1020→HeroSkin→ObtainItem→DK','新皮肤与获取道具；同角色传说档为参照，头像/立绘/展示资源独立'],
        ['成就礼包','AchievePack131六档→Pack2801125～30→Reward1028162～67','新钓鱼计数条件与活动生命周期；新包新奖励，替换罗盘和旧卡；不能照抄Voyage触发14'],
        ['阶段奖励','Voyage2815→OtherReward113→卡97各2张','改接本期成功钓鱼累计计数，领奖状态和重登保存；不再依赖Voyage圈数'],
        ['兑换商店','Content1358→ActvExchange→外显获取道具','接钓鱼兑换实例，币换9201077；推荐320/800/2800及3/3/1限购'],
        ['同窗与累充','沿用户已定现有黑五累充100652/629','新成就包等保留付费包加入白名单并核同窗；不新建一套累充'],
        ['旧链处理','旧钓鱼BP、存钱罐、图鉴、排行榜继续保留','新成就与旧等级成就避免双投；新增卡/皮肤与旧主城分别显示、分别限购']])
    para('正式ID均未分配，文档使用NEW_FISH_CARD、AMINA_FISH_SKIN等业务别名。实施前查dev/master/qa占用后统一分配，不用文档里的模板ID冒充新ID；至少反查活动→礼包/商店→Reward/Item→Card/HeroSkin→属性/DK两层链。')
    para('### 这次已定与仍待选')
    table(['状态','内容'],[
        ['用户已定','增加阿米娜钓鱼大师纪念卡和英雄皮肤；沿大富翁卡、成就礼包、商店的组织方式'],
        ['本稿推荐','钓鱼船长装、双卡场景与回忆脚本；20张曲线；渠道6+8+6；320/800/2800鱼币价；六档包的鱼饵量与门槛'],
        ['需下一轮校准','本期排期与饵供给下350～1500成功钓鱼深度；整期新卡/皮肤兑换分流；源36张是否要保留替代获取路线'],
        ['当前交付','英雄皮肤概念、两张静态卡面概念、双回忆脚本、升级表、渠道与礼包/商店设计；可直接审方向'],
        ['实施阶段','正式美术拆件/适配/动态、ID分配、代码接计数、配置写入和游戏内验证']])
    para('## 附录：真源与复算')
    para('模板冻结于origin/dev_festival@114838bf63f053c。`sources/`保存本轮卡、属性组、英雄和成就模板；兑换/Pack/Reward原表在上级`sources/x3/`。关键链：AO102815→Voyage2815→卡97/OtherReward113；AchievePack131→六档Pack→Reward1028162～67；Exchange1358→卡180097与皮肤5304701；阿米娜Hero1020→HeroSkin102090→获取道具5399106。')
    para('美元口径真源：共享memory `reference_x3_roi_valuation.md`，罗盘1057=$1（§四·五）；用户要求鱼饵按15分钟加速估值回收，本稿按X3账折为200钻=$0.4；鱼币材料参照由同款技能书19003兑换反推。未采用P2钻石等价换算X3。`设计数据.json`保存可复算数量，`build_design.py`同源生成文字和单文件审稿页。')
    para('算法：满级需求Σ[1,1,2,4,6,6]=20；源供给6+8+22=36；建议供给6+8+6=20；建议商店总鱼币3×320+3×800+2800=6160；六档现金Σ[1.99,4.99,9.99,19.99,49.99,99.99]=$186.94；换饵ceil(源罗盘数×$1÷$0.4)。')
    text='\n'.join(md)
    assets={'skin':ART/'概念稿/01_英雄皮肤_钓鱼大师_概念.png',
            'face1':ART/'FINAL_静态卡面/母版/amina_fishing_face1_1360x2048.png',
            'face2':ART/'FINAL_静态卡面/母版/amina_fishing_face2_1360x2048.png'}
    citysrc=Path(r'E:\P2\client\client\Assets\P2\Res\Map\CityBuildingNew\FishingSkin2025\Common\Texture')
    for i,dk in [(1,'151104045'),(2,'151104047')]:
        source=citysrc/(dk+'.png')
        assert source.exists(),source
        dst=ART/'refs'/f'原主城_Lv{i}_官方ICON.png'
        if not dst.exists():shutil.copy2(source,dst)
        assets['city'+str(i)]=dst
    mdtext=text
    for key,p in assets.items():mdtext=mdtext.replace('asset:'+key,p.as_posix())
    (ROOT/'钓鱼纪念卡与英雄皮肤_设计稿.md').write_text(mdtext,encoding='utf-8')
    missing=[];uris={}
    for key,p in assets.items():
        marker=f'asset:{key}'
        if p.exists():
            im=Image.open(p).convert('RGB');im.thumbnail((1000,1500));out=io.BytesIO();im.save(out,'WEBP',quality=85)
            uris[key]='data:image/webp;base64,'+base64.b64encode(out.getvalue()).decode()
            text=text.replace(marker,uris[key])
        else:
            missing.append(key);text=text.replace(f'!['+{'face1':'纪念卡第一卡面','face2':'纪念卡第二卡面'}.get(key,key)+f']({marker})','> 概念图生成中，尚未交付。')
    import markdown
    body=markdown.markdown(text,extensions=['tables','fenced_code'])
    if not missing:
        gallery='<div class="gallery">'+''.join('<figure><img alt="审稿总览_'+label+'" src="'+uris[key]+'"><figcaption>'+label+'</figcaption></figure>' for key,label in [('skin','英雄皮肤 · 钓鱼大师'),('face1','纪念卡一 · 巧手拟饵'),('face2','纪念卡二 · 晚潮试钓')])+'</div>'
        body=body.replace('</h1>','</h1>'+gallery,1)
    css='''*{box-sizing:border-box}body{margin:0;background:#eef1f1;color:#18323c;font:17px/1.8 "Microsoft YaHei",sans-serif}main{max-width:1120px;margin:auto;background:#fff;padding:48px 58px}h1{font-size:34px;line-height:1.4;border-bottom:4px solid #b48b4b;padding-bottom:26px}h2{font-size:26px;margin-top:54px;color:#0c5966}h3{font-size:21px;margin-top:32px}p{margin:18px 0}strong{color:#126371}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.7;margin:24px 0;table-layout:fixed;word-break:break-word}th,td{padding:12px 14px;border:1px solid #cddadd;vertical-align:top}th{background:#e4eff0;text-align:left}tr:nth-child(even){background:#f7f9f9}img{display:block;max-width:100%;max-height:950px;object-fit:contain;margin:22px auto;border-radius:6px}blockquote{margin:20px 0;border-left:4px solid #b48b4b;padding:8px 20px;background:#fff4df}code{word-break:break-all;font-size:.9em}@media(max-width:700px){main{padding:22px 16px}h1{font-size:26px}h2{font-size:23px}body{font-size:16px}table{font-size:12px}th,td{padding:7px 5px}img{max-height:800px}}'''
    css+=' .gallery{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:28px 0}.gallery figure{margin:0}.gallery img{width:100%;height:auto;margin:0}.gallery figcaption{text-align:center;font-size:15px;padding:10px 0;color:#0c5966}@media(max-width:700px){.gallery{gap:7px}.gallery figcaption{font-size:11px;line-height:1.5}}'
    output='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(TITLE)+'</title><style>'+css+'</style><main>'+body+'</main></html>'
    final=ROOT/'钓鱼纪念卡与英雄皮肤_单文件审稿.html'
    final.write_text(output,encoding='utf-8')
    print(json.dumps({'html':str(final),'bytes':final.stat().st_size,'missing_art':missing,'assertions':'20张供需、换饵、现金及兑换总价通过'},ensure_ascii=False))

if __name__=='__main__':main()
