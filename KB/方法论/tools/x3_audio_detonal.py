# v1.3j：给视频模型音轨长吻声去「中间杂音」。用户 11-16：「A感觉好点，但是总觉得中间有点杂音」。
# 频谱定位（spec 图见 v1.3j/）：①100–600Hz 持续底 + 1.3–2.3s / 3.3–4.2s 横向谐波条纹（有音高的哼/配乐残留）
#                              ②0.7–0.85s、4.9–5.2s 两团 500–4k 宽带气声。
# 用法: python detonal.py in.wav out.wav --lo-cut 900 --tonal-gain 0.08 --res-gain 0.35 [--blob 0.68,0.88 --blob 4.85,5.25 --blob-gain 0.3] [--click-tilt 7000]
#  - 低于 lo-cut 的 HPSS 谐波部分 ×tonal-gain，残差 ×res-gain；瞬态(唇音)不动。
#  - blob 段内 谐波+残差 全频 ×blob-gain（压气声，保唇音瞬态）。
#  - click-tilt: 瞬态分量在该频率以上按 (f0/f)^1 缓降，把满频咔嗒削软。
import argparse, numpy as np, librosa, soundfile as sf
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--lo-cut", type=float, default=900)
ap.add_argument("--tonal-gain", type=float, default=0.08)
ap.add_argument("--res-gain", type=float, default=0.35)
ap.add_argument("--hp", type=float, default=180, help="最终硬高通(Hz)，0=不做")
ap.add_argument("--blob", action="append", default=[], help="t0,t1 秒")
ap.add_argument("--blob-gain", type=float, default=0.3)
ap.add_argument("--click-tilt", type=float, default=0)
ap.add_argument("--low-gate", type=float, default=0, help=">0：lo-cut 以下全分量按时间门，没有 1.5-6k 唇音瞬态时 ×该值（唇音处放开）")
ap.add_argument("--blob-p", action="store_true", help="blob 段内瞬态分量也 ×blob-gain")
a = ap.parse_args()

y, sr = sf.read(a.src)
if y.ndim > 1: y = y.mean(1)
n_fft, hop = 4096, 256
S = librosa.stft(y, n_fft=n_fft, hop_length=hop)
H, P = librosa.decompose.hpss(S, kernel_size=(41, 17), margin=(1.0, 1.0))
R = S - H - P
f = librosa.fft_frequencies(sr=sr, n_fft=n_fft)[:, None]
t = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=hop)[None, :]
# 低频区平滑过渡（lo-cut 上下 200Hz 线性过渡）
w = np.clip((a.lo_cut + 200 - f) / 400, 0, 1)
gH = 1 - w * (1 - a.tonal_gain)
gR = 1 - w * (1 - a.res_gain)
gB = np.ones_like(t)
fd = 0.06
for b in a.blob:
    t0, t1 = map(float, b.split(","))
    m = np.clip(np.minimum((t - (t0 - fd)) / fd, ((t1 + fd) - t) / fd), 0, 1)
    gB = np.minimum(gB, 1 - m * (1 - a.blob_gain))
tilt = np.where(f > a.click_tilt, a.click_tilt / np.maximum(f, 1), 1.0) if a.click_tilt > 0 else 1.0
if a.hp > 0:
    hpm = np.clip((f - a.hp * 0.7) / (a.hp * 0.3), 0, 1)
else:
    hpm = 1.0
gP = gB if a.blob_p else 1.0
Y = H * gH * gB + R * gR * gB + P * tilt * gP
if a.low_gate > 0:
    fv = f[:, 0]
    hf = (np.abs(P[(fv >= 1500) & (fv < 6000)]) ** 2).sum(0)
    hfd = 10 * np.log10(hf + 1e-12); thr = np.percentile(hfd, 60)
    open_ = np.clip((hfd - thr) / 6, 0, 1)
    open_ = np.convolve(open_, np.ones(9) / 9, mode="same")  # ~50ms 平滑，防抽动
    open_ = np.maximum(open_, np.roll(open_, 6))  # 稍微延后关门(~30ms)
    gl = a.low_gate + (1 - a.low_gate) * np.clip(open_, 0, 1)
    Y = Y * (1 - w * (1 - gl[None, :]))
Y = Y * hpm
z = librosa.istft(Y, hop_length=hop, length=len(y))
sf.write(a.out, z.astype(np.float32), sr)
e = lambda X, lo, hi: 10 * np.log10((np.abs(X[(f[:, 0] >= lo) & (f[:, 0] < hi)]) ** 2).sum() + 1e-12)
print(a.out, "100-600Hz 能量 %.1f → %.1f dB；1.5-6k %.1f → %.1f dB" % (e(S, 100, 600), e(Y, 100, 600), e(S, 1500, 6000), e(Y, 1500, 6000)))
