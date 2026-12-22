---
name: gamelab
description: 查看、下载 gamelab（https://gamelab.tap4fun.com，公司内部游戏包与美术资产站）里的内容：游戏列表、游戏包目录、美术成品（3D 模型、2D、UI、动作、特效、地编）的浏览、搜索、详情和下载，以及素材库（Epic / Fab 上的 Quixel Megascans 资产：3D 模型、材质、贴花、笔刷）的浏览、搜索、详情和下载；也能往已有游戏的目录里上传补充文件（动效、活动、音效、手工补充的资料）。当用户提到 gamelab、游戏包、美术资产、美术成品、3D 模型、2D 卡牌、UI 图、动作、特效、地编、下载成品 / 资源，素材库、Epic 资源、Fab、Quixel、Megascans、扫描材质 / 贴图 / 贴花 / 笔刷，上传、补充文件到某个游戏，或发来以「请用 gamelab skill 访问 gamelab」开头、带 App Key 的一段话时使用。
---

# gamelab：查看、下载与上传补充文件

gamelab 把各游戏的安装包、拆包数据和整理好的美术成品集中展示（文件放在 gamelab 的资产服务器上，不再在 SVN 上）；另有一个「素材库」板块，放从 Epic 的 Fab 批量下载下来的 Quixel Megascans 资产（与具体游戏无关，见 2.5 节）。本 skill 只用 curl 调它的接口，以用户本人的身份查看、下载；唯一的写操作是第 4 节的「往已有游戏上传补充文件」。

## 1. 准备地址和 App Key

- **地址**：用户发来的那段话里「地址：」后面的值；没有就用 `https://gamelab.tap4fun.com`。下文记作 `$GL`。
- **App Key**（`glk_` 开头）：依次取
  1. 用户在对话里发来的「App Key：」后面的值；
  2. 环境变量 `GAMELAB_APP_KEY`。
  都没有时告诉用户：打开 gamelab → 头像旁的 ⌄ → 「App Key」→ 生成后点「复制给 AI」，把复制的内容发过来。
- 所有请求都带请求头 `Authorization: Bearer $KEY`，**包括下载文件**：文件也经 gamelab 转发，不带 Key 会 401。
- Key 只在当前任务里用，不写进文件、不回显完整内容。用户想长期免发时，建议其自己在 shell 配置里设置 `GAMELAB_APP_KEY`。

先验证：

```bash
curl -sS -H "Authorization: Bearer $KEY" "$GL/api/me"   # 返回 {"id","name","email","avatar"}
```

## 2. 接口

中文、`/`、空格等参数一律用 `-G --data-urlencode` 传，不要手拼 URL（第 4 节传文件的那一步除外，见那里的说明）。

### 游戏列表

```bash
curl -sS -H "Authorization: Bearer $KEY" "$GL/api/projects"
```

`items[]`：`dir`（游戏目录名，后面接口都用它）、`name`（展示名）、`url`（游戏目录的地址）、`icon`（图标地址）、`art_counts`（各美术类型的成品数，如 `{"3d_model": 3425, "vfx": 2218}`；**其中的 `ta` 忽略，不展示**）。用户说游戏名时按 `name` / `dir` 匹配出 `dir`。

### 游戏包目录

```bash
curl -sS -G -H "Authorization: Bearer $KEY" "$GL/api/projects/<dir>/entries" --data-urlencode "path=raw/bundles"
```

`path` 是游戏目录里的相对路径，不传就是游戏目录本身。返回 `items[]`：`name`、`dir`（是否目录）、`url`。每次只列一层，要往下看就把子目录名接到 `path` 后面再调一次；文件用 `url` 下载（见第 3 节）。

### 美术成品列表

```bash
curl -sS -G -H "Authorization: Bearer $KEY" "$GL/api/projects/<dir>/assets/<type>" \
  --data-urlencode "page=1" --data-urlencode "group=技能/弹道" --data-urlencode "q=bullet"
```

`<type>` 只用下面 6 个：

| type | 中文 |
|---|---|
| `3d_model` | 3D 模型 |
| `2d` | 2D |
| `ui` | UI |
| `animation` | 动作 |
| `vfx` | 特效 |
| `level` | 地编 |

2D 成品在游戏目录里放在 `art_assets/2d_card/` 下，看到这个路径不必奇怪，接口里的类型名仍用 `2d`。

参数都可选：`page` 从 1 开始，每页 60 条；`group` 是分类路径，用 `/` 连接，选一级时包含其下二级；`q` 不区分大小写，匹配名称、id、标签。

