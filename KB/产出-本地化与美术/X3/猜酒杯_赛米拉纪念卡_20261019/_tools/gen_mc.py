# usage: python gen_mc.py <batch_name>   (writes pending x3-media task jsons, prints ids)
# 猜酒杯「窖藏侍酒师·赛米拉」纪念卡卡面生成器。写法照 黑五大富翁纪念卡_20261019\_tools\gen_mc.py（P1 r3 画风）。
import json, datetime, secrets, time, os, sys
TD = r'C:\Users\linkang\.claude\skills\x3-media\state\tasks'
OUT = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\猜酒杯_赛米拉纪念卡_20261019'
REF = OUT + r'\_参考图'
FR = REF + r'\frame_only_sapphire_from_frost.png'
MEM = REF + r'\samira_t2_memory_1.png'
SKIN = REF + r'\samira_skin05_首帧.png'
HEAD = REF + r'\samira_skin05_head.png'
RAW = OUT + r'\_raw'
NOTES = "实底图：禁跑 remove_background / verify_transparency。model 与 aspect_ratio 原样传，不要改。num_images=2。提交后直接回 TASK_DONE <id> pending_poll <grfal_task_id>，主 agent 用 poll_grfal.py 轮询下载。内容闸拦截时别用 rescue.suggested 重提，原样回报。提交前逐字核对：prompt 与 reference_images 必须取自本 task json，别和其他任务混。"

def STYLE(n='FIRST'):
    return (f"ART STYLE: EXACTLY the same rendering style as the {n} reference image, which is the official game character art: clean semi-painterly rendering, bright, luminous and airy colours, crisp clean outlines, smooth yet dimensional skin shading, and a youthful, refined, beautiful face identical to that reference. "
            "NOT a heavy dark oil painting, NOT aged or mature-looking, NOT chibi, no oversized cartoon eyes. ")
NOTXT = "Absolutely NO text, NO letters, NO words, NO numbers, NO logo, NO watermark anywhere, NO labels on the bottles."
ID = ("The character is Samira, the exact same young woman as in the FIRST reference image (the third image is her face close-up): long wavy pink hair swept over one shoulder, a small gold grapevine-leaf hair ornament, blue eyes, fair skin, a gentle confident smile. ")
COST = ("COSTUME LOCK: EXACTLY her sommelier outfit from the FIRST reference image - cream silk blouse with rolled sleeves, deep burgundy velvet waistcoat with brass buttons, a silver tasting-cup pendant on a chain, a long dark brown leather sommelier apron tied at the waist over a burgundy skirt, a gold cuff bracelet, burgundy ankle boots - same garments, same colours, same coverage. Do NOT invent new garments. ")
COMP = ("COMPOSITION: a close medium shot framed from mid-thigh up; her knees, lower legs and feet are OUT of the frame. Her figure fills about 80 to 85 percent of the card height; her face sits at about one third from the top of the card, large, bright and clearly readable. The scene stays BEHIND her as a softer background with real depth; she is well lit and clearly separated from it. "
        "LIGHTING: warm golden candle light and lantern glow on her face, a soft amber rim light on her hair and shoulders, cellar shadows layered but not murky. Anatomically correct, five fingers per hand, NO twisted torso. ")
FRAME = ("CARD FRAME: the whole image is ONE vertical 2:3 premium memorial collectible card. Its ornate gold filigree card frame, corner flourishes, the four corner gems, the top-center ornament and the bottom-center gem medallion must be IDENTICAL in design, thickness and placement to the frame of the SECOND reference image; but the gems are deep wine-red rubies with a warm gold sparkle. Use the SECOND reference image ONLY for that card frame. The frame runs along all four edges of the image. " + NOTXT)
MEMFMT = ("FORMAT: a vertical 9:16 full-bleed story CG illustration filling the whole canvas edge to edge. NO card frame, NO border, NO vignette box. First-person point of view of the viewer, who is with her in the scene; she is the clear focus, shown from head to thigh, face clearly readable, warm eye contact with the viewer. Use the LAST reference image ONLY as the example of this story-CG composition language (full bleed, point of view, character scale) - do NOT copy its character, outfit, scene or rendering style. "
          "Anatomically correct: shoulders, chest, waist and hips connect naturally; NO twisted torso, NO extra or missing limbs, EXACTLY five fingers on each visible hand. Do NOT add any new prop that is not described. " + NOTXT)

