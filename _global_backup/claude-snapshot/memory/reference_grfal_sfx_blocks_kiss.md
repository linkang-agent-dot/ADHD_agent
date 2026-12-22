---
name: reference_grfal_sfx_blocks_kiss
description: GRFal sound-effect generation and 豆包 audio_scene block kiss/sucking-lip prompts; a long wet kiss sound has to come from a licensed recorded library
metadata:
  node_type: memory
  type: reference
  originSessionId: cb3e7a1d-03eb-4517-b603-f3e6ad698902
  modified: 2026-11-13T03:24:24.547Z
---

- GRFal `generate_sound_effect` returns「内容不符合安全策略」for every kiss / lip / mouth-sound wording tried on 2026-11-13. Neutral prompts (e.g. rain) still work.
- 豆包 `audio_scene` (Seed-Audio) on 2026-11-13:
  - A single short kiss pop gets through, but only a single pop.
  - All 5 「嘴唇吮吸湿润声」prompts were blocked, plus 1 English foley prompt and 1 「长时间亲吻…嘴唇一直贴在一起」prompt.
  - Prompts that did pass produced breathing, humming, clicks, or the prompt read aloud as speech. None had real lip-suck transients.
- Don't spend rounds rewording, and don't try to get around the filter.

**Why:** the user rejected granular synthesis from the one pop: 「跟弹珠的一样」. They also rejected a single pop repeated (「不是长吻」) and 豆包 breath/hum (「鼻息声太大了」). What they want is 「相互吮吸的声音」, which neither generator will produce.

**What worked (user's idea, 11-13):** image-to-video with an audio track, keeping only the audio.
- Setup: `generate_video` with the lip-contact frame as first frame, 8s, and a prompt that honestly says it's a game animated character. Ask for wet lip sounds with no dialogue and no music.
- Both seadance25 and happyhorse passed, and speech recognition labels both [smacking].
- seadance25 gave the best repeated wet-lip train.
- Then apply HPSS breath reduction + high-pass + compression. Write `alimiter ... level=0`; the default auto-levels the output.
- Case files: `长吻音_20261113/视频音轨_v1.3i/`.
- ✅ 11-16 user picked the seadance25 version (A) as final for 星璃 → df !5650. This route is proven; use it first for the next character's kiss sound.

**How to apply:**
- Try the video-model audio-track route first. If it isn't usable, go to a recorded sound library and confirm the commercial license first:
  - OK: Pixabay, Sonniss GDC bundles, or a paid library.
  - Freesound: check the CC terms of each file.
  - Not OK: BBC Sound Effects (non-commercial license).
- Screen candidates by spectrogram: you want a repeated train of short, mid/high-frequency wet transients. Reject steady hiss and low-frequency breath.
- Speech recognition labels help screening: [snoring], [clicking], or readable text means reject.
- In game, BGM only ducks under dialogue, so the kiss section needs its own BGM ducking.

Case: `KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\星璃_104404\声音\反应声\长吻音_20261113\README.md`. Related: `KB\方法论\GRFal工具实现与内部Prompt逻辑总览.html`
