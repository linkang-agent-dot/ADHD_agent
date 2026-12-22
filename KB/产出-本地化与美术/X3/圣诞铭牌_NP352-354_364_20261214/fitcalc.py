import sys, numpy as np, importlib.util
from PIL import Image
spec = importlib.util.spec_from_file_location('b', 'x3_nameplate_build_tol.py'); b = importlib.util.module_from_spec(spec)
sys.argv=['x','x','x']; spec.loader.exec_module(b)
def box(im, tail):
    a = np.array(im.getchannel('A')) > 128; H, W = a.shape
    c0, c1 = b.longest_plain(a, 0); r0, r1 = b.longest_plain(a, 1)
    col, row = a[:, (c0 + c1) // 2], a[(r0 + r1) // 2, :]
    T, B = int(np.argmax(col)), int(H - 1 - np.argmax(col[::-1]))
    L, R = int(np.argmax(row)), int(W - 1 - np.argmax(row[::-1]))
    return W, H, L, R, T, B
NP = 'E:/X3Worktrees/xmas-nameplate-1214/client/Assets/Res/UI/Chat/Sprite/Nameplate/'
for i in sys.argv[1:] if False else []: pass
