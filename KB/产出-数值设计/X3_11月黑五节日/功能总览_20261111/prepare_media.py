import pathlib,json,subprocess,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parent
MEDIA=ROOT/'media';MEDIA.mkdir(exist_ok=True)
BF=ROOT.parent
SLOT=BF/'第3包_20261030/P2界面搬运_R7_20261109/Unity验收_Codex_20261111'
OLD=BF/'第3包_20261030/接手_20261105/Unity实机_20261109'
ART=pathlib.Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\普通紫色_高级橙色_20261030\阶段奖改版_20261104')
SOURCES={
 'slot':SLOT/'老虎机_各功能实机导览.mp4',
 'special':pathlib.Path(r'D:\X3Rec3735_20261109\final_3735.mp4'),
 'coupon':pathlib.Path(r'D:\X3Coupon3740_Claude_20261110\rec\3740_part1_steps1-5.mp4'),
 'coupon_more':pathlib.Path(r'D:\X3Coupon3740_Claude_20261110\rec\3740_part2_steps6-7.mp4'),
 'coupon_points':pathlib.Path(r'D:\X3Coupon3740_Claude_20261110\rec\3740_points_rule_verify.mp4'),
 'siren':ART/'海妖阶段奖改版_界面三处与重登防重_ui_161337.mp4',
 'siren_claim':ART/'海妖阶段奖改版_真领2400档_挖格跨档_final_155101.mp4',
 'puzzle':BF/'海妖拼图_20261030/40铲合入_20261102/海妖拼图40铲_真实领奖重登防重_claims_162144.mp4',
 'album_book':pathlib.Path(r'D:\KB_录屏过程稿\产出-本地化与美术\X3\节日集卡册\UI复验_20261030\集卡册_标准布局完整复验.mp4'),
 'album_bundle':pathlib.Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\节日黑金皮肤礼包_20261031\Claude_UI包装_20261031\第5版\录屏\黑金礼包_UI第5版_验收录屏_FINAL.mp4'),
 'door':pathlib.Path(r'D:\KB_录屏过程稿\产出-本地化与美术\X3\黑五黑金门头_20261019\黑五门头_动效_实机录屏.mp4'),
 'oap':BF/'OAP网页累充/_FINAL_OAP黑五网页累充_beta全流程_20261026.mp4',
}
def probe(p):
 r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,pix_fmt,r_frame_rate','-show_entries','format=duration,size','-of','json',str(p)],capture_output=True,text=True,encoding='utf-8',check=True)
 return json.loads(r.stdout)
def work(item):
 key,src=item;assert src.is_file(),str(src);before=probe(src);out=MEDIA/(key+'.mp4')
 if not out.exists():
  subprocess.run(['ffmpeg','-v','error','-i',str(src),'-map','0:v:0','-vf',"scale=w='min(1400,iw)':h='min(1400,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",'-c:v','libx264','-crf','28','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(out)],check=True)
 after=probe(out);poster=MEDIA/(key+'.jpg')
 if not poster.exists():
  t=min(5,max(0,float(after['format']['duration'])/3))
  subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(out),'-frames:v','1','-q:v','3',str(poster)],check=True)
 print(key,src.stat().st_size,'->',out.stat().st_size,flush=True)
 return key,{'source':str(src),'video':str(out),'poster':str(poster),'source_probe':before,'probe':after}
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:result=dict(pool.map(work,SOURCES.items()))
 (ROOT/'media_manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print('MEDIA_READY',len(result),sum(pathlib.Path(v['video']).stat().st_size for v in result.values()),flush=True)
