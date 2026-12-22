import json, subprocess, os, sys, urllib.request, ssl
os.environ.pop('GRFAL_COOKIE', None)
TOKEN=json.load(open(os.path.expanduser('~/.config/grfal-api/token_store.json')))['access_token']
CALL=r'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'
S=sys.argv[1]
prompt=("Game UI pack illustration on a plain flat light grey #B8B8B8 background, stylized 3D cartoon render. Follow image 1 for COMPOSITION ONLY: a small diorama stage of a tavern entrance facade standing on a wooden-edged floor platform, seen from slightly above, with a wide curved ribbon banner across the bottom that covers the front edge of the platform, ribbon tails folding behind at both ends. "
"ERASE from image 1: the number 2 shield, horns, black-and-gold arch, wooden boards, barrels, coins, treasure chests, and the orange colour of the ribbon. "
"Image 2 is the EXACT door to put on the stage, keep it faithful: giant carved jack-o-lantern pumpkin on top filled with candies and a spiral lollipop, purple wooden pillars and purple low walls with orange crescent moons, green ivy vines, small pumpkins and wrapped candies at the base. The floor platform is purple wood planks with a large yellow star and an orange wooden frame. "
"Ribbon: rich Halloween purple with orange rim highlights, blank with no text. Warm orange glow from the doorway. Nothing outside the diorama and ribbon, no text, no characters, no logo.")
params={'prompt':prompt,'model':'gpt','aspect_ratio':'3:2'}
r=subprocess.run(['python',CALL,'--tool','generate_image','--params',json.dumps(params,ensure_ascii=False),
 '--file',f'reference_images={S}/ref_pack_layout.png','--file',f'reference_images={S}/ref_door.png','--timeout','900'],capture_output=True,timeout=950)
out=r.stdout.decode('utf-8','replace'); print(out[-1500:]); print(r.stderr.decode('utf-8','replace')[-800:])
j=json.loads(out[out.find('{'):out.rfind('}')+1])
for i,p in enumerate(j.get('result',[])):
    req=urllib.request.Request('https://grfal.tap4fun.com'+p,headers={'Authorization':f'Bearer {TOKEN}'})
    with urllib.request.urlopen(req,context=ssl._create_unverified_context(),timeout=60) as resp: open(f'{S}/pack_cand_{i}.png','wb').write(resp.read())
    print('saved',i)
