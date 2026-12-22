"""券图标候选 A/B 展示图：透明棋盘底大图 + 现役道具格里的 256 实际效果 + 小尺寸可读性。"""
from mk import *


def card(name, label):
    big = load(ROOT / '券图标_v2_无月卡' / f'折扣券_{name}_2048.png')
    img = Image.new('RGBA', (900, 620), (245, 238, 225, 255))
    d = ImageDraw.Draw(img)
    for y in range(40, 480, 24):          # 棋盘底：看透明边
        for x in range(30, 470, 24):
            d.rectangle((x, y, x + 23, y + 23), fill=(205, 205, 205) if ((x - 30) // 24 + (y - 40) // 24) % 2 else (235, 235, 235))
    paste(img, big, (30, 40), (440, 440))
    text(img, (250, 520), f'{label}', 26, BROWN, 0, anchor='mm')
    text(img, (250, 556), '透明底原图', 20, (130, 100, 70), 0, anchor='mm')
    # 现役道具格里 256 / 130 / 80 三档
    for i, s in enumerate((200, 130, 80)):
        x, y = 520 + [0, 210, 210][i], [40, 40, 200][i]
        item_tile(img, ROOT / '券图标_v2_无月卡' / f'折扣券_{name}_256.png', (x, y), 'x1', s)
    text(img, (690, 330), '道具格里 200 / 130 / 80 px', 24, BROWN, 0, anchor='mm')
    return img


if __name__ == '__main__':
    print(save(card('A', 'A 版：三张叠放，票面更斜'), '0a_券图标候选A_v2'))
    print(save(card('B', 'B 版：两张叠放，更平'), '0b_券图标候选B_v2'))
