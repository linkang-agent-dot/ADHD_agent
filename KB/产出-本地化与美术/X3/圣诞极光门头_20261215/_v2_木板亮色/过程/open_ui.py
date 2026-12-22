from gr import *
front='成品/render_0_0.png';tilt='成品/render_28_28.png'
shared='对所给的蓝色雪顶酒馆三维渲染图做高品质SLG手绘包装，严格锁定建筑外观比例。Preserve reference building EXACTLY. The central opening is a large, completely OPEN walk-through archway, NO doors, NO panels, NO glass, no curtains, NO PEOPLE. Inside this arch show an inviting empty passage with a strongly visible golden lit plank floor in perspective leading deep into a cozy candlelit inn. A warm pool of light spills out on the threshold. It must look easy to walk straight in. 必须清晰看出敞开的拱形门洞与室内地板的纵深透视，两侧内墙壁灯，洞内中央畅通，远处朦胧的暖光酒馆。不允许门扇。保留原图金星玻璃穹顶、舵轮雪徽、翘角蓝瓦冰雪屋顶、两扇暖窗、树和礼盒，布置不改变。无文字、无水印。'
if __name__=='__main__':
 if sys.argv[1]=='start':
    submit('openbg',shared+'图一是正面主参考，图二仅供理解结构。9:16游戏活动竖图，正面平视，酒馆宽占86%，完整放进画面顶部40%，屋顶星星接近顶边，地基置于上方38%。背后极光和港口雪夜，前方下部整整60%为无任何人或道具的空旷冰面，向下快速虚化渐暗至深蓝，留给UI。',[front,tilt],'9:16')
    submit('openpack',shared+'只画单个独立游戏礼包展示物，正面机位，3:2横图，纯白底。建筑坐落在薄冰地基，紧连底部一条完整宽大的深蓝丝绸银边飘带，折叠飘尾，空白飘带中段高度占画布20%，绝对无字无装饰，绝不挡住门洞。四周留5%白边，无投影。',[front,tilt],'3:2')
    submit('openhouse',shared+'只编辑参考图透明的门洞内，保持原渲染图的斜28度俯视和透视，外轮廓完全一致，纯白背景，边缘干净。只画这一栋楼的游戏家具图标，无飘带，无建筑外环境，无额外底座，不裁切，四边完整。',[tilt])
 else:
    pending=['openbg','openpack','openhouse']
    while pending:
        for n in pending.copy():
            c='cut_'+n
            if state(c).exists():
                if fetch(c):pending.remove(n)
            elif fetch(n):
                if n=='openbg':pending.remove(n)
                else:submit(c,'',[raw(n)],cut=True)
        if pending:time.sleep(15)
