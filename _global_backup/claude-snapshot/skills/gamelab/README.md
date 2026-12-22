# gamelab skill

让 AI（Claude Code、Cursor 等）以你本人的身份查看、下载 [gamelab](https://gamelab.tap4fun.com) 里的内容：

- 游戏列表、游戏包目录（可逐层查看）
- 美术成品（3D 模型、2D、UI、动作、特效、地编）的浏览、按分类筛选、关键字搜索、详情和文件清单
- 下载整个成品（UI 为图片，其他类型为 zip）或单个文件
- 素材库（Epic / Fab 上的 Quixel Megascans：3D 模型、材质、贴花、笔刷）的分类浏览、名称搜索、详情（档位、元数据）和按档位下载
- 往已有游戏的目录里上传补充文件（动效、活动、音效、手工补充的资料）：同名文件默认不传，你同意替换时旧文件会留存

除了上传补充文件，只调用 gamelab 的只读接口，不会新建游戏、同步或改动别的内容。

## 安装

```bash
npx skills add git@git.tap4fun.com:skills/bi-web/gamelab-skill.git --skill 'gamelab'
```

## 使用

1. 打开 gamelab，点右上角头像旁的 ⌄ →「App Key」，生成 Key 后点「复制给 AI」。
2. 把复制的内容发给 AI，再说你想看或想下载什么，例如「看看 lastz 有哪些特效」「把 lastz 的 AK47_A 模型下载下来」「素材库里找几个岩石材质」。

App Key 有效期 30 天，过期后在同一个弹框里点「重置过期时间」即可。不想每次都发，可以在 shell 配置里设置环境变量 `GAMELAB_APP_KEY`。

## 依赖

- `curl`
- 能访问 gamelab（公司内网）

## 维护

接口定义以 gamelab 仓库为准；gamelab 的查看 / 下载接口有变化时，同步更新本仓库的 `SKILL.md`。

`upload-dirs.md` 是各目录的补充规则（传成什么样页面才展示、组装才能跑），格式以 gamelab 的解析代码、gamelab-worker 的组装输入为准，那边有变化时同步更新。
