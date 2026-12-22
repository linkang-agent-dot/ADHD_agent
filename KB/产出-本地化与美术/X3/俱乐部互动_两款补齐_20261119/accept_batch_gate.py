from pathlib import Path
import json,datetime
R=Path(__file__).parent
approval={'at':'2026-11-19 16:39','source':'leader linkang-25 用户授权样片验收','103603':{'idle':'approved','appearance':'approved','remaining8':'authorized'},'101705':{'appearance':'approved','idle_v1':'rejected','reason':'约1~3秒闭眼近2秒','idle_v2_requirements':'最多一次正常眨眼<=0.3秒，或品酒短闭眼<=0.6秒，其余睁眼；本次推荐直接全程睁眼以消除长闭眼风险，可调','remaining8':'authorized'},'batch_gates':['每支首中尾接触表','idle/循环首末SSIM或差分','遮罩透明差分','9支人物尺寸及脚底数值对齐并对照同英雄现役','WT->df，LFS/meta齐，master方案','共享Unity须另排期']}
(R/'leader_approval_1639.json').write_text(json.dumps(approval,ensure_ascii=False,indent=2),encoding='utf-8')
r=Path(r'C:\ADHD_agent\CodexMemory\RECIPES.md');line='\n- **X3俱乐部基础动作·哈妮103603待机** → 自身正式RGBA立绘等比置于1080×1440灰底，SS固定镜头5秒微动，GRFal seadance25→video_remove_background→export_sbs_video(input_videos+quality)；对齐现役1620×1080/24fps/无音轨，先判SBS直通/预乘，实测直通色不再反预乘。leader已验造型/比例/5秒稳定；赛米拉同形象通过但长闭眼idle拒用，不得泛化视频定稿。入口=`C:\\ADHD_agent\\KB\\产出-本地化与美术\\X3\\俱乐部互动_两款补齐_20261119\\README.md`。（2026-11-19 用户授权leader过样）\n'
if 'X3俱乐部基础动作·哈妮103603待机' not in r.read_text(encoding='utf-8'):
 with r.open('a',encoding='utf-8') as f:f.write(line)
print('approval archived; approved Honey recipe indexed')
