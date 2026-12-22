from gr_art import *
p={'prompt':'生成一幅完整全新的竖屏9:16写实手游活动原画，保持参考图的完全一致的构图、真实黄昏光照、球场海港和四个飞行目标的造型细节，唯一的布局改变是所有空中目标都更接近地平线、避开顶部标题安全区。整个画面最上面18%必须是干净空旷的深蓝天空，不画任何物体。把右上角的黄铜飞艇明显下移到画面横向84%，从顶向下20%位置，飞艇稍大一点，宽度占15%；把右侧热气球往左下移到横向72%从顶向下30%位置，左侧双翼飞机也下移到横向21%从顶向下24%处；居中小气球群下移到横向49%从顶向下31%位置。气球和飞机都在地平线之上。脚下本垒板位置绝对保持不变。不能有任何文字、数字或标记，不要人、球棒、球。','model':'gpt','num_images':1,'aspect_ratio':'9:16'}
r=subprocess.run([sys.executable,str(cli),'--tool','generate_image','--params',json.dumps(p,ensure_ascii=False),'--file','reference_images='+P('gr12.path').read_text(encoding='utf8').strip(),'--submit-only'],capture_output=True,encoding='utf8')
v=json.loads(r.stdout);print(v.get('status'),v.get('task_id'))
if v.get('task_id'):P('art16.id').write_text(v['task_id'])
