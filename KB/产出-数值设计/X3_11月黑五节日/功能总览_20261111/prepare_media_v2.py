"""v2 分享压缩版：在 v1 的基础上再压一档（长边≤1000、CRF32、无音轨），并加入 11-11 晚实机导览。
原片不动；输出 media/share_v2/<key>.mp4 + 海报 jpg，清单写 media_manifest_v2.json。"""
import pathlib,json,subprocess,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parent
V1=json.loads((ROOT/'media_manifest.json').read_text(encoding='utf-8'))
OUT=ROOT/'media'/'share_v2';OUT.mkdir(parents=True,exist_ok=True)
SRC={k:pathlib.Path(v['source']) for k,v in V1.items()}
SRC['tour']=ROOT/'media'/'tour_1111'/'黑五各活动页面导览_原片.mp4'
SRC['flashsale']=ROOT.parent/'3733阶段奖修复_20261112'/'_FINAL_3733阶段奖_买到2-5-10领取前后.mp4'  # 11-12 补
SRC['album_jump']=ROOT/'media'/'shots_1112'/'album_jump.mp4'  # 11-12 !5416 叠加实拍
# 11-12 每卡小片：从 11-11 导览的纯游戏原片按 TOUR_T 切 12.5 秒（页面打开约在 t-6.5，下一页约在 t+7.5）
from status_1112 import S as _S, TOUR_T as _T
RAW=ROOT/'media'/'tour_1111'/'tour_raw_游戏画面.mp4'
for _k in sorted({k for v in _S.values() for k in v['tour']}):
    SRC['tour_'+_k]=(RAW,max(0,_T[_k]-5.5),12.5)
SRC.pop('tour',None)  # 整段导览不再嵌入，改用分模块小片
def probe(p):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,pix_fmt','-show_entries','format=duration,size','-of','json',str(p)],capture_output=True,text=True,encoding='utf-8',check=True)
    return json.loads(r.stdout)
def work(item):
    key,src=item;cut=[]
    if isinstance(src,tuple):src,ss,du=src;cut=['-ss',str(ss),'-t',str(du)]
    assert src.is_file(),str(src);out=OUT/(key+'.mp4')
    if not out.exists():
        subprocess.run(['ffmpeg','-v','error',*cut,'-i',str(src),'-map','0:v:0','-vf',"scale=w='min(1000,iw)':h='min(1000,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",'-c:v','libx264','-crf','32','-preset','medium','-threads','3','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(out)],check=True)
    after=probe(out);poster=OUT/(key+'.jpg')
    if not poster.exists():
        t=min(5,max(0,float(after['format']['duration'])/3))
        subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(out),'-frames:v','1','-q:v','3',str(poster)],check=True)
    print(key,src.stat().st_size,'->',out.stat().st_size,flush=True)
    return key,{'source':str(src),'video':str(out),'poster':str(poster),'probe':after}
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:res=dict(pool.map(work,SRC.items()))
    (ROOT/'media_manifest_v2.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
    print('TOTAL',sum(pathlib.Path(v['video']).stat().st_size for v in res.values()))
