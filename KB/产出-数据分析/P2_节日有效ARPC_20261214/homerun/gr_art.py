from pathlib import Path as P
import json,sys,subprocess,re
cli=P.home()/'.claude/skills/grfal-api/scripts/call_grfal.py'
shared='X3高品质竖屏手游正式环境背景美术，9:16满幅，精细高端手绘3D卡通渲染，通透、清晰、高饱和但非霓虹。统一为夏夜海岛棒球赛，暖金灯光从右下打来，玫瑰橘卷云亮边，宝石钴蓝夜空 #222873。不要分屏，不要文字、logo、水印、框、UI、角色、棒球、球棒。'
prompts=[shared+'参考图是布局草图，重绘为更有纵深、电影般光影的海岛职业棒球场。保持严格构图，尤其是本垒板位置。相机低位本垒处望向海湾，画面顶端0-10%纯净深靛蓝微星，10-35%开阔暖晚霞，上中部无建筑，光源在右侧地平线。两侧边缘高杆球场灯和蓝金锦旗框景，远处游艇、棕榈树、金色城市倒影，热闹辉煌看台和满场观众灯海在42%-51%高，草坪在51-61%。脚下真实细腻红陶色沙地覆盖下方39%，白线透视自然，只有一个白色五角本垒板位于横向中心、纵向68%处。底部22%压暗保留场地纹理。中央和左下留给打者，绝无前景遮挡。避免烟花抢焦点、不要光斑盖住击球区。',shared+'参考图是往上飞行的镜头底稿，严格保持构图重绘，整张纯天空。中线55%横坐标、距顶端16%放置唯一一轮有陨石坑细节的银金满月，直径占画宽19%。上部深邃星空和薄薄银河从右上至左下渐变到中部宝蓝高空，底部35%左右侧有丰富立体的玫瑰粉和橙金边积云，天空中间留空供球飞行；最底下10%收回到干净深靛蓝 #222873 方便拼接球场。不要地球弧面或地平线、建筑、山、水、人物、烟花、球场。云体积感强，精致大气。']
refs=[P('C:/Users/linkang/.codex/generated_images/01a27265-604e-7703-bea5-58f165f54645/exec-9140d37e-0b37-4395-bed5-a952ac4d3bf5.png'),P('C:/Users/linkang/.codex/generated_images/01a27265-604e-7703-bea5-58f165f54645/exec-abe1e884-3d44-430c-95f3-a57356bdf477.png')]
def run(i):
 p={'prompt':prompts[i],'model':'gpt','num_images':1,'aspect_ratio':'9:16'}
 r=subprocess.run([sys.executable,str(cli),'--tool','generate_image','--params',json.dumps(p,ensure_ascii=False),'--file','reference_images='+str(refs[i]),'--submit-only'],capture_output=True,encoding='utf8')
 print(i,r.returncode,'update', 'skill_update' in r.stderr)
 try:v=json.loads(r.stdout)
 except: print('invalid',len(r.stdout));return
 print(list(v),str(v.get('task_id')),v.get('status'))
 if v.get('task_id'):P('art'+str(i)+'.id').write_text(v['task_id'])
 else:print(re.sub(r'https?://\S+|[A-Za-z0-9_-]{36,}','***',str(v))[:320])
if __name__=='__main__':
 for i in range(2):run(i)