# face1 不抄立绘（立绘 = 白底站立、一手酒杯一手酒瓶）：换场景、换动作
f1_A = (STYLE() + ID + COST + "SCENE (background): deep inside an old vaulted stone wine cellar - brick arches receding into warm shadow, tall oak racks full of dusty bottles, several big oak barrels, iron candle holders and a hanging brass lantern. "
        "POSE (NOT the pose of the reference): she stands behind an old oak tasting barrel used as a table, in a relaxed three-quarter view toward the viewer, gracefully pouring deep red wine from a crystal decanter into exactly ONE wine glass standing on the barrel top; she glances up at the viewer with a knowing, inviting smile. Exactly ONE decanter and ONE glass. " + COMP + FRAME)
f1_B = (STYLE() + ID + COST + "SCENE (background): a curved stone staircase leading down into a candle-lit wine cellar, wall sconces with warm flames, oak barrels and bottle racks glowing below. "
        "POSE (NOT the pose of the reference): she has stopped on the stairs facing the viewer in a relaxed three-quarter view, holding up a small brass candle lantern in one hand at shoulder height so its glow lights her face, and cradling exactly ONE old dusty wine bottle against her waist with the other arm; her head tilted slightly, as if inviting the viewer to follow her down. Her body faces the viewer, NOT looking back over her shoulder. " + COMP + FRAME)
m1 = (STYLE() + ID + COST + "SCENE: a warm candle-lit tasting corner in the wine cellar - an oak barrel used as a little table, a candle, two wine glasses. "
      "ACTION: she leans slightly toward the viewer across the barrel, holding exactly ONE glass of red wine by its stem out toward the viewer as if teaching the viewer how to taste it, her other hand lightly raised with one finger, a playful, encouraging smile. The viewer's own hand (a man's hand in a dark coat sleeve) enters from the bottom edge of the frame, about to take the glass. " + MEMFMT)
m2 = (STYLE() + ID + "OUTFIT: her cream silk blouse with rolled sleeves and burgundy velvet waistcoat from the first reference image, the leather apron taken off, her pink hair let down loosely. "
      "SCENE: late at night in the quietest back vault of the cellar - one tall old oak rack, a single iron candelabra with three candles, the rest in soft warm darkness. "
      "ACTION: she sits on a low oak barrel facing the viewer, holding exactly ONE very old dusty wine bottle with both hands in her lap, the cork already drawn and lying beside her, looking up at the viewer with a tender, a little shy smile, as if she has kept this one bottle only for the viewer. " + MEMFMT)

f1_B2 = f1_B.replace("holding up a small brass candle lantern in one hand at shoulder height so its glow lights her face, and cradling exactly ONE old dusty wine bottle against her waist with the other arm; her head tilted slightly, as if inviting the viewer to follow her down.", "holding a small brass candle lantern up in one hand so its glow lights her face, her other hand resting on the stone balustrade; her head tilted slightly with a welcoming smile, as if inviting the viewer to follow her down to the cellar.")

# ---------- r2：吸引力（用户 10-19「太没吸引力了，换一轮设计」）----------
# 对照用户认可的 93 夜玫瑰 / 97 艾琳娜：主题色浓的华丽场景 + 有张力的姿势（回眸 / 翘腿坐 / 开衩长腿）+ 收藏感，不是「上班的侍酒师」
GLAM = ("MOOD AND DIRECTION: a glamorous, radiant, high-end collectible portrait with strong visual impact - rich saturated palette of deep wine red, burgundy velvet and warm candle gold, dramatic cinematic lighting with a bright warm key light on her face and body, glowing rim light, sparkling highlights on glass and crystal. She is confident, elegant and charming, a little playful, looking straight at the viewer. "
        "")  # r2 版写了 alluring +「开衩露长腿」，muse 连拦 C/D，r2c 起去掉
