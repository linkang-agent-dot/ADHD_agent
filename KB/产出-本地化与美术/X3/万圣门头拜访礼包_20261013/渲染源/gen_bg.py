import json, subprocess, os, sys, urllib.request, ssl
os.environ.pop('GRFAL_COOKIE', None)
TOKEN=json.load(open(os.path.expanduser('~/.config/grfal-api/token_store.json')))['access_token']
CALL=r'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'
S=sys.argv[1]
prompt=("Vertical 9:16 mobile game activity background, stylized 3D cartoon render, same style and camera as image 1. "
"Image 1 is the LAYOUT reference: a tavern entrance doorway facade in the upper third of the frame, seen from slightly above, with a stone floor plaza in front that fades into a large calm soft-lit empty area filling the lower 60% of the image (UI will be placed there). "
"ERASE from image 1: the number 2 shield, the curved horns, the black-and-gold anniversary arch, the wooden boards, gold coins, treasure chests, birthday confetti and pink lanterns. "
"Image 2 is the EXACT door design to place at the tavern entrance, keep it faithful: a giant carved jack-o-lantern pumpkin on top of the arch, filled with candies and a spiral lollipop, purple wooden pillars and purple low walls with orange crescent moon motifs, green ivy vines wrapping the pillars, small pumpkins and candy at the base. "
"Halloween night atmosphere: deep purple and indigo night sky with a big pale full moon, a few bats, warm orange glow from the tavern interior through the doorway, small jack-o-lanterns and wrapped candies scattered on the floor near the door, faint purple mist. Lower area: smooth dark purple to warm orange gradient ground with soft bokeh, no objects, no text, no characters, no UI, no logo.")
params={'prompt':prompt,'model':'gpt','aspect_ratio':'9:16'}
r=subprocess.run(['python',CALL,'--tool','generate_image','--params',json.dumps(params,ensure_ascii=False),
 '--file',f'reference_images={S}/img_Activity_anniv_visit_bg.png','--file',f'reference_images={S}/ref_door.png','--timeout','900'],capture_output=True,timeout=950)
out=r.stdout.decode('utf-8','replace'); print(out[-1500:]); print(r.stderr.decode('utf-8','replace')[-800:])
j=json.loads(out[out.find('{'):out.rfind('}')+1])
for i,p in enumerate(j.get('result',[])):
    req=urllib.request.Request('https://grfal.tap4fun.com'+p,headers={'Authorization':f'Bearer {TOKEN}'})
    with urllib.request.urlopen(req,context=ssl._create_unverified_context(),timeout=60) as resp: open(f'{S}/bg_cand_{i}.png','wb').write(resp.read())
    print('saved',i)
