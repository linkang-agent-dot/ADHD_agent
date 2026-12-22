from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');import x3_game_rec as rec,x3_review_rec as rr
raw=Path('C:/X3RecDrafts_20261109_slot_exchange_retry3');full=D/'02a_未满级卡兑换_原始连续录制.mp4';clip=D/'02a_未满级卡兑换_raw.mp4';out=D/'02a_未满级卡兑换_验收.mp4'
print(rec.build(str(raw),str(full)),flush=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(full),'-t','18.3','-an','-c:v','libx264','-crf','22','-preset','veryfast',str(clip)],check=True)
steps=[{'t':0,'state':'五张返场纪念卡','note':'真实货架，各卡单独一行，未满级卡可兑换'},{'t':4.8,'state':'未满级单卡兑换','note':'原生确认窗：150勋章换绿茵之星180079×1'},{'t':14,'state':'真实到账','note':'服务端ACK成功；150勋章扣除，返场卡解锁，次数减1'}]
print(rr.compose(str(clip),steps,str(out),title='返场纪念卡｜未满级单卡实际兑换',rules=['本地3080 / QA32584','原连续录制前18.3秒，无拼片','后续满级构造未达前置的部分保留原件，不作通过证据']),flush=True)
(D/'02a_未满级卡兑换_剪辑说明.json').write_text(json.dumps({'source':str(full),'range_seconds':[0,18.3],'continuous_trim_only':True,'remaining_failed_max_precondition_excluded':True,'fake_frames':False},ensure_ascii=False,indent=2),encoding='utf-8')
