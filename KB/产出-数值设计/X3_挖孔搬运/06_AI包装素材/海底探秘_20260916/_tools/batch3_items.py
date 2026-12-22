# -*- coding: utf-8 -*-
"""第 3 批（最后一批）12 件数据段。跑法：python run_batch.py --items batch3_items.py --batch 3

字段：(id, 中文名, EN描述, 目标bbox句, 锚图标记, 禁止元素, shape标注)
本批含 4 件异形（850237/850238/850239/850240），bbox 句里额外描述了缺角形状——
异形件的包围盒不是矩形，代码按长边铺正方形，所以描述要说清"整体轮廓像什么"。
"""

ITEMS = [
    ("850214", "人鱼之泪",
     "a vertical teardrop-shaped vial of luminous pale liquid, held in a delicate tarnished silver "
     "filigree cradle with a small cork top, faint inner glow",
     "CRITICAL: NARROW and TALL vertical object, roughly 170 x 340 px inside a 350x350 canvas",
     "ORIG:151106592",
     "any drink can, pull tab, ring pull or printed brand colour blocks", "2x1竖"),

    ("850215", "金锭",
     "a horizontal weathered gold ingot bar lying flat, trapezoid cross-section, rounded worn edges, "
     "a blank unstamped top face, faint scratches and tarnish",
     "The object must be WIDE and SHORT, roughly 340 x 170 px inside a 350x350 canvas",
     "ORIG:151106593",
     "any guitar slide tube, chrome cylinder or stringed-instrument accessory", "1x2横"),

    ("850219", "鱼饵盒",
     "a horizontal weathered wooden bait box lying closed, iron corner brackets and a simple latch, "
     "damp stained wood, a little seaweed caught on one corner",
     "The object must be WIDE and SHORT, roughly 340 x 170 px inside a 350x350 canvas",
     "ORIG:151106597",
     "any control knobs, foot pedal, electronic panel or jack sockets", "1x2横"),

    ("850226", "鲨鱼牙",
     "a single large shark tooth, triangular with a serrated edge and a pale ivory root, "
     "slight grey-blue tint, worn surface",
     "The object must be CENTRED, roughly 251 x 251 px inside a 350x350 canvas",
     "ORIG:151106604",
     "any guitar pick outline, plectrum shape or instrument accessory", "1x1"),

    ("850228", "黑珍珠",
     "a single large black pearl, deep iridescent dark surface with subtle green-violet sheen, "
     "resting in a small open oyster shell fragment",
     "The object must be CENTRED, roughly 251 x 251 px inside a 350x350 canvas",
     "ORIG:151106606",
     "any earbud, ear tip, silicone sleeve or cable", "1x1"),

    ("850229", "珍珠宝匣",
     "a vertical ornate treasure casket standing upright, mother-of-pearl inlaid panels in a "
     "tarnished silver frame, domed lid slightly open with a soft pearl glow inside",
     "CRITICAL: NARROW and TALL vertical object, roughly 227 x 340 px inside a 350x350 canvas",
     "ORIG:151106607",
     "any cake tiers, frosting, candles, or birthday/celebration decoration", "3x2高瘦"),

    ("850234", "鲛人骨笛",
     "a horizontal bone flute lying flat, pale carved whalebone with a row of finger holes, "
     "kelp cord wrapped at one end, scrimshaw-like engraved lines",
     "CRITICAL: extremely WIDE and FLAT horizontal object, roughly 340 x 85 px inside a 350x350 canvas, "
     "laid out perfectly horizontally",
     "ORIG:151106612",
     "any conductor baton, cork handle or plain white tapered rod", "1x4极扁横"),

    ("850236", "船桅残杆",
     "a vertical broken ship mast section standing upright, splintered top end, weathered timber with "
     "iron banding, a frayed rope stub and barnacle crusting near the base",
     "CRITICAL: extremely NARROW and TALL vertical object, roughly 85 x 340 px inside a 350x350 canvas, "
     "standing perfectly upright",
     "ORIG:151106614",
     "any sceptre orb, ornate gold finial or regalia decoration", "4x1极瘦竖"),

    ("850237", "燧发手铳",
     "a pirate flintlock pistol, long horizontal barrel with the grip angling down at the rear left, "
     "so the overall silhouette reads as a horizontal bar with one downward hook at one end; "
     "aged brass fittings, dark walnut grip, salt-pitted iron",
     "The object spans a WIDE area, roughly 340 x 227 px inside a 350x350 canvas, "
     "barrel horizontal and grip angled downward",
     "ORIG:151106615",
     "any sci-fi gun chassis, energy muzzle, glowing barrel vents or blue tech light", "2x3异形"),

    ("850238", "深海探灯",
     "a deep-sea searchlight: a bulky round brass lamp housing at the top with a thick glass lens, "
     "mounted on a vertical pipe stem that drops down from the right side of the housing, "
     "verdigris patina and rivets",
     "The object is TALL, roughly 227 x 340 px inside a 350x350 canvas, "
     "bulky lamp head on top with a narrow stem descending below it",
     "ORIG:151106616",
     "any sci-fi beacon casing, LED array or tech indicator strip", "4x2异形"),

    ("850239", "鲨齿短铳",
     "a pirate blunderbuss with a flared bell muzzle, long horizontal barrel with the stock angling "
     "down at the rear right, so the silhouette reads as a horizontal bar with one downward hook; "
     "shark-tooth motifs inlaid along the stock, aged brass and dark wood",
     "The object spans a WIDE area, roughly 340 x 227 px inside a 350x350 canvas, "
     "barrel horizontal and stock angled downward at one end",
     "ORIG:151106617",
     "any sci-fi gun chassis, violet energy glow or plasma coil", "2x3异形"),

    ("850240", "登船战斧",
     "a pirate boarding axe, a broad curved iron axe head at the top with a spike on the reverse, "
     "mounted on a short wooden haft angling down, so the silhouette reads as a wide head with a "
     "handle dropping from one side; rusted blade, leather-wrapped grip",
     "The object spans a WIDE area, roughly 340 x 227 px inside a 350x350 canvas",
     "CHEST",
     "any guitar-shaped axe body, strings, pickups, fretboard or headstock "
     "(the original asset is literally a guitar-shaped axe - none of that may survive)", "2x3异形"),
]
