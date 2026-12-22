from gr_art import *
p={'model':'gpt','num_images':1,'aspect_ratio':'1:1','prompt':'''为X3竖屏手游棒球节庆活动绘制四个可独立使用的游戏道具，正方形2x2素材图集，四等分无隔线，各自严格居中在象限内，占各自格宽80%高不超过80%，互不接触，背景整张纯平纯绿 #00ff00，物体无投影、无绿光、无绿色部件，边缘清晰。高品质精致3D手绘卡通手游风，圆润有厚度，金色高光和深蓝紫阴影，缎面反射，明亮饱和色，辨识度强，大形状。左上：系在一起的三只红色、金色、亮蓝色庆典氦气球带短金色蝴蝶结。右上：红白竖条纹的热气球带金色星星和小吊篮。左下：一架向左飞的复古玩具特技螺旋桨飞机，亮黄色机身红色机翼，微俯视四分之三侧面。右下：一艘向右飞的玩具宇宙飞船，白金蓝色飞行碟，蓝色玻璃罩，机身一排橙黄色小灯。完全无人，无文字数字、无倍率、无图标边框、无地面、无特效。''' }
r=subprocess.run([sys.executable,str(cli),'--tool','generate_image','--params',json.dumps(p,ensure_ascii=False),'--submit-only'],capture_output=True,encoding='utf8')
v=json.loads(r.stdout);print(v.get('status'),v.get('task_id'))
if v.get('task_id'):P('art6.id').write_text(v['task_id'])
