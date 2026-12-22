"""锚点 = 同套已有 idle（旧 16 支之一）的首帧（RGB+alpha），灰底 #555555，放大到 1080x1440（3:4，与 seadance 输出同比例）。
理由：已有 16 支的生成脚本/锚点在 gpt优化_sbs_20261126 树里找不到（11-27 第二轮产物只落了成片）；用同套 idle 首帧当首尾帧，
保证新做的和已有 idle/greet 是同一个人、同站位、同配色，归一化时也能直接对齐 idle。"""
import cv2,numpy as np,json
from pathlib import Path
from PIL import Image
R=Path(__file__).parent
F=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_FINAL_圣诞双至尊资源整理')
# 新号 -> 旧 idle 文件
SRC={'101707':'01_赛米拉_圣夜狂猎女王/06_俱乐部基础动作_1620x1080/RoleF1017_101707_idle_sbs.mp4',
     '101708':'01_赛米拉_圣夜狂猎女王/06_俱乐部基础动作_1620x1080/RoleF1017_101708_idle_sbs.mp4',
     '101709':'01_赛米拉_圣夜狂猎女王/06_俱乐部基础动作_1620x1080/RoleF1017_101709_idle_sbs.mp4',
     '104007':'02_爱莉希雅_永冬女神/06_俱乐部基础动作_1620x1080/RoleF1040_104006_idle_sbs.mp4',
     '104008':'02_爱莉希雅_永冬女神/06_俱乐部基础动作_1620x1080/RoleF1040_104007_idle_sbs.mp4',
     '104009':'02_爱莉希雅_永冬女神/06_俱乐部基础动作_1620x1080/RoleF1040_104008_idle_sbs.mp4'}
man=[]
for sid,rel in SRC.items():
    c=cv2.VideoCapture(str(F/rel));ok,f=c.read();c.release();f=cv2.cvtColor(f,cv2.COLOR_BGR2RGB)
    L=f[:,:810].astype(np.float32);a=f[:,810:,0].astype(np.float32)/255
    rgba=np.dstack([L,a*255]).clip(0,255).astype(np.uint8)
    rgba=cv2.resize(rgba,(1080,1440),interpolation=cv2.INTER_LANCZOS4)
    Image.fromarray(rgba,'RGBA').save(R/'references'/f'{sid}_idle_anchor_rgba.png')
    bg=Image.new('RGBA',(1080,1440),'#555555');bg.alpha_composite(Image.fromarray(rgba,'RGBA'));bg.convert('RGB').save(R/'references'/f'{sid}_idle_anchor.png')
    man.append({'id':sid,'source':str(F/rel),'frame':0,'transform':'810x1080 -> 1080x1440 lanczos, over #555555','no_redraw':True})
(R/'anchor_manifest.json').write_text(json.dumps(man,ensure_ascii=False,indent=2),encoding='utf-8');print('ok')
