# -*- coding: utf-8 -*-
"""分层房间壳：平面地砖贴图 + 平面墙贴图 → 程序斜切成斜 45° 房间；门柱横梁是单独透明件贴到左墙。
意义：墙 / 地板 / 门柱是三个独立卖点，分层后可任意组合（15 墙 × 19 地板 × 14 门柱），不用每种组合都画一张整房。

用法: python compose_layered.py [地砖.png] [墙.png] [门洞透明件.png]
不带参数 = 用 05_分层拼接试验 里本次选用的三张。输出到 04_合成。
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_hall as CH  # 复用家具/人物摆放

K = CH.K
EXP = os.path.join(K, '05_分层拼接试验')

W, H = 2048, 1152
C = (1024, 380)          # 后墙角落的地面点
N = 4                    # 地板 N×N 块
TW, TH = 440, 220         # 一块地砖在屏幕上的菱形宽高（2:1 等距）
WALL_H = 360             # 墙高（屏幕 px）
WALL_PERIOD_TILES = 2.0  # 墙贴图一个周期（一根柱 + 一格墙板）对应几块地砖长


def floor_layer(tex):
    T = 512
    tex = tex.convert('RGB').resize((T, T), Image.LANCZOS)
    big = Image.new('RGB', (T * N, T * N))
    for i in range(N):
        for j in range(N):
            big.paste(tex, (i * T, j * T))
    # 屏幕 P = C + s*(TW/2/T, TH/2/T) + t*(-TW/2/T, TH/2/T)，求逆
    hx, hy = TW / 2, TH / 2
    a = T / 2 / hx; b = T / 2 / hy
    # s = a*(X-Cx) + b*(Y-Cy) ; t = -a*(X-Cx) + b*(Y-Cy)
    coef = (a, b, -a * C[0] - b * C[1], -a, b, a * C[0] - b * C[1])
    out = big.transform((W, H), Image.AFFINE, coef, Image.BICUBIC)
    mask = Image.new('L', (W, H), 0)
    L = (C[0] - N * hx, C[1] + N * hy); R = (C[0] + N * hx, C[1] + N * hy); F = (C[0], C[1] + 2 * N * hy)
    ImageDraw.Draw(mask).polygon([C, R, F, L], fill=255)
    return out, mask, L, R


def wall_strip(tex, length_tiles):
    tex = tex.convert('RGB')
    # 本次墙贴图: 中柱中心≈1024、右边柱中心≈2016 → 一个周期 = [1024, 2016)
    tex = tex.crop((1024, 0, 2016, tex.height))
    th = 512; tw = round(tex.width * th / tex.height)
    tex = tex.resize((tw, th), Image.LANCZOS)
    n = int(np.ceil(length_tiles / WALL_PERIOD_TILES)) + 1
    strip = Image.new('RGB', (tw * n, th))
    for i in range(n):
        strip.paste(tex, (i * tw, 0))
    px_per_tile = tw / WALL_PERIOD_TILES
    return strip.crop((0, 0, round(px_per_tile * length_tiles), th))


def wall_layer(strip, origin_floor, direction):
    """origin_floor = 墙底边起点(屏幕)，direction = 墙底边终点 - 起点。"""
    Lt, Ht = strip.size
    dx, dy = direction
    Ox, Oy = origin_floor[0], origin_floor[1] - WALL_H
    k = dy / dx
    a = Lt / dx
    e = Ht / WALL_H
    coef = (a, 0, -a * Ox, -k * e, e, (k * Ox - Oy) * e)
    out = strip.transform((W, H), Image.AFFINE, coef, Image.BICUBIC)
    mask = Image.new('L', (W, H), 0)
    p0 = origin_floor; p1 = (p0[0] + dx, p0[1] + dy)
    ImageDraw.Draw(mask).polygon([(p0[0], p0[1] - WALL_H), (p1[0], p1[1] - WALL_H), p1, p0], fill=255)
    return out, mask


def build_room(floor_tex, wall_tex, door_cut):
    room = Image.new('RGB', (W, H), (14, 10, 8))
    fl, fmask, L, R = floor_layer(floor_tex)
    strip = wall_strip(wall_tex, N)
    lw, lmask = wall_layer(strip, L, (C[0] - L[0], C[1] - L[1]))
    rw, rmask = wall_layer(strip, C, (R[0] - C[0], R[1] - C[1]))
    # 统一光源=左上：右墙(面朝左下)受光，左墙(面朝右下)偏暗
    lw = Image.eval(lw, lambda v: int(v * 0.82))
    room.paste(lw, (0, 0), lmask); room.paste(rw, (0, 0), rmask); room.paste(fl, (0, 0), fmask)
    # 墙脚环境光遮蔽
    ao = Image.new('L', (W, H), 0); d = ImageDraw.Draw(ao)
    d.line([L, C, R], fill=150, width=26)
    ao = ao.filter(ImageFilter.GaussianBlur(14))
    ao = Image.composite(ao, Image.new('L', (W, H), 0), fmask)
    room = Image.composite(Image.new('RGB', (W, H), (25, 12, 4)), room, ao.point(lambda v: v // 2))
    # 墙顶横梁：沿墙顶画一条深木线收边
    d2 = ImageDraw.Draw(room)
    top = [(L[0], L[1] - WALL_H), (C[0], C[1] - WALL_H), (R[0], R[1] - WALL_H)]
    d2.line(top, fill=(70, 38, 18), width=18)
    d2.line([(C[0], C[1] - WALL_H), C], fill=(60, 32, 14), width=10)
    # 门洞：镜像（AI 画成了朝左下）后贴左墙
    if door_cut is not None:
        door = door_cut.convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)
        door = door.crop(door.getbbox())
        dw = 470; door = door.resize((dw, round(door.height * dw / door.width)), Image.LANCZOS)
        # 门洞底边沿左墙，底部中心落在左墙底边 28% 处
        t = 0.28
        bx = L[0] + (C[0] - L[0]) * t; by = L[1] + (C[1] - L[1]) * t
        room = room.convert('RGBA')
        room.alpha_composite(door, (round(bx - dw / 2), round(by - door.height + dw * 0.25)))
        room = room.convert('RGB')
    return room


def main():
    a = sys.argv[1:]
    floor = a[0] if len(a) > 0 else os.path.join(EXP, 'floor_tile_flat_alt1.png')
    wall = a[1] if len(a) > 1 else os.path.join(EXP, 'wall_strip_flat.png')
    door = a[2] if len(a) > 2 else os.path.join(EXP, 'door_castle_iso_cut.png')
    room = build_room(Image.open(floor), Image.open(wall), Image.open(door) if os.path.exists(door) else None)
    room.save(os.path.join(EXP, '分层拼出的空房间.png'))
    full = CH.place_all(room)
    full.save(os.path.join(CH.OUT, 'FINAL_家具2D化_合成大厅_分层版.png'))
    # 三联并排：效果图 | 整张房间壳版 | 分层版
    eff = Image.open(os.path.join(CH.HALL, '01_效果图', 'FINAL_家园大厅效果图.png')).convert('RGB').resize((W, H))
    shell = Image.open(os.path.join(CH.OUT, 'FINAL_家具2D化_合成大厅.png')).convert('RGB')
    font = CH._font(48)
    tri = Image.new('RGB', (W, (H + 90) * 3), (24, 24, 24))
    d = ImageDraw.Draw(tri)
    for i, (im, cap) in enumerate([(eff, '① 10-20 效果图（纯 AI 想象，目标画风）'),
                                   (shell, '② 现有家具 + 房间皮 AI 重绘：房间整张画（墙/地板/门柱一次出）'),
                                   (full, '③ 同一批家具：房间分层拼（地板/墙=平面贴图程序斜切，门柱=独立透明件），可任意换搭')]):
        y = i * (H + 90)
        d.text((20, y + 18), cap, fill=(255, 230, 160), font=font)
        tri.paste(im, (0, y + 90))
    tri.save(os.path.join(CH.OUT, 'FINAL_三联对比_效果图vs整张壳vs分层.png'))
    print('ok')


if __name__ == '__main__':
    main()
