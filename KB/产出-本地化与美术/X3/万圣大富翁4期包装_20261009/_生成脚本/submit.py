# -*- coding: utf-8 -*-
import json, subprocess, sys, re
sys.stdout.reconfigure(encoding='utf-8')
G = r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'
R = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\万圣大富翁4期包装_20261009\_参考原件' + '\\'
SP = r'C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\6329fa1a-6cff-4a55-b1cb-8f9aed46d813\scratchpad' + '\\'
NOTXT = "Absolutely NO text, NO letters, NO words, NO numbers anywhere."
BGLAY = ("This is a RESKIN of the attached reference image: keep EXACTLY the same layout and composition - a vertical 9:16 mobile game board background, "
 "a decorated scene BORDER around all four edges (props, drapes, railings and lanterns along the edges, a night sky with moon at the top, piled props in the bottom corners), "
 "and a LARGE EMPTY OVAL BOARD RUG in the CENTER occupying the same position and size as in the reference (about 85 percent of the width, from about 18 percent to 88 percent of the height), "
 "outlined by a thin ornate gold double-line rim. The INSIDE of the oval must be a plain, smooth, evenly lit fabric surface with only subtle texture - NO objects, NO patterns, NO symbols, NO figures inside the oval, because game tiles will be placed on top of it. "
 "NO characters, NO people anywhere in the image. Same rendering quality and art style as the reference: detailed semi-realistic painted game art, low-to-medium saturation, rich materials, soft night lighting. "
 "Change ONLY the theme of the border props and colour palette to: ")
ISL = ("Use the FIRST attached image as the exact template for size, isometric camera angle, footprint shape and level of detail: a single small isometric game map building on a square stone platform base, "
 "rendered in the same detailed painted mobile-game art style. Use the SECOND attached image only to see how a themed reskin of the same building type looks. "
 "Make a HALLOWEEN NIGHT version: dark slate stone base with gold trim, palette of black, deep purple and pumpkin orange with warm candle glow, small carved jack-o-lanterns, thin cobweb details. "
 "ONE SINGLE building only, centered, whole object visible, do NOT generate multiple objects or a grid. Plain solid flat green screen background (#00FF00), NOT transparent, NOT checkerboard, no ground shadow outside the platform. " + NOTXT + " The building: ")
