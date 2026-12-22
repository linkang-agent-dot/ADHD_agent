import json,sys,os
P,X=sys.argv[1:]
K=os.getcwd().replace(os.sep,'/')
d=json.load(open(P+'/plan_v1.3g_A_长吻音.json',encoding='utf-8'))
d['_说明']=f'星璃 v1.3h-{X}：长吻音换豆包 audio_scene 生成的整段持续吻声（11-13 用户：v1.3g 颗粒合成「跟弹珠的一样」「不是长吻」）。15.71 碰唇起铺满到片尾；吻声响时 BGM/环境声乘 0.3（duck_bgm），整片 -22 LUFS。'
s=d['sfx'][-1];assert s['at']==15.71
s.update({'clip':K+f'/heroclub_qte_react_celeste_kiss_long_doubao_{X}.wav','at':15.71,'lufs':-17,'duck_bgm':0.3})
d['out_lufs']=-22
json.dump(d,open(P+f'/plan_v1.3h_{X}_豆包长吻.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',X)
