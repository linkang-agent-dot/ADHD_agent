## 任务
海妖拼图纪念卡：私密卡面 + 两张剧情图出完后交给用户验收画风，通过就统一替换配置。

## 现状（leader 已核实）
- 草稿 MR !4705（feature/siren-puzzle-df11-20261030 → dev_festival_11）远端 11:20 有更新，sha 4ec05bb8。
- 你上一次 push 的 PUSH-VERIFY 是 ⚠️，没做远端核验。

## 要做
1. 先跑 `git ls-remote origin refs/heads/feature/siren-puzzle-df11-20261030`，和本地 SHA 对一次，结果写进回报。
2. 出图后做一张新旧画风对比页（同尺寸并排，默认浏览器打开），交给用户。用户说过「OK 就过」，过了就直接替换配置、更新 !4705，不用再问。
3. 动态卡面按原规则：3 秒、H.264、无音轨。

## 回报
每完成一步就跑 dispatch.py report。
