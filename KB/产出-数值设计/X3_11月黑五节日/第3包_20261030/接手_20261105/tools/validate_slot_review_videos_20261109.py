"""Decode the final continuous QA clips, without changing their originals."""
from pathlib import Path
import json, subprocess, concurrent.futures
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
names=['06_卡册字号修复后全页回归','07_纪念卡字体修正后16语','02a_未满级卡兑换','02b_满级拦截与商品回归','08_累计奖励真实领取','09_单抽与十倍真实扣币','10_至尊宣传CG']
def check(name):
 p=D/(name+'_验收.mp4');assert p.is_file() and p.stat().st_size>0
 probe=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,avg_frame_rate:format=duration','-of','json',str(p)],capture_output=True,check=True)
 info=json.loads(probe.stdout)
 decoded=subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(p),'-an','-sn','-dn','-f','null','-'],capture_output=True,timeout=180)
 log=D/(name+'_完整解码.log');log.write_bytes(decoded.stderr or b'FULL_DECODE_EXIT_0\n')
 assert decoded.returncode==0 and not decoded.stderr,(name,decoded.returncode,decoded.stderr[:1000])
 print(name,'full decode OK',flush=True)
 return {'path':str(p),'bytes':p.stat().st_size,'probe':info,'full_decode_exit':decoded.returncode,'log':str(log)}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(check,names))
(D/'正式录屏_完整解码校验.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