返回：`assembled`（`false` 表示这一类还没有成品，其余字段为空）、`total`（过滤后的总数）、`page`、`page_size`、`groups[]`（`{"path": ["技能","弹道"], "count": 177}`，可用来告诉用户有哪些分类）、`items[]`：`id`（后面接口用它）、`name`、`group`、`tags`、`url`（成品目录的地址）、`thumb`（缩略图）。

要找全部结果时按 `total` 翻页，不要只看第一页就下结论。

### 成品详情与文件清单

```bash
curl -sS -G -H "Authorization: Bearer $KEY" "$GL/api/projects/<dir>/assets/<type>/files" --data-urlencode "id=<成品 id>"
```

返回：`asset.description`（说明）、`asset.tags`、`main`（主文件，如 `.unitypackage`）、`files[]`（`path` 相对路径、`url` 下载地址，主文件排第一）、`truncated`（`true` 表示文件太多，清单没列全）。

## 2.5 素材库（Epic / Fab 上的 Quixel Megascans）

用户说「Epic 资源」「Fab」「Quixel」「Megascans」「素材库」，或要找岩石、树木、地面材质、贴花这类通用写实素材时用这一组接口。和游戏无关，不需要 `<dir>`。同样带 `Authorization: Bearer $KEY`。

**分类树与总量**

```bash
curl -sS -H "Authorization: Bearer $KEY" "$GL/api/quixel/catalog"
```

返回：`total`（资产总数）、`types[]`（`{"key","count","tops":[{"key","count","subs":[{"key","count"}]}]}`，即「类型 → 一级分类 → 二级分类」及数量）、`progress`（`done` / `free`：服务器上已下载最低档的资产数 / Fab 免费开放的资产数）、`synced_at`。

类型 `key` 只有 4 个：

| type | 中文 |
|---|---|
| `3d-model` | 3D 模型 |
| `material` | 材质 |
| `decal` | 贴花 |
| `brush` | 笔刷 |

分类 `key` 是英文 slug（如 `nature-plants` / `rocks-stones`），给用户看时可以顺手翻成中文。

**列表**

```bash
curl -sS -G -H "Authorization: Bearer $KEY" "$GL/api/quixel/assets" \
  --data-urlencode "type=material" --data-urlencode "top=nature-terrain" --data-urlencode "sub=rock" \
  --data-urlencode "q=rock" --data-urlencode "page=1"
```

- `type` 默认 `3d-model`；`top` 一级分类、`sub` 二级分类（只在给了 `top` 时生效；`sub` 传空串表示只要没有二级分类的，页面上叫「其他」）；`q` 只匹配名称（英文，不区分大小写）；`page` 从 1 开始，每页 48 条。
- 返回：`total`、`page`、`page_size`、`items[]`：`uid`（后面接口用它）、`title`、`type`、`cat`（`一级/二级`）、`preview`（有没有预览图）。
- 名称都是英文（如 `Barnacle Covered Rock`），用户说中文时先翻成英文关键词再搜；要找全时按 `total` 翻页。

**详情**

```bash
curl -sS -H "Authorization: Bearer $KEY" "$GL/api/quixel/assets/<uid>"
```

返回：`title`、`type`、`cat`、`free`、`fab_url`（该资产在 Fab 上的页面）、`meta`（可能为 `null`；字段都可能缺：`dims` 长宽高（米，3D 才有）/ `area` 扫描面积（贴图类）、`tris` 各档面数、`maps` 贴图种类、`contains`、`env`、`color`、`collection` 系列、`region` 产地、`date`）、`tiers[]`：

- `k`：档位。3D 是 `low` / `mid` / `high` / `raw`（低 / 中 / 高质量 / 原始扫描）；材质、贴花、笔刷是 `1k` / `2k` / `4k` / `8k`（1024～8192 px）。
- `size`：字节数。
- `state`：`local`（gamelab 服务器上已有，可以直接下载）、`remote`（服务器暂无，只能让用户打开 `fab_url` 自己在 Fab 下载）、`notfree`（Fab 未免费开放，下不了）。

**预览图**：`$GL/api/quixel/preview/<uid>`（JPEG，带 Key；`preview` 为 `false` 时没有）。

## 3. 下载

默认存到当前目录下的 `gamelab-downloads/<dir>/`，用户指定了位置就按用户的。**一律用 `-o` 显式写文件名**，不要用 `-O` / `-OJ`：curl 不认服务端给的中文文件名，会存成 `__.zip` 之类，重名时还会直接失败。也不要 `cd` 进下载目录，`--create-dirs` 会自动建目录。

**整个成品**（与页面上的「下载」按钮相同）：

