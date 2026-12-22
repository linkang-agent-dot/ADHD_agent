import json,subprocess,sys
S="C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py"
COMMON=("Locked-off camera: ZERO zoom, pan, orbit, reframing or perspective change; the horizon, moon, aurora, harbor, railing, lanterns and gift crates stay exactly where they are. "
"Preserve the painterly fantasy game illustration style, the same silver-pink haired heroine with golden crown, red-and-gold corset gown and translucent iridescent sleeves, and the crystal ice cannon. "
"Hands: natural warm skin tone, five separated fingers, grip stays anatomically correct the whole time, no blue or green skin, no fused or extra fingers. "
"Background life: calm sea ripples and moon reflection move, light snow falls, lanterns flicker softly. No text, UI, logo, watermark, extra people or ships. Silent.")
J={
 "cover_idle":("v10/kf_cover.png","v10/kf_cover.png",5,"Seamless 5-second vertical 9:16 IDLE loop. She stays crouched low behind the gift crates and railing in the exact reference pose, holding the cannon across her chest: gentle breathing, a small blink, she glances up toward the sky once and back, hair and sleeves drift in the sea breeze. No standing up, no firing. First and LAST frame must match the reference exactly for a seamless loop. "),
 "aim_fire":("v10/kf_aim.png","v10/kf_aim.png",5,"Seamless 5-second vertical 9:16 FIRING loop. Seen from behind, she holds the cannon on her right shoulder aiming at the upper center of the sky and fires rapidly, about two shots per second: each shot gives a bright icy-blue muzzle flash and frost sparks at the cannon mouth, a sharp recoil that pushes her shoulders and the cannon back then returns, her long hair whips in the blast wind. Her body position stays in place. No projectiles flying across the sky, no explosions in the sky. First and LAST frame must match the reference exactly for a seamless loop. "),
 "rise":("v10/kf_cover.png","v10/kf_aim.png",4,"4-second vertical 9:16 transition, fast and decisive like a cover shooter: in the first second she springs up from behind the gift crates, turns her back to the camera and swings the cannon onto her right shoulder aiming at the upper sky, hair swinging with the motion; then she holds the aiming pose steady with only breathing until the end. The LAST frame must match the second reference exactly. "),
 "duck":("v10/kf_aim.png","v10/kf_cover.png",4,"4-second vertical 9:16 transition, fast like a cover shooter: in the first second she lowers the cannon, turns to her right and drops into a crouch behind the gift crates and railing, hair swinging with the motion; then she holds the crouched pose with only breathing until the end. The LAST frame must match the second reference exactly. "),
}
ids=[]
for k,(a,b,d,p) in J.items():
    prm=json.dumps({"prompt":p+COMMON,"model":"seadance25","aspect_ratio":"9:16","duration":d,"resolution":"720p","ref_types":"首帧图像,尾帧图像","skip_prompt_enhance":True},ensure_ascii=False)
    o=subprocess.run([sys.executable,"-X","utf8",S,"--tool","generate_video","--params",prm,"--file","reference_images="+a,"--file","reference_images="+b,"--submit-only"],capture_output=True,text=True,encoding='utf8').stdout
    try:t=json.loads(o)["task_id"]
    except Exception:print(k,o[-600:]);continue
    ids.append(f"{k}={t}");print(k,t)
open("v10/vid_ids.txt","w").write(" ".join(ids))
