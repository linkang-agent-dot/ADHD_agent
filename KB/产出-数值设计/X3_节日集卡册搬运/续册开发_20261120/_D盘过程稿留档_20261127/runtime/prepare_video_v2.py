from pathlib import Path
import json
root=Path(__file__).parent
j=json.loads((root/'recording-timeline.json').read_text(encoding='utf-8'))
extra=[('original-page3-r2-binding-state.json','R2第三章·双奖励','第三章826184：自选券1 + 英雄美酒2；普通背景Album_bg_Normal02不变。'),('handbook-r2-open.json','R2鉴赏家手册','手册首章1/9；首次54/BP0保留，核对九格监听绑定。'),('handbook-first-card-native-click.json','手册首格真实点击','原生按下/松开/点击，首卡详情打开，余卡x4；未执行回收。'),('actual-handbook-tip-gid.json','手册续轮章奖预览','原生章奖图标打开弹窗；实际Data.rewardID=826182，自选券x1。')]
for filename,title,note in extra:
    t=(root/filename).stat().st_mtime-j['started_wall'];assert 0<t<626.6
    j['steps'].append({'t':round(t,2),'state':title,'note':note,'verdict':'ok','issue':''})
for s in j['steps']:
    if s['state']=='R2原背景与续轮页奖并存':s['note']='首章页奖826155→826182；普通背景不变；首卡5→4，首次54/BP0保留。'
j['steps'].sort(key=lambda x:x['t'])
dest=root/'recording-timeline-v2.json';assert not dest.exists();dest.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
s=(root/'compose_review.py').read_text(encoding='utf-8')
s=s.replace("root/'recording-timeline.json'","root/'recording-timeline-v2.json'").replace('集卡册续册_合流交叉点补验.mp4','集卡册续册_合流交叉点补验_阶段标注版.mp4').replace("root/'compose-finished.json'","root/'compose-v2-finished.json'")
script=root/'compose_review_v2.py';assert not script.exists();script.write_text(s,encoding='utf-8')
print('Added 4 event markers from actual response file timestamps; preserved raw and first composed clip')
