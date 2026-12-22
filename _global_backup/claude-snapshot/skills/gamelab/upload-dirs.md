# 各目录的补充规则：传成什么样页面才展示、组装才能跑

往游戏目录里手工补文件时照这份来。路径都相对游戏目录。规则以 gamelab、gamelab-worker 的代码为准。

通用的三件事：

- 首页上的数量（成品数、动效、数值表、音效）是「同步游戏」时算的。成品某一类算不算「已组装」也看同步时的结果。所以传完一律让用户到首页点一次「同步游戏」。
- 拆包产物目录（`raw` `index` `package_tables` `config_json` `lang` `lua_src` `assets` `art_index` `game_text` `analysis` `site_data` `bundles` `sf` `textassets` `verify` `_scripts`）：这个游戏以后如果自动拆包或重新拆包成功，拆包产出了的目录会被整体替换，手工传的不保留。
- JSON 文件一律 UTF-8。路径字段都是相对路径：不以 `/` 开头、不含 `\`、没有 `.` `..` 段。

## 一、页面直接展示的目录

### 动效 `motion_effects/<效果名>/`

每条动效一个目录，目录名就是这条动效的 id。目录里放：

| 文件 | 要求 |
|---|---|
| `effect.json` | 必需。没有或格式不对，这条动效详情页不展示 |
| `preview.mp4` | 预览视频，页面按这个文件名找 |
| `strip.jpg` | 逐帧条，页面按这个文件名找 |

`effect.json`：

```json
{"direction": "从下往上弹出", "duration": 0.6, "title": "英雄升级", "desc": "…", "evidence": "…",
 "code_source": ["…"], "params": ["…"], "observed": ["…"], "unconfirmed": ["…"]}
```

`direction`（非空字符串）、`duration`（非负数，秒）必填；`title` `desc` `evidence` 是字符串，`code_source` `params` `observed` `unconfirmed` 是字符串数组，都可省略。

### 音效 `audio_assets/`

只认 `.ogg` `.mp3` `.wav` `.m4a`（浏览器能直接播的格式，不转码）。两种放法，二选一：

- **不放 `index.json`**：按目录推。一级目录是分类，二级目录是子分组，直接放在 `audio_assets/` 下的归「未分类」；比二级更深的目录不读。
- **放 `index.json`**：页面**只**展示清单里登记的音效，没登记的文件不显示。

```json
{"categories": ["配音", "界面"],
 "items": [{"file": "配音/hero_01.ogg", "title": "英雄 01", "category": "配音", "group": "英文", "duration": 2.4, "bytes": 38211}]}
```

顶层必须是对象且有 `items` 数组，否则整个音效页签按没有音效处理。每条 `file` 必填（相对 `audio_assets/`，必须是上面四种格式，否则这条跳过）；`title` 不写用文件名，`category` 不写归「未分类」，`group`（子分组）、`duration`（秒）、`bytes`、`peaks`（0~1 的数字数组，最多 512 个，用来画波形）可省略。`categories` 决定分类顺序，可省略。

注意：页面上「重新组装」音效会整个替换 `audio_assets/`，手工传的不保留。

### 数值表 `package_tables/`

放 CSV 和一份 `meta.json`。页面只展示 `meta.json` 里登记的表。

```json
{"source": "手工拆包 1.2.3", "export_date": "2026-11-13", "verify": "…", "gaps": ["缺 xx 表"],
 "tables": {
   "building": {"file": "building.csv", "title": "建筑", "rows": 320, "cols": 18, "group": "建筑", "stage": "…", "note": "…"},
   "raw_hero": {"file": "raw/hero.csv", "title": "英雄（原始）", "raw": true}
 }}
```

- `tables` 是对象，键是表 id。每张表的 CSV 路径取 `file`，没写取 `csv`，再没写就是 `<表 id>.csv`；路径相对 `package_tables/`，必须以 `.csv` 结尾，否则这张表跳过。
- 中文名取 `title`（或 `zh`、`name`）；`rows` 整数；列数 `cols`（或 `columns`，数字或列名数组）；`group` 分类、`stage` 口径、`note` 说明，都可省略。
- 原始表：`"raw": true`（或 `"kind": "raw"`）；都没写时，CSV 路径带子目录的算原始表。
- CSV 第一行是列名，UTF-8。

`package_tables/` 是拆包产物目录，见上面通用第二条。

### 字体 `assets/font/`

只认 `.ttf` `.otf` `.ttc`。不放 `index.json` 时按目录推：一级子目录是分类，直接放的归「未分类」，更深的不读。放 `index.json` 时只认清单：`{"categories": [...], "items": [{"file": "中文/xx.ttf", "title": "…", "bytes": 123}]}`，条目的 `file` 路径不合法时整个字体页签报清单有问题。`assets/` 是拆包产物目录。

### 活动 `activities/daily_tasks.json`

目前只有「每日任务」一种。结构：

```json
{"name": "每日任务", "source": "实机截图 2026-11", "reset": "每日 0 点", "tier_points": [20, 40, 60],
 "levels": [{"hq": 10, "how": "…", "at": "…",
             "tiers": [{"points": 20, "note": "", "items": [{"name": "金币", "qty": "7.2K", "kind": "res", "glyph": "金"}]}]}],
 "tasks_source": "…", "unlock_note": "…",
 "tasks": [{"task": "训练 100 个士兵", "title": "", "points": 5, "unlock": 3}]}
