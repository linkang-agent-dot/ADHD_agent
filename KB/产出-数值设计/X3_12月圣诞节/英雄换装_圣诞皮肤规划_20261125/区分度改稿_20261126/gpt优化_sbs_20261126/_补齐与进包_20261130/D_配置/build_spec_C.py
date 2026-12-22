import io, json, os
here = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(here, '..', 'C_CG', 'payload'))
out = []
for n in ['samira_skin07_obtain', 'samira_skin07_promo', 'alicia_skin07_obtain', 'alicia_skin07_promo']:
    kind = n.rsplit('_', 1)[1]
    out.append(dict(src=os.path.join(P, n + '.mp4'), dst=f'client/Assets/Res/Video/DownloadVideo/HeroSkinCG/{n}.mp4', dk=None, ns=None,
                    meta_tmpl=f'client/Assets/Res/Video/DownloadVideo/HeroSkinCG/elina_skin03_{kind}.mp4.meta'))
json.dump(out, io.open(os.path.join(here, 'spec_C.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out))