FULL = ("COMPOSITION: her whole figure is shown, from head to her ankle boots, filling about 85 percent of the card height; face large, bright and clearly readable in the upper third. The background has real depth and grandeur behind her. Anatomically correct, five fingers per hand, NO twisted torso, legs natural. ")
f1_C = (STYLE() + ID + COST + GLAM + "SCENE: a grand underground banquet hall inside a wine cellar - huge crystal chandeliers blazing with candles, vaulted stone arches, walls of glowing bottle racks, a long banquet table with deep red velvet cloth, gold candelabras, crystal decanters and grapes. "
        "POSE: she sits sideways on the edge of the long banquet table, legs elegantly crossed so the slit reveals one leg, leaning back on one hand, holding exactly ONE glass of red wine with its rim lightly touching her lower lip, eyes on the viewer with a teasing smile. Exactly ONE glass in her hand. " + FULL + FRAME)
f1_D = (STYLE() + ID + COST + GLAM + "SCENE: a moonlit vineyard terrace in front of a glowing old chateau at night - rows of vines heavy with dark grapes, a large silver-white full moon, warm lantern light from the chateau windows, fireflies of gold light. "
        "POSE: she sits on the rim of an old stone wine press filled with grapes, one leg extended through the skirt slit, raising exactly ONE glass of red wine up toward the moon so the moonlight shines through the wine, turning her face to the viewer with a radiant smile. " + FULL + FRAME)
f1_E = (STYLE() + ID + COST + GLAM + "SCENE: a candle-lit spiral stone staircase inside a grand wine cellar, iron sconces with warm flames, dozens of candles on the steps, wine racks and big oak barrels glowing below, rose petals and grape leaves on the steps. "
        "POSE: she is walking UP the stairs away from the viewer and has stopped to look back over her shoulder at the viewer with an inviting smile - her shoulders, back and hips turned smoothly in ONE natural direction, a graceful S-curve, NO broken waist; one hand on the iron railing, the other hand holding exactly ONE wine bottle by its neck down by her side; her long pink hair cascading down her back. " + FULL + FRAME)
f1_F = (STYLE() + ID + COST + GLAM + "SCENE: the heart of a vaulted wine cellar at night, many candles and a glowing chandelier behind her creating a strong warm golden backlight and bokeh. "
        "ACTION (a dramatic dynamic moment): she throws her head back joyfully and raises exactly ONE wine glass high in a celebratory toast, the red wine leaping out of the glass in a beautiful glossy arc of splashing droplets that catch the golden light; her long pink hair and the apron tails swing with the motion; her other hand on her hip. " + FULL + FRAME)

GPT34F1 = ("FORMAT: the image is a 3:4 portrait canvas. In the CENTER of the canvas stands ONE premium memorial collectible card whose own shape is a 2:3 portrait rectangle: the card's top and bottom edges touch the top and bottom of the canvas, and on the LEFT and RIGHT of the card there are two narrow EMPTY strips of plain flat pure black (#000000), each about 6 percent of the canvas width, with nothing drawn in them. "
           "The card has an ornate gold filigree frame with corner flourishes and deep wine-red ruby gems at the corners, the top center and the bottom-center medallion, IDENTICAL in design to the frame of the SECOND reference image. " + NOTXT)
f1_C2 = (STYLE() + ID + COST + GLAM + "SCENE: a grand underground banquet hall inside a wine cellar - huge crystal chandeliers blazing with candles, vaulted stone arches, walls of glowing bottle racks, a long banquet table with deep red velvet cloth, gold candelabras, crystal decanters and grapes. "
         "POSE: she sits sideways on the edge of the long banquet table with her legs crossed at the knee, leaning back slightly on one hand, raising exactly ONE glass of red wine toward the viewer in a warm toast, eyes on the viewer with a charming smile. Exactly ONE glass in her hand. " + FULL + GPT34F1)