```bash
curl -fSL --create-dirs -o "gamelab-downloads/<dir>/<文件名>" -G -H "Authorization: Bearer $KEY" \
  "$GL/api/projects/<dir>/assets/<type>/download" --data-urlencode "id=<成品 id>"
```

`<文件名>` 先调一次详情接口再定：

- UI 类：返回那张图片本身，文件名取详情里 `main` 的最后一段（如 `确定按钮.png`）；`main` 为空时服务端改为打包，按下一条取名。
- 其他类型：返回整个成品目录打成的 zip，文件名取详情里 `url` 的最后一级目录名（URL 解码后）加 `.zip`。

**单个文件**（文件清单或游戏包目录里的 `url`，带 Key）：

接口返回的 `url` 是 `/api/game-files/…` 这样以 `/` 开头的站内路径，前面接上 `$GL`；原样使用，不要解码再拼（里面的中文、空格已经编码好）：

```bash
curl -fSL --create-dirs -o "gamelab-downloads/<dir>/<文件名>" -H "Authorization: Bearer $KEY" "$GL<文件 url>"
```

视频、音频等大文件支持断点续传：中断后加 `-C -` 重跑同一条命令。

`<文件名>` 取文件清单里 `path` 的最后一段，或游戏包目录里的 `name`。

**素材库的一档**（只有详情里 `state` 为 `local` 的档位能下）：

```bash
curl -fSL --create-dirs -o "gamelab-downloads/quixel/<title>_<k>.zip" -H "Authorization: Bearer $KEY" \
  "$GL/api/quixel/download/<uid>/<k>"
```

`<title>` 用详情里的 `title`。用户没指定档位时，下载前把各档的 `k`、体积、`state` 列给用户选，别直接拉最高档（`8k` / `raw` 常有几百 MB）。`remote` 的档位把 `fab_url` 给用户，不要换别的方式去 Fab 下载。

下载完告诉用户保存路径和文件大小。

## 4. 往已有游戏上传补充文件

用户要把文件（动效、活动数据、音效、截图、分析资料等拆包拿不到的补充数据）放进某个游戏时用。只能往**已有**游戏里放，不能新建游戏。

### 目标目录

`target` 是游戏目录里的相对路径，至少一级，如 `motion_effects/英雄升级`、`activities`、`audio_assets/英文配音`、`补充资料/截图`。不存在会自动创建。

- 哪个目录都能传，包括拆包产物和组装成品（自动拆包拆不了的游戏，就靠手工补这些）。以 `.` 开头的目录不行（系统目录）。下面这些目录各有规矩，**传之前把对应的那条告诉用户**：
  - **拆包产物目录** `raw` `index` `package_tables` `config_json` `lang` `lua_src` `assets` `art_index` `game_text` `analysis` `site_data` `bundles` `sf` `textassets` `verify` `_scripts`：这个游戏以后如果自动拆包或重新拆包成功，这些目录会被整体替换成自动拆包的结果，手工传的不保留。和拆包无关的资料（截图、分析文档）建议放自己建的目录（如 `补充资料/`）。
  - **组装成品** `art_assets/<类型>/`（类型目录名：`3d_model` `2d_card` `ui` `animation` `vfx` `level`）：每一类必须带 `index.json`（格式见下），没有或格式不对时页面按「未组装」处理。这一类目录存在后页面上只能「重新组装」，重新组装会整个替换这一类，手工传的不保留。传完让用户到首页点「同步游戏」，首页的成品数才会更新。
  - **拆包提取** `art_extracted/`：同样要带 `index.json`，格式与组装成品相同，没有时页面不展示。
  - **安装包** `apk/`：直接传进去**不会**触发自动拆包；要拆包请用户在页面上用「上传新版本」（它会整个替换 `apk/`）。
  - `teardown_logs/`：拆包记录，拆包失败时系统会往里写 `run_<任务号>/`，不要用同名目录。
  - `manual_history/`：替换文件时系统留存旧文件的地方，一般不需要往里传。
- **每个目录要传成什么样，页面才展示、组装才能跑**：见同目录下的 [upload-dirs.md](upload-dirs.md)（动效、音效、数值表、字体、活动、组装成品的文件和字段格式；手工拆包后各类组装要的输入、`index/` 怎么生成）。**往上面这些目录或 `motion_effects/` `activities/` `audio_assets/` 传之前先读它**，按里面的格式检查用户的文件，不合格先告诉用户哪里不对，不要传上去才发现页面不展示。其他自建目录只在「游戏包」页签里能看到、下载。
- 用户没说放哪时先问，不要自己挑；可以先用「游戏包目录」接口看看已有的目录。

### 步骤

**① 建上传**（`files` 里的 `path` 相对 `target`，`size` 是字节数）：

