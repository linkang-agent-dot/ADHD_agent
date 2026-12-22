# usage: python gen_f2.py <concept 1-4> <anchor face1 1360 png> <muse|gpt>
import json, datetime, secrets, time, os, sys
sys.argv_ = sys.argv
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_mc.py'), encoding='utf-8').read().split('\nB = {')[0])
k, anchor, model = sys.argv_[1], sys.argv_[2], sys.argv_[3]
SCENE = {
 '1': ("her private chamber in the black-and-gold moon temple: the ornate gold-framed vanity table with candles, perfume bottles and the small jewellery box, the arched crescent-moon window and midnight-blue curtains",
       "she sits on the cushioned vanity stool facing the viewer, the robe wrapped around her shoulders and closed loosely across her lap, one hand resting on the vanity table holding a single gold star earring, the other hand resting on her knee"),
 '2': ("the open-air balcony of her moon temple: the carved black stone balustrade with gold inlay, the starry sky with the crescent moon, golden lanterns",
       "she sits on a wide cushioned stone bench against the balustrade, turned three-quarters toward the viewer, one forearm resting on the balustrade, the other hand resting on her knee, the night wind lifting her hair"),
 '3': ("her moonlit night garden: black roses and pale moonflowers, small golden lanterns in old trees, the stone fountain, fireflies like gold sparks",
       "she sits on the rim of the stone fountain turned three-quarters toward the viewer, the same small sleek black cat curled on her lap (exactly ONE cat), one hand stroking it, the other hand resting on the stone"),
 '4': ("her candlelit sitting room: the long black velvet chaise longue with gold-trimmed cushions, the tall gold candelabras, the crescent-moon window",
       "she reclines on the chaise propped on one elbow among the cushions, legs together and tucked to the side, holding the same folded letter with the gold wax seal near her lips"),
}[k]
OUTF = ("OUTFIT (her private attire, same palette): a coordinated black lingerie set with fine gold lace and small gold star and crescent accents - a refined bra and matching briefs - with her long black-and-gold goddess robe with starry midnight-blue lining draped loosely around her shoulders and across her lap like a light robe; the gold triple-moon circlet and gold star earrings stay on. ")
ANCH = ("This is the SECOND face of the same memorial card shown in the SECOND reference image: later the same night, in the same place. Use the SECOND reference image as the anchor for the location (" + SCENE[0] + "), the palette, the lighting, the rendering style, and EXACTLY the same ornate gold card frame with the same deep midnight-blue gems and the same bottom-center gem medallion. ")
IDF = "Keep the same young woman from the FIRST reference image (the third image is her face close-up): the same face, golden-blonde braided crown updo with loose long strands, amber-gold eyes, red lips. She is an elegant mature adult woman. "
POSE = ("POSE: " + SCENE[1] + "; her head, shoulders, chest, waist and hips all face the SAME direction, NO twisting at the waist, NOT looking back over her shoulder; soft confident smile and direct eye contact. Correct anatomy, five fingers per hand. "
        "FRAMING: closer than the first face - from her crown down to about the knees, her figure filling about 85 percent of the card height, face large in the upper third. NO staff, NO spell book, NO magic circle. ")
END_MUSE = "FORMAT: the whole image is ONE vertical 2:3 premium memorial collectible card; the frame runs along all four edges. Mood: a more private, intimate and confident collectible portrait than the first face, elegant rather than explicit. " + NOTXT
prompt = STYLE() + ANCH + IDF + OUTF + POSE + (END_MUSE if model == 'muse' else GPT34)
refs = [C_SUP, anchor, C_SUPH] if model == 'muse' else [C_SUP, anchor]
for r in refs: assert os.path.exists(r), r
tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
fn = f"xl_face2_r7_{k}{'g' if model=='gpt' else ''}{sys.argv_[4] if len(sys.argv_)>4 else ''}_{{n}}.png"
goal = f"星璃 face2 r7 概念{k}（{model}）：锚该概念推荐 face1，同场景同框，黑金成套内衣+法袍披肩，躯干朝向一致"
t = {"schema_version": 1, "task_id": tid, "status": "pending", "type": "general", "user_prompt": goal, "goal": goal,
     "params": {"model": model, "prompt": prompt, "reference_images": refs, "aspect_ratio": "portrait_2_3" if model == 'muse' else "auto", "num_images": 2,
                "output_dir": C_RAW, "output_filename": fn, "postprocess": "none", "notes": NOTES},
     "started_at": None, "finished_at": None, "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
     "error": None, "retry_count": 0, "created_by": "main-agent"}
json.dump(t, open(os.path.join(TD, tid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(tid, fn)
