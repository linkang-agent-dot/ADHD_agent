import json, subprocess, os, sys
os.environ.pop('GRFAL_COOKIE', None)
OUT = os.path.dirname(os.path.abspath(__file__))
CALL = r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'
TAIL = (' Mobile game UI icon, 2D hand-painted cartoon style, bold dark outline, vibrant saturated colors, soft highlights, '
        'same painted icon style as the LAST reference image. Subject centered, filling about 75% of the square. '
        'Isolated on a plain flat light gray background, no text, no frame, no border, no ground shadow.')
JOBS = {
    'siren': (['ref_siren.png', 'ref_rally.png'], 'Combine the golden mermaid statue from image 1 with a rally war banner and two crossed sabers behind it, so the icon reads as "launch a rally with your siren". Keep the mermaid as the main subject.'),
    'sell': (['ref_sell.png'], 'Redraw image 1 in high resolution: a big gold coin with an anchor emblem and a bright green check mark on its lower right, meaning "sold for gold". Keep the same composition and colors, sharper detail.'),
    'sailor': (['ref_sailor.png'], 'A cheerful young pirate sailor bust with a tricorn hat, striped shirt and red bandana, fully colored (not a monochrome silhouette), meaning "recruit sailors". Use image 1 only for the hat silhouette and framing.'),
    'prestige': (['ref_prestige.png'], 'Redraw image 1 in high resolution: a cream-gold house badge with a red-brown roof outline and an arched door, keep the same simple shape and colors, sharper detail.'),
}
k = sys.argv[1]
refs, desc = JOBS[k]
cmd = ['python', CALL, '--tool', 'generate_image', '--params', json.dumps({'prompt': desc + TAIL, 'model': 'gpt', 'aspect_ratio': '1:1'}, ensure_ascii=False), '--timeout', '900']
for r in refs + ['style_speed.png']:
    cmd += ['--file', f'reference_images={OUT}/{r}']
r = subprocess.run(cmd, capture_output=True, timeout=960)
open(os.path.join(OUT, f'submit_{k}.json'), 'wb').write(r.stdout)
print(k, r.returncode)