# ---------- r3（用户 10-19：服装可换配色但要像侍酒师；F 太二次元调画风；C/D 动作僵）----------
STYLE3 = ("ART STYLE: premium semi-realistic painterly fantasy game card illustration - realistic human proportions and anatomy, rich detailed painted rendering with soft natural skin shading, realistic fabric textures (velvet, silk, leather), cinematic lighting. Her face: the same beautiful young woman as in the FIRST reference image, refined and natural features, natural-sized eyes, early twenties. "
          "NOT anime, NOT manga, NOT cel-shaded, NO oversized eyes, NOT doll-like, NOT chibi; also NOT a dark muddy oil painting. ")
ID3 = ("The character is Samira, the exact same young woman as in the FIRST reference image (the third image is her face close-up): long wavy pink hair, a small gold grapevine-leaf hair ornament, blue eyes, fair skin. ")
def COST3(vest, blouse, apron, skirt, metal):
    return ("OUTFIT: an elegant sommelier outfit with the SAME cut and pieces as in the FIRST reference image, but in a NEW colour scheme: a " + vest + " velvet waistcoat with " + metal + " buttons, a " + blouse + " silk blouse with rolled sleeves, a silver tasting-cup pendant on a chain, a long " + apron + " leather sommelier apron tied at the waist over a " + skirt + " skirt, a gold cuff bracelet, ankle boots. "
            "It must clearly read as a wine sommelier. Do NOT invent other garments. ")
C_BG = COST3("black", "ivory", "black", "black", "gold")
C_GR = COST3("deep emerald green", "champagne", "dark brown", "deep emerald green", "gold")
C_NV = COST3("midnight navy blue", "white", "black", "midnight navy blue", "gold")
C_WR = COST3("deep burgundy", "cream", "dark brown", "burgundy", "brass")
LIGHT3 = ("LIGHTING AND MOOD: a glamorous, radiant, high-end collectible portrait with strong visual impact, dramatic cinematic lighting, a bright warm key light on her face, glowing rim light, sparkling highlights on glass and crystal. She looks at the viewer, confident and charming. ")
MOVE = ("BODY: a natural, relaxed, living pose caught mid-motion - weight shifted onto one leg, shoulders and hips at different angles in a graceful S-curve, head slightly tilted, hair and clothing moving; NOT a stiff, symmetrical or posed-for-a-photo stance. ")
FULL3 = ("COMPOSITION: her whole figure from head to boots fills about 85 percent of the card height, face large and clearly readable in the upper third, background with depth and grandeur behind her. Anatomically correct, five fingers per hand, NO twisted torso. ")
f3_C = (STYLE3 + ID3 + C_BG + LIGHT3 + "SCENE: a grand underground banquet hall in a wine cellar - crystal chandeliers blazing with candles, vaulted stone arches, glowing bottle racks, a long banquet table with a black-and-gold cloth, gold candelabras, grapes and crystal glasses. "
        "ACTION: she has one knee on a velvet banquet chair and leans forward across the table toward the viewer, raising a crystal decanter high in one hand and pouring a long ribbon of red wine down into exactly ONE glass standing on the table in front of the viewer, laughing with delight as she pours; her hair falls forward over one shoulder. Exactly ONE decanter. " + MOVE + FULL3 + GPT34F1)
f3_D = (STYLE3 + ID3 + C_GR + LIGHT3 + "SCENE: a moonlit vineyard at night in front of a glowing old chateau - rows of vines heavy with dark grapes, a large silver-white full moon, warm lantern light, gold fireflies, a soft night breeze. "
        "ACTION: she is walking between the vine rows toward the viewer, caught mid-stride, a wicker basket of dark grapes resting on her hip under one arm, her other hand tucking a strand of wind-blown hair behind her ear, smiling warmly at the viewer. " + MOVE + FULL3 + GPT34F1)
