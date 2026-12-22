import json,sys,os
P,X,L=sys.argv[1],sys.argv[2],float(sys.argv[3])
K=os.getcwd().replace(os.sep,'/')
src={'A':'seadance25（GRFal generate_video_8e66b9ac/e7c7051b 之一，图生视频取音轨）','B':'happyhorse（图生视频取音轨）'}[X]
d=json.load(open(P+'/plan_v1.3g_A_长吻音.json',encoding='utf-8'))
d['_说明']=f'星璃 v1.3i-{X}：长吻声来自视频模型 {src} 的音轨（用户 11-13「用视频模型出视频带声的，然后把声道弄下来」；豆包/GRFal 音效均被安全策略拦）。去低频+压气声+压缩；15.71 起铺满吻段，BGM/环境声 ×0.3，整片 -22。'
s=d['sfx'][-1];assert s['at']==15.71
s.update({'clip':K+f'/heroclub_qte_react_celeste_kiss_long_vid_{X}.wav','at':15.71,'lufs':L,'duck_bgm':0.3})
d['out_lufs']=-22
json.dump(d,open(P+f'/plan_v1.3i_{X}_视频音轨长吻.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
