# v1.3i：吻声为主。HPSS 分开「持续的鼻息/轻哼」(H+残差) 和「唇音瞬态」(P)。
# H 全程压到 Hb，只在 [t0,t1] 留一小段轻哼(Hh，0.15s 淡变)；P 提 Pg 并 6.5k 以上缓降，防清脆变「弹珠」。
import sys, numpy as np, librosa, soundfile as sf
src, out = sys.argv[1], sys.argv[2]; Hb, Hh, Pg, t0, t1 = map(float, sys.argv[3:8])
y, sr = librosa.load(src, sr=48000, mono=True); hop = 256
S = librosa.stft(y, n_fft=2048, hop_length=hop)
Hm, Pm = librosa.decompose.hpss(S, kernel_size=(31, 17), margin=(1.0, 1.0))
res = S - Hm - Pm
f = librosa.fft_frequencies(sr=sr, n_fft=2048); t = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=hop)
g = np.full(len(t), Hb, np.float32); fd = 0.15
for i, tt in enumerate(t):
    if t0 - fd <= tt <= t1 + fd:
        w = min(1, (tt - (t0 - fd)) / fd, ((t1 + fd) - tt) / fd); g[i] = Hb + (Hh - Hb) * max(0, w)
tilt = np.where(f > 6500, (6500 / np.maximum(f, 1)) ** 1.0, 1.0)[:, None]
Y = Pm * Pg * tilt + (Hm + res) * g[None, :]
z = librosa.istft(Y, hop_length=hop, length=len(y)); sf.write(out, z.astype(np.float32), sr)
P = np.abs(Pm * Pg * tilt) ** 2; Hn = np.abs((Hm + res) * g[None, :]) ** 2
print(out, '唇音:气声 能量比 前 %.1f dB → 后 %.1f dB' % (10*np.log10((np.abs(Pm)**2).sum()/(np.abs(Hm+res)**2).sum()), 10*np.log10(P.sum()/Hn.sum())))
