"""Trim continuous passing sections; keep every original recording untouched."""
from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');import x3_review_rec as rr
jobs=[('01_老虎机主界面与真实抽奖_raw.mp4',24.5,17.3,'09_单抽与十倍真实扣币',[
 {'t':0,'state':'真实单抽','note':'原生抽奖按钮；服务端扣1币，回包展示实际到账奖励'},
 {'t':9.1,'state':'切换十倍','note':'原生倍率按钮1→5→10；不是十次独立抽奖'},
 {'t':11.1,'state':'十倍抽奖','note':'服务端再扣10币；总消耗11币，与余额回读一致'}]),
 ('04_记录CG每日兑换与BP累充_raw.mp4',7.6,17.4,'10_至尊宣传CG',[
 {'t':0,'state':'至尊宣传CG','note':'点击老虎机原生宣传按钮，使用已确认视频资源'},
 {'t':12,'state':'播放后返回','note':'原视频完整播放后回到老虎机；无桌面操作'}])]
receipts=[]
for src,start,duration,name,steps in jobs:
 clip=D/(name+'_raw.mp4');out=D/(name+'_验收.mp4');assert not clip.exists() and not out.exists()
 subprocess.run(['ffmpeg','-v','error','-ss',str(start),'-i',str(D/src),'-t',str(duration),'-an','-c:v','libx264','-crf','22','-preset','veryfast',str(clip)],check=True)
 print(rr.compose(str(clip),steps,str(out),title=name.split('_',1)[1],rules=['原连续录屏单段裁取，无拼片','最终布局与套装提示以06号录像为准','数值未改，不伪造支付/奖励回包']),flush=True)
 receipts.append({'source':str(D/src),'start':start,'duration':duration,'trimmed_continuous':str(clip),'review':str(out),'frames_fabricated':False})
(D/'正式验收片段_原件与裁取说明.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf-8')
