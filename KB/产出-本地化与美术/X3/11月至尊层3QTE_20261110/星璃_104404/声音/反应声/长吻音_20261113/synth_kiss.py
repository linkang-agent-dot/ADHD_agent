"""星璃长吻音候选：GRFal 音效生成被安全策略拦（kiss/lip 任何措辞都拒），改用现有素材合成。
素材：src_pop_final.wav（星璃/艾琳娜同一个啵，唯一的唇音素材）、src_exhale.wav（星璃呼气，倒放当轻吸）。
做法：唇音颗粒床（啵的瞬态切成 30~70ms 小颗粒，随机变调/密度/音量，低通）+ 若干完整啵（变调、错开间隔）+ 呼气平稳段循环当气息底（填缝）+ 1~2 下倒放呼气当轻吸 + 结尾一下松唇 + 淡出。
用法：python synth_kiss.py  → cand_A.wav cand_B.wav（48k 单声道，未做响度，响度在混音/出 ogg 时对齐；内部已压缩限幅）"""
import numpy as np, subprocess
SR=48000
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).copy()
def save(p,x):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',p],input=x.astype(np.float32).tobytes(),check=True)
def resamp(x,r):  # r>1 = 升调变短
    n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def lowpass(x,fc):
    a=np.exp(-2*np.pi*fc/SR); y=np.zeros_like(x); s=0.0
    for i,v in enumerate(x): s=(1-a)*v+a*s; y[i]=s
    return y
def fade(x,i,o):
    x=x.copy(); n=len(x); i=min(i,n); o=min(o,n)
    if i: x[:i]*=np.linspace(0,1,i)
    if o: x[-o:]*=np.linspace(1,0,o)
    return x
pop=load('src_pop_final.wav'); on=int(0.055*SR); pop=pop[on-int(0.005*SR):]   # 啵起点
smack=fade(pop[:int(0.45*SR)],48,int(0.15*SR))
trans=pop[:int(0.09*SR)]
exh=load('src_exhale.wav'); exh=exh[int(0.04*SR):int(1.2*SR)]; inh=fade(exh[::-1],int(0.25*SR),int(0.2*SR))

def build(seed,dur,bed_rate,bed_gain,smacks,inhales,release_t,lp,tail,breath_gain=0.5):
    rng=np.random.default_rng(seed); out=np.zeros(int((dur+0.5)*SR))
    def add(x,t,g):
        i=int(t*SR); j=min(len(out),i+len(x)); out[i:j]+=x[:j-i]*g
    # 唇音颗粒床：持续的轻微湿润接触感，前后 0.4s 渐入渐出
    t=0.05
    while t<release_t-0.1:
        L=int(rng.uniform(0.03,0.07)*SR); st=int(rng.uniform(0,0.02)*SR)
        g=fade(trans[st:st+L],int(0.008*SR),int(0.02*SR))
        g=resamp(g,rng.uniform(0.75,1.35))
        env=min(1,t/0.4,(release_t-t)/0.4)
        add(g,t,bed_gain*env*rng.uniform(0.4,1.0))
        t+=min(rng.exponential(1/bed_rate),0.06)   # 颗粒间隔封顶 60ms，不出空洞
    # 气息底：呼气中段平稳那截（0.6~1.1s）交叉淡入循环铺满，压很低，填颗粒之间的缝（「持续」感主要靠它）
    seg=exh[int(0.55*SR):int(1.1*SR)]; seg=fade(seg,int(0.1*SR),int(0.1*SR)); step=len(seg)-int(0.1*SR)
    bt=0.0
    while bt<release_t:
        env=min(1,bt/0.5,max(0,(release_t-bt)/0.5)); add(seg,bt,breath_gain*env); bt+=step/SR
    for (ts,r,gn) in smacks: add(resamp(smack,r),ts,gn)
    for (ti,gi) in inhales: add(inh,ti,gi)
    add(resamp(smack,0.92),release_t,0.55)            # 松唇
    out=lowpass(out,lp)
    n=int((release_t+tail)*SR); out=out[:n]; out=fade(out,int(0.03*SR),int(tail*0.8*SR))
    return out/ (np.max(np.abs(out))+1e-9)*0.9

D=6.5   # 15.71 碰唇 → 22.21 成片结束
A=build(7,D,14.0,0.7,[(0.0,1.0,0.6),(1.15,0.93,0.35),(2.05,1.08,0.3),(3.9,0.97,0.38),(4.8,1.12,0.28)],[(2.55,0.6)],5.75,5200,0.7)
B=build(11,D,10.0,0.6,[(0.0,0.95,0.55),(1.6,0.9,0.32),(3.6,1.0,0.34)],[(0.8,0.5),(4.3,0.55)],5.55,3800,0.9)
def comp(p):  # 压峰值：啵和颗粒床的落差收到 PLR≈15dB 内，-22 LUFS 时峰值不过 -1dBFS
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-af','acompressor=threshold=-26dB:ratio=6:attack=1:release=60:makeup=2,alimiter=limit=0.7:attack=1:release=30',p+'.c.wav'],check=True)
    import os; os.replace(p+'.c.wav',p)
save('cand_A.wav',A); save('cand_B.wav',B); comp('cand_A.wav'); comp('cand_B.wav'); print(len(A)/SR,len(B)/SR)
