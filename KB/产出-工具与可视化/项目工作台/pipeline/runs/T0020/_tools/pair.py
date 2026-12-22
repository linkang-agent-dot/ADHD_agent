from PIL import Image, ImageDraw, ImageFont
import sys
R='C:/ADHD_agent/KB/产出-数值设计/X3_2027年1月节日/超级全垒打_C008/demo/assets/ref/'
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26)
def pair(items,out,title,h=1100):
    ims=[]
    for p,lab in items:
        i=Image.open(p).convert('RGB'); i=i.resize((int(i.width*h/i.height),h)); ims.append((i,lab))
    W=sum(i.width for i,_ in ims)+20*(len(ims)+1); H=h+120
    c=Image.new('RGB',(W,H),(24,22,28)); d=ImageDraw.Draw(c)
    d.text((20,12),title,font=F,fill=(255,215,120))
    x=20
    for i,lab in ims:
        d.text((x,52),lab,font=F,fill=(230,230,230)); c.paste(i,(x,100)); x+=i.width+20
    c.save(out,quality=88)
FI='C:/x3-project/AIDocs/fishing-game/ui-gallery/20261015-1524/acceptance/1.0-20261019/screenshots/26-result-live-real-200339920637.png'
pair([(R+'ref_r18_main.jpg','原件 R18：点金色价格钮直接付费（无确认窗）'),('m20x9p_05_buy_confirm.png','demo：先弹自创「首购半价」确认窗 + 取消/购买')],'cmp1_购买确认窗_原件无.jpg','① 购买入口：原件 | demo 当前 | 差异=多一层自创确认窗（错题4）')
pair([(R+'ref_r18_record_data.jpg','原件 R18 结果记录（有数据）'),('m20x9p_10_record_data.png','demo 奖励记录')],'cmp2_记录弹窗.jpg','② 记录弹窗：原件整高面板+浅色标题牌+行内道具格 | demo 加累计区/返回钮，行内无道具格')
pair([(R+'ref_r18_prob.jpg','原件 R18 倍率概率（逐行道具格+百分比）'),('m20x9p_03_prob.png','demo 倍率概率（项目符号文字）')],'cmp3_概率弹窗.jpg','③ 概率弹窗：原件逐行列表 | demo 改成文字清单')
pair([(FI,'X3 通用 UIItemReceive（钓鱼按本人要求改后）'),('m20x9p_08_settle.png','demo 击球结算')],'cmp4_结算_对照通用领奖.jpg','④ 结算：同底板同标题带；demo 标题字白色、加自绘丝带与半身像（建议项）')