f3_E = (STYLE3 + ID3 + C_NV + LIGHT3 + "SCENE: a candle-lit spiral stone staircase inside a grand wine cellar, iron sconces with warm flames, many candles on the steps, wine racks and big oak barrels glowing below, rose petals on the steps. "
        "POSE: she is walking UP the stairs away from the viewer and has stopped to look back over her shoulder at the viewer with an inviting smile - shoulders, back and hips turning smoothly in one natural direction, a graceful S-curve, NO broken waist; one hand on the iron railing, the other hand holding exactly ONE wine bottle by its neck; her long pink hair cascading down her back. " + FULL3 + GPT34F1)
f3_F = (STYLE3 + ID3 + C_WR + LIGHT3 + "SCENE: the heart of a vaulted wine cellar at night, many candles and a glowing chandelier behind her creating a strong warm golden backlight and bokeh. "
        "ACTION (a dramatic dynamic moment): she throws her head back with a joyful laugh and raises exactly ONE wine glass high in a celebratory toast, the red wine leaping out of the glass in a glossy arc of droplets that catch the golden light; her long pink hair and the apron tails swing with the motion; her other hand on her hip. " + MOVE + FULL3 + GPT34F1)

# ---------- r4：face1 定 C1（用户 10-19「C1 可以的，继续做私密卡面和剧情」）----------
F1 = OUT + r'\_FINAL\samira_t3_face1_1360x2048.png'
ANCHOR4 = ("This is the SECOND face of the same memorial card shown in the SECOND reference image: later the same night, after the banquet, in the same place. Use the SECOND reference image as the anchor for the location (the grand underground banquet hall in the wine cellar, crystal chandeliers with candles, vaulted stone arches, glowing bottle racks, the long banquet table with the black-and-gold cloth, gold candelabras, grapes), the palette, the lighting, the rendering style, and EXACTLY the same ornate gold card frame with the same deep wine-red ruby gems and the same bottom-center gem medallion - do NOT copy its pose. ")
POSE4 = ("POSE: she sits sideways on the edge of the long banquet table, the party over, candles burned low; she leans back slightly on one hand placed on the table, her legs crossed at the knee, her other hand loosely holding exactly ONE glass of red wine by the stem resting on her knee; head tilted, a soft, private, confident smile, direct eye contact. Her head, shoulders, chest and hips face the SAME direction toward the viewer, NO twisting at the waist. "
         "FRAMING: from her crown down to just below the knees, her figure filling about 85 percent of the card height, face large and clearly readable in the upper third. Correct anatomy, five fingers per hand. ")
OUT_SLIP = ("OUTFIT (her private after-hours attire, black and gold palette): a long black silk slip nightgown with slender shoulder straps, fine gold lace trim along the neckline and hem and a tailored slit along one side seam; her ivory silk blouse worn open and slipping off her shoulders like a light robe; the gold grapevine hair ornament and the silver tasting-cup pendant; her pink hair let down. ")
OUT_LING = ("OUTFIT (her private after-hours attire, black and gold palette): a coordinated black lace lingerie set with fine gold embroidery and small gold grapevine-leaf accents - a refined bra and matching briefs - with her ivory silk blouse worn open and draped around her shoulders and arms like a light robe; the gold grapevine hair ornament and the silver tasting-cup pendant; her pink hair let down. ")
F2END4 = ("Mood: a more private, intimate and confident collectible portrait than the first face, elegant rather than explicit. ")
m1_4 = (STYLE3 + ID3 + C_BG + "SCENE: a warm candle-lit tasting corner of the grand banquet hall in the wine cellar - an oak barrel used as a little table, a gold candelabra, two crystal glasses, crystal chandeliers glowing behind. "
        "ACTION: she leans slightly toward the viewer across the barrel, holding exactly ONE glass of red wine by its stem out toward the viewer as if teaching the viewer how to taste it, her other hand lightly raised with one finger, a playful, encouraging smile. The viewer's own hand (a man's hand in a dark coat sleeve) enters from the bottom edge of the frame, about to take the glass. " + MEMFMT)