J = {
 'bg_p1_nightrose': dict(ref=['img_Activity_voyage_anniversary_bg_samira.png'], ar='9:16', p=BGLAY + "HALLOWEEN NIGHT x CRIMSON MOON GOTHIC MASQUERADE - a gothic balcony at night under a huge crimson full moon, black velvet drapes with deep red lining, wrought-iron candelabras with lit candles, bouquets of black and deep red roses, venetian masquerade masks resting on a side table, small carved jack-o-lanterns, a few bat silhouettes against the moon, dark red gem ornaments. Oval interior: plain dark wine-red velvet. Palette: black, deep crimson, antique gold. " + NOTXT),
 'bg_p2_hani': dict(ref=['img_Activity_voyage_anniversary_bg_liuliu.png'], ar='9:16', p=BGLAY + "HALLOWEEN NIGHT x WITCH COTTAGE - a witch attic workshop terrace at night with a big orange harvest moon, purple drapes, a bubbling black cauldron with green glowing potion smoke in a bottom corner, a witch broomstick leaning on the railing, stacks of old spell books, potion bottles in purple and green, piles of carved jack-o-lanterns, a pointed witch hat on a crate, candy wrapped in orange and purple, a black cat silhouette on the railing. Oval interior: plain deep purple fabric. Palette: deep purple, pumpkin orange, potion green accents, gold. " + NOTXT),
 'bg_p3_luna': dict(ref=['img_Activity_voyage_anniversary_bg_frost.png'], ar='9:16', p=BGLAY + "HALLOWEEN NIGHT x STAR-AND-MOON WITCH OBSERVATORY - an astronomer witch observatory balcony at night with a large silver crescent moon and dense starfield, midnight-blue and violet drapes embroidered with silver stars, a brass telescope and an armillary sphere, a glowing crystal ball on a stand, floating little star lights, a few carved jack-o-lanterns with blue-violet candle flames, a witch hat with a star charm. Oval interior: plain midnight-blue fabric with a very faint star sparkle texture. Palette: midnight blue, violet, silver, pale gold. " + NOTXT),
 'bg_p4_adina': dict(ref=['img_Activity_voyage_anniversary_bg_pirate.png'], ar='9:16', p=BGLAY + "HALLOWEEN NIGHT x LUNAR ECLIPSE MONSTER HUNTER - a dark harbour deck at night under a LUNAR ECLIPSE (a dark moon with a glowing copper-red corona ring), a hunter gear rack with a crossbow and silver-tipped bolts, a leather hunter cape draped on a crate, silver chains, an old lantern, wooden crates and treasure chests piled with MANY carved glowing jack-o-lanterns (it is Halloween night itself), spooky mist low over the sea, a ghostly sailing ship silhouette far away. Oval interior: plain dark navy-charcoal fabric. Palette: charcoal black, copper red, silver, pumpkin orange glow, gold rim. " + NOTXT),
 'island_start': dict(ref=['img_Activity_voyage_anniversary_island_start.png', 'img_Activity_circus_island_start.png'], ar='4:5', p=ISL + "START point - a gothic stone archway gate with an iron lattice, flanked by two tall lanterns with orange flames, jack-o-lanterns at the foot of the arch, a short path across the platform."),
 'island_lucky': dict(ref=['img_Activity_voyage_anniversary_island_lucky.png', 'img_Activity_circus_island_lucky.png'], ar='4:5', p=ISL + "LUCKY spot - a festive Halloween candy stall with a striped black-and-orange awning, jars of candy, wrapped sweets, a basket of pumpkins, strings of small orange lanterns, a black cat sitting on the counter."),
 'island_treasure': dict(ref=['img_Activity_voyage_anniversary_island_treasure.png', 'img_Activity_circus_island_treasure.png'], ar='4:5', p=ISL + "TREASURE spot - a large ornate dark wooden treasure chest with gold bands, lid open and overflowing with gold coins and a few purple gems, on a raised stepped platform, candles and small jack-o-lanterns around it."),
 'island_diamond': dict(ref=['img_Activity_voyage_anniversary_island_diamond.png', 'img_Activity_circus_island_diamond.png'], ar='4:5', p=ISL + "DIAMOND spot - a small gothic shrine with pointed arches, in its center a large faceted glowing violet crystal gem on a pedestal, purple magic glow, candles and small jack-o-lanterns at the corners."),
 'island_mystery': dict(ref=['img_Activity_voyage_anniversary_island_mystery.png', 'img_Activity_circus_island_mystery.png'], ar='4:5', p=ISL + "MYSTERY spot - a fortune teller witch tent in deep purple with gold star patterns, the entrance flap open showing a glowing crystal ball on a small table inside, a crescent moon ornament on the tent top, faint green mist, jack-o-lanterns beside the entrance."),
 'icon_monopoly': dict(ref=['img_Activity_icon_Monopoly_circus.png', 'img_Activity_icon_Monopoly_6.png'], ar='1:1', p="Mobile game activity entry ICON. Use the FIRST attached image as the exact template for format and rendering: a round ornate gold medallion badge with a coloured inner field and a small scene inside. Use the SECOND attached image (a gold compass) as a hint that this is a sea-voyage board game event. Make a HALLOWEEN version: thick polished gold rim decorated with tiny bats and stars, deep purple inner field with a large orange harvest moon, inside the medallion a small ghostly pirate ship with tattered sails sailing on dark waves, a carved glowing jack-o-lantern at the bottom front of the badge overlapping the rim. Bold readable silhouette at small size, clean outlines, same detailed painted game-icon style. ONE SINGLE icon only, centered, do NOT generate multiple icons or a grid. Plain solid flat green screen background (#00FF00), NOT transparent, NOT checkerboard. " + NOTXT),
}
if __name__ == '__main__':
    only = sys.argv[1:] or list(J)
    out = {}
    for k in only:
        j = J[k]
        cmd = [sys.executable, G, '--tool', 'generate_image', '--params',
               json.dumps({'prompt': j['p'], 'model': 'gpt', 'num_images': 2, 'aspect_ratio': j['ar']})]
        for r in j['ref']:
            cmd += ['--file', 'reference_images=' + R + r]
        t = subprocess.run(cmd, capture_output=True).stdout.decode('utf-8', 'replace')
        m = re.search(r'"task_id":\s*"([^"]+)"', t)
        out[k] = m.group(1) if m else ('ERR ' + t[:600])
        print(k, out[k], flush=True)
    json.dump(out, open(SP + 'ids_%s.json' % ('_'.join(only) if sys.argv[1:] else 'all'), 'w'), indent=1)
