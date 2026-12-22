from gr_art import *
from concurrent.futures import ThreadPoolExecutor
def launch(i):
 j=i-17
 p={'model':'gpt','num_images':1,'aspect_ratio':'9:16','prompt':'请生成参考图同一时空、同一机位、同一背景、同一画风下0.4秒后的完整画面，作为棒球小游戏命中物件后的反应镜头，非破坏性的轻喜剧。严格保留原图的尺寸比例和构图。'+['原画中心的一束三色小气球被打爆，原位置只有一束金色星光与红蓝金三色纸屑，丝带向外飘飞，原来三只小气球彻底消失；右侧大热气球、飞机、远处飞艇等保留原位，棒球场地面、地平线、左上飞机绝对不移动。','中间的红白条纹热气球在气流中弹向镜头右上方，明显向右歪斜60度，缩小到原先的一半，篮子随风摆动，原来中间的近景热气球已经完全离开，只留下少许金色星芒和旋转的暖白螺旋风痕。远景两个飞行物及城市地平线保持不变。','红色双翼特技飞机做了一圈翻转离开中心，飞到画面左上角，飞机缩小为原来的一半并倒飞，中心只留下一圈戏剧性的螺旋白色特技烟雾尾迹及少许金色星芒。远处飞艇仍在原位。','黄铜飞艇受气流推动，舰头朝上，大幅倾斜向右上方飞远，缩小一半，飞艇原位置只有一道金色弧形星尘尾迹和小星芒。弧形地球和日出严禁移动。'][j]+'保持竖屏9:16完整一张原画，禁止文字、标志、数字、UI、人物、棒球、爆炸、破损、火焰、浓烟。'}
 ref=P(f'gr{[16,13,14,15][j]}.path').read_text(encoding='utf8').strip()
 r=subprocess.run([sys.executable,str(cli),'--tool','generate_image','--params',json.dumps(p,ensure_ascii=False),'--file','reference_images='+ref,'--submit-only'],capture_output=True,encoding='utf8')
 v=json.loads(r.stdout);print(i,v.get('status'),v.get('task_id'))
 if v.get('task_id'):P(f'art{i}.id').write_text(v['task_id'])
with ThreadPoolExecutor(4) as pool:list(pool.map(launch,range(17,21)))