m2_4 = (STYLE3 + ID3 + "OUTFIT: her ivory silk blouse with rolled sleeves and black velvet waistcoat with gold buttons, the leather apron taken off, her pink hair let down loosely. "
        "SCENE: late at night in the quietest back vault of the wine cellar - one tall old oak rack of dusty bottles, a single iron candelabra with three candles, the rest in soft warm darkness. "
        "ACTION: she sits on a low oak barrel facing the viewer, holding exactly ONE very old dusty wine bottle with both hands in her lap, the cork already drawn and lying beside her, looking up at the viewer with a tender, a little shy smile, as if she has kept this one bottle only for the viewer. " + MEMFMT)

# ---------- r5（用户 10-19：slip1 换场景，太雷同；剧情2 的衣服跟 slip1 一样）----------
FRAMEONLY5 = ("Use the SECOND reference image ONLY for the card frame and rendering quality: EXACTLY the same ornate gold card frame with the same deep wine-red ruby gems and the same bottom-center gem medallion. Do NOT copy its location, table, chandeliers or pose - this is a DIFFERENT, more private place. ")
F2END5 = ("FRAMING: from her crown down to just below the knees, her figure filling about 85 percent of the card height, face large and clearly readable in the upper third. Correct anatomy, five fingers per hand, her head, shoulders, chest and hips facing the SAME direction, NO twisted torso. "
          "Mood: a more private, intimate and confident collectible portrait, elegant rather than explicit. ")
fs1 = (STYLE3 + FRAMEONLY5 + ID3 + OUT_SLIP + "SCENE: her own private tasting room above the cellar late at night - a crackling stone fireplace casting warm orange firelight, a wall of dark wood wine cabinets with glowing glass doors, a small round table with a crystal decanter and grapes, a deep red velvet chaise longue, a thick rug, soft candlelight. "
       "POSE: she reclines on the velvet chaise longue in a relaxed three-quarter view toward the viewer, propped on one elbow on the cushioned arm, her legs drawn up gracefully along the chaise, her other hand loosely holding exactly ONE glass of red wine; head resting slightly on her hand, a soft, private smile, direct eye contact. " + F2END5 + GPT34F1)
fs2 = (STYLE3 + FRAMEONLY5 + ID3 + OUT_SLIP + "SCENE: a tall gothic arched window in an upper room of the old chateau at night, the window open, a large silver-white full moon over moonlit vineyards and the distant valley outside, a gentle night breeze moving sheer ivory curtains, a candle on the deep stone window sill. "
       "POSE: she sits sideways on the deep stone window sill, her back leaning against the window frame, one knee drawn up, the other leg hanging down, gently swirling exactly ONE glass of red wine in one hand, turning her face to the viewer with a soft, dreamy smile; cool moonlight rims her silhouette while the warm candle lights her face. " + F2END5 + GPT34F1)
m2_5 = (STYLE3 + ID3 + OUT_SLIP + "SCENE: late at night in the quietest back vault of the wine cellar - one tall old oak rack of dusty bottles, a single iron candelabra with three candles, the rest in soft warm darkness. "
        "ACTION: she sits on a low oak barrel facing the viewer, holding exactly ONE very old dusty wine bottle with both hands in her lap, the cork already drawn and lying beside her, looking up at the viewer with a tender, a little shy smile, as if she has kept this one bottle only for the viewer. " + MEMFMT)

