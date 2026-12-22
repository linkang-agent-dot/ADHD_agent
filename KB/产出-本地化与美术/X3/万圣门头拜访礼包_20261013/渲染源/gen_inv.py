import json, subprocess, os, sys
os.environ.pop('GRFAL_COOKIE', None)
CALL=r'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'
S=sys.argv[1]
prompt=("Game item icon on a plain flat light grey #B8B8B8 background, same shape, angle, size, rendering style and level of ornate detail as image 1: a folded velvet envelope invitation with ornate metal filigree trim, a round wax seal in the middle with a cord, a tassel hanging on the left. "
"Recolour and re-theme it for Halloween: deep purple velvet envelope, warm orange-gold filigree trim, the wax seal is an orange carved jack-o-lantern pumpkin face, a small wrapped candy and a tiny spiral lollipop tucked under the cord, tiny bat silhouettes embossed in the corners, orange tassel. "
"ERASE the navy blue colour and the star on the seal. Centered, single object, no text, no background scenery.")
params={'prompt':prompt,'model':'gpt','aspect_ratio':'1:1'}
r=subprocess.run(['python',CALL,'--tool','generate_image','--params',json.dumps(params,ensure_ascii=False),'--file',f'reference_images={S}/ref_inv.png','--timeout','900'],capture_output=True,timeout=950)
print(r.stdout.decode('utf-8','replace')[-600:])