```

`levels[].hq`（大本营等级）、`tiers[].points`（档位积分）必须是正整数，否则这条跳过；道具 `name` 必填，`kind` 只能是 `res` `cur` `speed` `hero` `item`；任务 `task` 必填。

### 组装成品 `art_assets/<类型>/` 和拆包提取 `art_extracted/`

类型目录名：`3d_model`（3D 模型）、`2d_card`（2D）、`ui`、`animation`（动作）、`vfx`（特效）、`level`（地编）。每一类目录下必须有 `index.json`，没有或格式不对时这一类按「未组装」处理、不展示。`art_extracted/` 直接在游戏目录下，清单格式相同。

```json
{"stats": {"items": 1},
 "groups": [{"path": ["英雄"], "count": 1}],
 "items": [{"id": "hero_01", "name": "英雄 01", "dir": "英雄/hero_01/", "thumb": "英雄/hero_01/thumb.webp",
            "group": ["英雄"], "tags": ["近战"], "main": "hero_01.png", "preview": "_previews/hero_01.glb"}]}
```

- `stats.items`：成品数，整数，首页用它计数（为 0 时首页不算已组装）。
- `groups[]`：`path` 是分组路径（字符串数组），`count` 整数。页面左侧分类用它。
- `items[]`：`id` `name` `dir` `thumb` 必须是非空字符串；`group` 必须是字符串数组；`tags`（字符串数组）可省略。任何一条不合规，整份清单作废。
- `dir`、`thumb`、`main`、`preview` 都相对这一类的目录。`dir` 是成品目录，必须以 `/` 结尾；`thumb` 是缩略图。
- `main`：主文件名，相对 `dir`；UI 类双击看原图用。可省略。
- `preview`：只有 3D 模型用，网页里转着看的模型，必须是 `_previews/<文件名>.glb`（只能在 `_previews/` 下一层）。可省略，省略时没有 3D 预览。
- 特效、动作：成品目录下放 `preview.mp4`，页面按这个文件名找预览视频；没有时只显示缩略图。

注意：这一类的目录存在后，页面上只能「重新组装」；重新组装会整个替换这一类，手工传的不保留。

## 二、手工拆包后，想在页面上点「组装」

自动拆包拆不了的游戏，手工拆完把下面的输入传上去，页面上的组装就能跑。组装由 AI 在节点上读这些输入来做，**输入齐了只保证任务能启动**，成品质量取决于内容本身。

### 公共前提

- `raw/bundles/`：Unity 资源包，必须是**解密后的明文包**（文件头是 UnityFS / UnityWeb / UnityRaw）。加密包先解密再放。
- `index/` 下三个索引文件（`bundles_meta.json`、`cab_to_bundle.json`、`containers.json`）**不用自己做**：只要有文件传进 `raw/bundles/`，入库后服务端自动按整个 `raw/bundles/` 重新生成，包多时要几分钟。
  - 上传状态里的 `index` 字段：`building` 生成中，`done` 已生成，`failed` 没生成（原因在 `index_problems`）。等它不是 `building` 再告诉用户结果。
  - `failed` 时文件已经传上去了，只是索引没生成，3D、动作、地编等组装暂时用不了。常见原因：有的包不是明文 Unity 包、同一个 CAB 出现在多个包里。把 `index_problems` 原样告诉用户；有问题的包换成明文包后同名替换再传一次，索引会重新生成。
  - 重新生成只换这三个文件，`index/` 里别的文件不动；被换掉的旧索引留在 `manual_history/<时间>_index/`。
- 某一类已经组装过（`art_assets/<类型>/` 已存在）时，页面上只能点「重新组装」。

### 各类组装读什么

| 组装 | 读游戏目录里的 | 说明 |
|---|---|---|
| 3D 模型（同时产出 2D） | `raw/` `index/` `apk/` | `apk/` 下要有 `base.apk`（要从里面取 Unity 内置资源）。2D 不能单独组装，跟 3D 一起出 |
| 动作 | `raw/` `index/` `py/` | 2D 的 Spine 文件放 `py/`；读不出 Spine 版本时任务直接失败 |
| 地编 | `raw/` `index/` `code/` `tables/` | 布局依据从 `code/`（代码）、`tables/`（表）里找 |
| UI、特效 | 整个游戏目录（除 `art_assets/`） | 主要用 `raw/bundles/` 和 `index/containers.json` |
| 音效 | `raw/bundles/`，有 `index/bundles_meta.json` 时只取含音频的包 | `package_tables/`、`locale/` 等有就一起用，没有也能跑 |
| 数值表 | `package_tables/`（必需），`config_json/` `lang/` `lua_src/` `cs_src/` `game_text/` `analysis/` `TRIAGE.md`（有就用） | 见下 |

- 上表里列了几个目录的类型：缺其中一部分任务照样启动（只是 AI 少了输入），**一个都没有**才直接报错。
- 数值表组装的硬条件：`package_tables/meta.json` 存在、是合法 JSON，并且 `tables` 里至少有一张表带 `"raw": true`（组装只整理原始表；没有 `raw` 字段不算）。组装产出整理表到 `package_tables/curated/` 并改写 `meta.json`，原始表 CSV 不动。已经有整理表（`raw: false` 的表或 `curated/`）时只能「重新组装」。
- `py/` `code/` `tables/` `cs_src/` 这些目录自动拆包一般不产出；如果以后某次拆包产出了同名目录，同样会被整体替换。

## 三、其他目录

- `apk/`：直接传进去不会触发自动拆包。要拆包请在页面上用「上传新版本」，它会整个替换 `apk/`。
- `teardown_logs/`：拆包记录。拆包失败时系统会往里写 `run_<任务号>/`，不要用同名目录。
- `manual_history/`：替换文件时系统留存旧文件的地方，一般不需要往里传。
- 自己建的目录（如 `补充资料/`）：页面不解析，只在「游戏包」页签里能看到、下载；重新拆包、重新组装都不会动它。
