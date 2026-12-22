# -*- coding: utf-8 -*-
"""第 2 批 12 件的数据段。跑法：python gen_batch.py --items batch2_items.py
（gen_batch.py 未加该参数前，直接把下面的 ITEMS 粘进 gen_batch.py 的 items 变量亦可。）

字段：(id, 中文名, EN描述, 目标bbox句, 锚图标记, 禁止元素, shape标注)
锚图标记：'ORIG:<DK号>' = 用被替换的现役原件当锚
          'CHEST' / 'TRIDENT' / 'CLAM' = 用同批已通过的海洋件当锚（识别符强的件走这条）
"""

ITEMS = [
    ("850204", "鲨齿王冠",
     "an ornate crown made of curved shark teeth set into a weathered gold band, "
     "barnacle crusting on the band, worn and chipped",
     "The object must be WIDE and SHORT, roughly 340 x 227 px inside a 350x350 canvas",
     "ORIG:151106582",
     "any music note motif, studded rock-star ornament or spiked leather detail", "2x3横宽"),

    ("850206", "红珊瑚枝",
     "a horizontal branch of deep-red coral lying flat, knobbly textured surface, "
     "small side branches, dark crimson to rust tones",
     "CRITICAL: WIDE and FLAT horizontal object, roughly 340 x 113 px inside a 350x350 canvas",
     "ORIG:151106584",
     "any drum brush, wire bristles or metal ferrule grip", "1x3横条"),

    ("850208", "海妖权杖",
     "a vertical siren's scepter, a twisted coral-and-bone shaft topped with a spiral nautilus shell "
     "held in bronze claws, trailing kelp strands",
     "CRITICAL: NARROW and TALL vertical object, roughly 113 x 340 px inside a 350x350 canvas",
     "TRIDENT",
     "any microphone head, mesh ball grille, star ornament or mic-stand pole", "3x1竖条"),

    ("850209", "发光水母",
     "a vertical jellyfish, translucent domed bell with soft inner bioluminescent glow, "
     "long trailing tentacles below, pale teal and amber glow",
     "CRITICAL: NARROW and TALL vertical object, roughly 113 x 340 px inside a 350x350 canvas",
     "ORIG:151106587",
     "any glow stick tube, plastic handle or neon light rod", "3x1竖条"),

    ("850210", "深海提灯",
     "a vertical brass deep-sea lantern, riveted frame with thick round glass, "
     "warm amber flame inside, a carry ring on top, verdigris patina",
     "CRITICAL: NARROW and TALL vertical object, roughly 170 x 340 px inside a 350x350 canvas",
     "ORIG:151106588",
     "any plasma tube, cyan or violet tech glow, electronic housing", "2x1竖"),

    ("850213", "朗姆酒瓶",
     "a vertical dark glass rum bottle, thick round body tapering to a narrow neck, "
     "cork stopper, blank aged paper wrap with no printing, sand and algae residue",
     "CRITICAL: NARROW and TALL vertical object, roughly 170 x 340 px inside a 350x350 canvas",
     "ORIG:151106591",
     "any champagne bottle silhouette, gold foil neck wrap or celebratory bubbles", "2x1竖"),

    ("850216", "木质浮标",
     "a horizontal weathered wooden fishing buoy lying on its side, banded painted wood, "
     "rope loop at one end, chipped paint and algae",
     "The object must be WIDE, roughly 340 x 170 px inside a 350x350 canvas",
     "ORIG:151106594",
     "any speaker mesh grille, control buttons or plastic tech housing", "1x2横"),

    ("850217", "藏宝图残页",
     "a horizontal torn fragment of an old treasure map on aged parchment, burnt and ragged edges, "
     "faint engraved coastline lines and a small X mark, no readable writing",
     "The object must be WIDE, roughly 340 x 170 px inside a 350x350 canvas",
     "ORIG:151106595",
     "any ticket perforation, printed typography or barcode", "1x2横"),

    ("850218", "航海日志",
     "a horizontal closed leather-bound ship logbook lying flat, worn cover with a brass clasp, "
     "swollen water-stained pages, no lettering",
     "The object must be WIDE, roughly 340 x 170 px inside a 350x350 canvas",
     "ORIG:151106596",
     "any cassette reels, clear plastic window or tape shell", "1x2横"),

    ("850221", "青铜船钟",
     "a bronze ship's bell hanging from a short bracket, flared bell body with a clapper, "
     "verdigris patina, blank surface with no engraving",
     "The object must FILL a roughly square area, about 300 x 300 px inside a 350x350 canvas",
     "ORIG:151106599",
     "any speaker mesh, green tech glow or audio enclosure", "2x2"),

    ("850223", "航海六分仪",
     "a brass sextant, arc scale frame with index arm and a small telescope tube, "
     "aged brass with verdigris in the crevices",
     "The object must FILL a roughly square area, about 320 x 320 px inside a 350x350 canvas",
     "ORIG:151106601",
     "any camera lens, camera body, recording indicator light", "2x2"),

    ("850224", "海妖之镜",
     "an ornate circular hand mirror with a coral-and-bronze frame, tarnished silver glass surface, "
     "kelp motifs woven into the rim",
     "The object must FILL a roughly square area, about 300 x 300 px inside a 350x350 canvas",
     "CHEST",
     "any LED bead ring, ring-light housing or tripod mount", "2x2"),
]
