import io, json, os
here = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(here, '..', 'A_俱乐部', 'payload'))
import sys
ONLY = sys.argv[1:]
out = []
for n in sorted(os.listdir(P)):
    if ONLY and not any(k in n for k in ONLY):
        continue
    if n.endswith('.mp4'):
        out.append(dict(src=os.path.join(P, n), dst='client/Assets/Res/Video/HeroClubVideo/' + n, dk=None, ns=None,
                        meta_tmpl='client/Assets/Res/Video/HeroClubVideo/RoleF1017_101704_idle_sbs.mp4.meta'))
    elif n.endswith('_mask.png'):
        out.append(dict(src=os.path.join(P, n), dst='client/Assets/Res/UI/Spirits/Club/images/mask/' + n, dk=None, ns=None,
                        meta_tmpl='client/Assets/Res/UI/Spirits/Club/images/mask/RoleF1017_101704_mask.png.meta'))
    else:
        raise SystemExit('unexpected ' + n)
assert len(out) == (20 if ONLY else 60)
json.dump(out, io.open(os.path.join(here, ('spec_A_legend.json' if ONLY else 'spec_A.json')), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out))
