import json,subprocess,sys,tempfile
from pathlib import Path
import runtime_session3 as rs
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import x3_review_rec as rr
D=rs.ROOT;tempfile.tempdir=str(D/'tmp');steps=json.loads((D/'steps-raw.json').read_text(encoding='utf-8'))
for s in steps:
    s['state']=s['state'].replace('原UICardBook','原详情').replace('鉴赏家手册','手册').replace('_','·')
    if s['state']=='玩家信息·海域藏品入口':s['note']='从玩家信息的海域按钮开始'
    elif s['state']=='普通册·原章节详情':s['note']='原卡册详情，未拥有数量0'
    elif 'num=' in s['note']:
        s['note']=s['note'].split('；')[0]+'，实际卡位点击'
    elif s['state']=='独立活动入口·黑五活动中心':s['note']='黑五活动中心，点集卡册页签'
    elif s['state']=='再进海域藏品·仍原主书架':s['note']='经过独立节日入口后，海域仍原页'
out=D/'海域原界面与独立节日手册_完整实机_交付.mp4';assert not out.exists()
print(rr.compose(str(D/'raw.mp4'),steps,str(out),title='海域原界面与独立节日手册验证',rules=['实际海域、切册、章节、卡位与活动页签','黑五用原书架和详情；独立入口用手册','QA32693卡数量0；未购买、领奖或回收']),flush=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]).decode('utf-8'))
decode=subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],capture_output=True);assert decode.returncode==0,decode.stderr.decode('utf-8',errors='replace')
rs.save('delivery-video-probe.json',probe);(D/'delivery-video-decode.log').write_bytes(decode.stderr)
review=json.loads((D/'runtime-review.json').read_text(encoding='utf-8'));review.update(video=str(out),duration=probe['format']['duration'],video_decode_exit=0,visual_review_pending=True);rs.save('runtime-review.json',review)
for t in [20,55,74]:subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(out),'-frames:v','1',str(D/f'delivery-review-{t}.png')],check=True)
print('delivery compose and full decode verified')