```bash
curl -sS -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" "$GL/api/uploads" \
  -d '{"dir": "<游戏 dir>", "kind": "files", "target": "motion_effects/英雄升级",
       "files": [{"path": "effect.json", "size": 812}, {"path": "preview.mp4", "size": 2311204}]}'
```

成功返回 `{"id": "<上传号>"}`。`path` 里有中文、空格时 JSON 原样写，不要 URL 编码。

**有同名文件时返回 409**，带 `conflicts`（已存在的文件，相对游戏目录，最多列 200 个）和 `conflict_count`。**这时停下来，把同名文件列给用户，问他是改名还是替换**；用户明确说「替换」才在请求体里加 `"replace": true` 重新建上传。替换时旧文件不会丢，留存在 `<游戏>/manual_history/<时间>_<上传号前 8 位>/` 下。**不要自作主张替换。**

**② 传文件**：每个文件一个请求，请求体就是文件内容，`path`、`offset` 用 `--url-query` 放进网址（curl 7.87 及以上）。**这里不能用 `-G` / `--data-urlencode`**：`-G` 会把文件内容也挪进网址，请求会失败。

```bash
curl -sS -X PUT -H "Authorization: Bearer $KEY" --data-binary @"<本地文件>" "$GL/api/uploads/<上传号>/chunk" \
  --url-query "path=effect.json" --url-query "offset=0"
```

单个请求最多 16 MB。更大的文件按 16 MB 切开、按顺序传，`offset` 是这一片在文件里的起始字节（0、16777216、33554432……）：

```bash
split -b 16m "<本地文件>" /tmp/gl_part_ && i=0
for part in /tmp/gl_part_*; do
  curl -fsS -X PUT -H "Authorization: Bearer $KEY" --data-binary @"$part" "$GL/api/uploads/<上传号>/chunk" \
    --url-query "path=preview.mp4" --url-query "offset=$((i * 16777216))" && i=$((i + 1)) || break
done; rm -f /tmp/gl_part_*
```

返回 `{"received": 已收字节数}`；409 带 `expected_offset` 时从这个偏移接着传。0 字节的文件不用传。

**③ 完成并等入库**：

```bash
curl -sS -X POST -H "Authorization: Bearer $KEY" "$GL/api/uploads/<上传号>/complete"
curl -sS -H "Authorization: Bearer $KEY" "$GL/api/uploads/<上传号>"     # 每 2 秒查一次
```

`status` 为 `committing` 时在入库（`commit_percent` 是进度），`done` 是完成，`failed` 时 `error` 是原因（如提交前有人放了同名文件）。完成后告诉用户传到了哪、多少个文件；动效、活动、音效刷新游戏页就能看到。

**传进 `raw/bundles/` 时还要等索引**：`status` 变成 `done` 后，返回里的 `index` 为 `building` 表示服务端正在生成 `index/` 下的索引（包多时要几分钟），继续每 2 秒查，直到它变成 `done`（已生成）或 `failed`（没生成，把 `index_problems` 原样告诉用户，处理办法见 [upload-dirs.md](upload-dirs.md)）。没传进 `raw/bundles/` 时 `index` 是 `null`，不用等。

**中途放弃**：`curl -sS -X DELETE -H "Authorization: Bearer $KEY" "$GL/api/uploads/<上传号>"`。30 分钟没有收到数据的上传会自动作废。

## 5. 出错时

接口报错就把状态码和返回的 `detail` 原样告诉用户，不换别的方式绕过去。

- `401`：Key 无效或已过期（`detail` 会说明是哪种）。请用户到 gamelab 头像旁的 ⌄ →「App Key」里重置过期时间或重置 Key，再把新内容发过来。
- 其他状态码（如 404 游戏 / 成品不存在，413 成品文件太多无法打包，502 / 503 服务暂不可用）：如实转告。
- 素材库：`404`「服务器上没有这一档，请到 Fab 页面下载」时把 `fab_url` 给用户；`503`「素材库还没有配置资产服务器」/「暂时连不上资产服务器」说明素材库暂不可用，如实转告；`422` 是 type / uid / 档位写错了，自己核对参数再试。

## 6. 不要做

- 写操作只做第 4 节的「往已有游戏上传补充文件」（`kind=files`）。不新建游戏、不上传安装包（不传 `kind=folder` / `kind=apk`）、不调用同步游戏（`/api/projects/sync`）、组装（`/assemble`）、App Key 管理（`/api/app-key`）等任何写接口，即使 Key 在技术上有权限。
- 不展示、不查询 `ta` 类型。
- 上传遇到同名文件时不自己加 `replace`，等用户明确同意。
- 不把完整 Key 写进文件、日志或回复。