B = {
 'r5': [
  ("赛米拉纪念卡 face2 r5 S1 壁炉品酒室贵妃椅（slip 服装保留，换场景）", "gpt", "auto", fs1, [SKIN, F1, HEAD], RAW, "sm_face2_r5_S1_{n}.png"),
  ("赛米拉纪念卡 face2 r5 S2 月下拱窗窗台（slip 服装保留，换场景）", "gpt", "auto", fs2, [SKIN, F1, HEAD], RAW, "sm_face2_r5_S2_{n}.png"),
  ("赛米拉纪念卡 memory_2 r5 只为你留的那一瓶（服装=slip1 黑丝睡裙+象牙白衬衫披肩）", "gpt", "portrait_16_9", m2_5, [SKIN, HEAD, MEM], RAW, "sm_memory2_r5_c{n}.png"),
 ],
 'r4': [
  ("赛米拉纪念卡 face2 r4 c1：锚 C1 宴会厅同框，散场后侧坐长桌，黑丝睡裙金蕾丝+象牙白衬衫当披肩（gpt 3:4）", "gpt", "auto", STYLE3 + ANCHOR4 + ID3 + OUT_SLIP + POSE4 + F2END4 + GPT34F1, [SKIN, F1, HEAD], RAW, "sm_face2_r4_slip_{n}.png"),
  ("赛米拉纪念卡 face2 r4 c2：同上，黑金蕾丝成套内衣+象牙白衬衫敞开披肩（gpt 3:4）", "gpt", "auto", STYLE3 + ANCHOR4 + ID3 + OUT_LING + POSE4 + F2END4 + GPT34F1, [SKIN, F1, HEAD], RAW, "sm_face2_r4_ling_{n}.png"),
  ("赛米拉纪念卡 memory_1 r4 第一杯（半写实 + 黑金配色）", "gpt", "portrait_16_9", m1_4, [SKIN, HEAD, MEM], RAW, "sm_memory1_r4_c{n}.png"),
  ("赛米拉纪念卡 memory_2 r4 只为你留的那一瓶（半写实 + 黑金配色）", "gpt", "portrait_16_9", m2_4, [SKIN, HEAD, MEM], RAW, "sm_memory2_r4_c{n}.png"),
 ],
 'r3': [
  ("赛米拉纪念卡 face1 r3 C 酒窖盛宴·黑金：单膝跪椅前倾越桌高举醒酒器倒酒（去僵）", "gpt", "auto", f3_C, [SKIN, FR, HEAD], RAW, "sm_face1_r3_C_{n}.png"),
  ("赛米拉纪念卡 face1 r3 D 月下葡萄园·墨绿：藤间朝你走来、葡萄篮架胯、拨发（去僵）", "gpt", "auto", f3_D, [SKIN, FR, HEAD], RAW, "sm_face1_r3_D_{n}.png"),
  ("赛米拉纪念卡 face1 r3 E 酒窖回眸·午夜蓝（构图保留）", "gpt", "auto", f3_E, [SKIN, FR, HEAD], RAW, "sm_face1_r3_E_{n}.png"),
  ("赛米拉纪念卡 face1 r3 F 红酒飞溅·原酒红（半写实画风去二次元）", "gpt", "auto", f3_F, [SKIN, FR, HEAD], RAW, "sm_face1_r3_F_{n}.png"),
 ],
 'r2g': [
  ("赛米拉纪念卡 face1 r2g D 月下葡萄园（muse 连拦两次，改 gpt 3:4 黑边）", "gpt", "auto", f1_D.replace("one leg extended through the skirt slit, ", "").replace(FRAME, GPT34F1), [SKIN, FR, HEAD], RAW, "sm_face1_r2g_D_{n}.png"),
  ("赛米拉纪念卡 face1 r2g E 酒窖回眸（muse 连拦两次，改 gpt 3:4 黑边）", "gpt", "auto", f1_E.replace(FRAME, GPT34F1), [SKIN, FR, HEAD], RAW, "sm_face1_r2g_E_{n}.png"),
 ],
 'r2de': [
  ("赛米拉纪念卡 face1 r2de D 月下葡萄园（GLAM 去 alluring/露腿后重提）", "muse", "portrait_2_3", f1_D.replace("one leg extended through the skirt slit, ", ""), [SKIN, FR, HEAD], RAW, "sm_face1_r2de_D_{n}.png"),
  ("赛米拉纪念卡 face1 r2de E 酒窖回眸（GLAM 去 alluring/露腿后重提）", "muse", "portrait_2_3", f1_E, [SKIN, FR, HEAD], RAW, "sm_face1_r2de_E_{n}.png"),
 ],
 'r2c': [
  ("赛米拉纪念卡 face1 r2c C 酒窖盛宴（muse 拦，改「举杯致意」+ gpt 3:4 黑边）", "gpt", "auto", f1_C2, [SKIN, FR, HEAD], RAW, "sm_face1_r2c_C_{n}.png"),
 ],
 'r2': [
  ("赛米拉纪念卡 face1 r2 C 酒窖盛宴：吊灯宴会厅长桌翘腿，杯沿抵唇", "muse", "portrait_2_3", f1_C, [SKIN, FR, HEAD], RAW, "sm_face1_r2_C_{n}.png"),
  ("赛米拉纪念卡 face1 r2 D 月下葡萄园：城堡前榨酒池边，举杯对月", "muse", "portrait_2_3", f1_D, [SKIN, FR, HEAD], RAW, "sm_face1_r2_D_{n}.png"),
  ("赛米拉纪念卡 face1 r2 E 酒窖回眸：烛光螺旋石阶拾级回头", "muse", "portrait_2_3", f1_E, [SKIN, FR, HEAD], RAW, "sm_face1_r2_E_{n}.png"),
  ("赛米拉纪念卡 face1 r2 F 红酒飞溅：仰头举杯，红酒弧线溅开逆光", "muse", "portrait_2_3", f1_F, [SKIN, FR, HEAD], RAW, "sm_face1_r2_F_{n}.png"),
 ],
 'r1b': [
  ("赛米拉纪念卡 face1 r1b B 举灯下酒窖楼梯（r1 被内容闸拦，去掉抱酒瓶改扶栏杆）", "muse", "portrait_2_3", f1_B2, [SKIN, FR, HEAD], RAW, "sm_face1_r1b_B_{n}.png"),
 ],
 'r1m': [
  ("赛米拉纪念卡 memory_1 r1 第一杯（教你品酒）重提：原任务与 memory_2 串号", "gpt", "portrait_16_9", m1, [SKIN, HEAD, MEM], RAW, "sm_memory1_r1_c{n}.png"),
 ],
 'r1': [
  ("赛米拉纪念卡 face1 r1 A 酒窖品鉴桶倒酒（≠立绘白底站姿）", "muse", "portrait_2_3", f1_A, [SKIN, FR, HEAD], RAW, "sm_face1_r1_A_{n}.png"),
  ("赛米拉纪念卡 face1 r1 B 举灯下酒窖楼梯", "muse", "portrait_2_3", f1_B, [SKIN, FR, HEAD], RAW, "sm_face1_r1_B_{n}.png"),
  ("赛米拉纪念卡 memory_1 r1 第一杯（教你品酒）", "gpt", "portrait_16_9", m1, [SKIN, HEAD, MEM], RAW, "sm_memory1_r1_c{n}.png"),
  ("赛米拉纪念卡 memory_2 r1 只为你留的那一瓶", "gpt", "portrait_16_9", m2, [SKIN, HEAD, MEM], RAW, "sm_memory2_r1_c{n}.png"),
 ],
}

if __name__ == '__main__':
    os.makedirs(RAW, exist_ok=True)
    for goal, model, ar, prompt, refs, outdir, fname in B[sys.argv[1]]:
        tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
        task = {"schema_version": 1, "task_id": tid, "status": "pending", "type": "general", "user_prompt": goal, "goal": goal,
                "params": {"model": model, "prompt": prompt, "reference_images": refs, "aspect_ratio": ar, "num_images": 2,
                           "output_dir": outdir, "output_filename": fname, "postprocess": "none", "notes": NOTES},
                "started_at": None, "finished_at": None, "result": None, "error": None, "retry_count": 0, "created_by": "main-agent"}
        open(os.path.join(TD, tid + '.json'), 'w', encoding='utf-8').write(json.dumps(task, ensure_ascii=False, indent=1))
        print(tid)
        time.sleep(1.1)
