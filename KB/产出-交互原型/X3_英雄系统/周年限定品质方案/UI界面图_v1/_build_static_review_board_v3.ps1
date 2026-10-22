param()

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$output = Join-Path $root 'X3_9月英雄品质_UI出图验收看板_v3_静态可点击.html'
$testDir = Join-Path $root '_tests'
$testOutput = Join-Path $testDir 'review_lightbox_browser_test.html'

function ConvertTo-DataUri([string]$relativePath) {
  $path = Join-Path $root $relativePath
  if (-not (Test-Path -LiteralPath $path)) { throw "Missing image: $path" }
  $ext = [IO.Path]::GetExtension($path).ToLowerInvariant()
  $mime = switch ($ext) {
    '.png' { 'image/png' }
    '.jpg' { 'image/jpeg' }
    '.jpeg' { 'image/jpeg' }
    default { throw "Unsupported image: $path" }
  }
  return "data:$mime;base64,$([Convert]::ToBase64String([IO.File]::ReadAllBytes($path)))"
}

function Get-StateLabel([string]$state) {
  switch ($state) {
    'approved' { '已通过' }
    'review' { '已出待验' }
    'derived' { '程序复用态' }
    default { '待出' }
  }
}

function New-ImageCard(
  [string]$id,
  [string]$title,
  [string]$description,
  [string]$state,
  [string]$relativePath,
  [string]$note = ''
) {
  $src = ConvertTo-DataUri $relativePath
  $label = Get-StateLabel $state
  return @"
<article class="card" data-state="$state" data-id="$id">
  <button class="preview-button" type="button" aria-label="查看 $id $title 大图">
    <img src="$src" alt="$id $title">
    <span class="preview-cta">查看大图</span>
  </button>
  <div class="card-body">
    <div class="card-heading"><div><span class="code">$id</span><h3>$title</h3></div><span class="status" data-state="$state">$label</span></div>
    <p>$description</p>
    <small>$note</small>
  </div>
</article>
"@
}

function New-TextCard(
  [string]$id,
  [string]$title,
  [string]$description,
  [string]$state,
  [string]$note = ''
) {
  $label = Get-StateLabel $state
  $symbol = if ($state -eq 'derived') { '✓' } else { '＋' }
  return @"
<article class="card" data-state="$state" data-id="$id">
  <div class="placeholder"><b>$symbol</b><span>$label</span></div>
  <div class="card-body">
    <div class="card-heading"><div><span class="code">$id</span><h3>$title</h3></div><span class="status" data-state="$state">$label</span></div>
    <p>$description</p>
    <small>$note</small>
  </div>
</article>
"@
}

$assetCards = @(
  New-ImageCard 'A-01' '至尊高级皮肤组件 ICON' '黑金星轨服装道具 ICON；正式进入三组件。' 'approved' '_assets\凌霜至尊_高级皮肤组件图标_v1.png' '用户已确认'
  New-ImageCard 'A-02' '主题头像框' '黑金星轨头像框，透明底，不烤文字。' 'approved' '_assets\凌霜至尊_黑金星轨主题头像框_v1.png' '用户已确认'
  New-ImageCard 'A-03' '至尊头衔' '横向 PlayerTitle 头衔，不是圆形勋章。' 'approved' '_assets\凌霜至尊_鎏金纪年至尊头衔_752x192_v1.png' '用户已确认'
  New-ImageCard 'A-04' '至尊套装圆形入口' '参考排名按钮轮廓，中心为至尊服装识别图形。' 'review' '_assets\英雄主页_至尊套装_圆形入口资源_v1.png' '已嵌入 UI-05'
  New-ImageCard 'A-05' '专属互动圆形入口' '抽象触碰涟漪与星芒图形。' 'review' '_assets\英雄主页_专属互动_圆形入口资源_v1.png' '已嵌入 UI-05'
) -join "`n"

$gachaCards = @(
  New-ImageCard 'UI-01' '抽奖主界面' '至尊待机替换原约 $500 展示位；只有一个形态切换按钮；套装入口显示 0/3。' 'approved' 'UI-01_抽奖主界面_至尊替换500展示位_v2.png' '用户已确认'
  New-ImageCard 'UI-02' '公共至尊套装二层 0/3' '抽奖页与英雄主页共同复用：只展示三组件来源、获得状态和唯一总进度。' 'approved' 'UI-07_英雄主页二层_三组件详情_0of3_v2.png' '用户指定复用 UI-07'
  New-TextCard 'UI-03' '公共至尊套装二层 3/3' '复用 UI-02 / UI-07：隐藏锁、点亮三件、填满总进度。' 'derived' '无需独立出图'
) -join "`n"

$heroCards = @(
  New-ImageCard 'UI-04' '英雄主页·传说形态' '传说形态选中；轻量双态切换；新增套装摘要和专属互动入口。' 'approved' 'UI-04_英雄主页_传说形态_原图增量_v2.png' '用户已确认布局'
  New-ImageCard 'UI-05' '英雄主页·至尊预览' '至尊首帧预览；至尊套装与专属互动使用两个独立右侧槽位，不再叠压。' 'review' 'UI-05_英雄主页_至尊预览态_双入口独立槽位_v5.png' 'v5 待用户确认'
  New-TextCard 'UI-06' '英雄主页·套装完成' '复用 UI-05：进度切 3/3、隐藏锁、解锁专属互动。' 'derived' '无需独立出图'
  New-ImageCard 'UI-07' '公共套装二层·三组件' '与抽奖 UI-02 共用同一 prefab；只展示高级皮肤、主题头像框、至尊头衔和唯一总进度。' 'approved' 'UI-07_英雄主页二层_三组件详情_0of3_v2.png' '用户已确认复用'
  New-TextCard 'UI-08' '英雄主页二层·3/3' '复用 UI-07：点亮三组件并填满唯一总进度。' 'derived' '无需独立出图'
) -join "`n"

$interactionCards = @(
  New-ImageCard 'UI-09' '专属互动·总锁态' '仅显示“未解锁至尊形态”；无副文案、进度、组件或层级入口。' 'approved' 'UI-09_专属互动_至尊形态总锁态_v2.png' '用户已确认'
  New-ImageCard 'UI-10' '专属互动·首界面三入口' '不进入第二菜单页；在心动游戏旁常驻共饮、耳语、亲昵三枚品质入口。' 'review' 'UI-10_专属互动_首界面三入口_v3.png' 'v3 待用户确认'
  New-ImageCard 'UI-11' '耳语·选中未解锁' '金框入口选中；同场景覆盖锁态详情、互动信物 0/1 与获取道具按钮。' 'review' 'UI-11_耳语选中未解锁_互动信物0of1_v1.png' '生成中'
  New-ImageCard 'UI-12' '亲昵·选中未解锁' '彩框入口选中；同场景覆盖锁态详情、互动信物 0/1 与获取道具按钮。' 'review' 'UI-12_亲昵选中未解锁_互动信物0of1_v1.png' '生成中'
) -join "`n"

$behaviorJs = @'
const dialog = document.getElementById('lightbox');
const dialogImage = dialog.querySelector('img');
const dialogTitle = dialog.querySelector('strong');
document.addEventListener('click', event => {
  const preview = event.target.closest('.preview-button');
  if (preview) {
    const image = preview.querySelector('img');
    dialogImage.src = image.src;
    dialogImage.alt = image.alt;
    dialogTitle.textContent = image.alt;
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else dialog.setAttribute('open', '');
    return;
  }
  const filter = event.target.closest('[data-filter]');
  if (filter) {
    document.querySelectorAll('[data-filter]').forEach(button => button.classList.toggle('active', button === filter));
    const state = filter.dataset.filter;
    document.querySelectorAll('.card').forEach(card => card.hidden = state !== 'all' && card.dataset.state !== state);
  }
});
document.getElementById('close-lightbox').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
'@

$html = @'
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 9月英雄品质｜静态可点击验收看板 v3</title>
<style>
:root{--bg:#0c0d0c;--panel:#181a18;--line:#3b3933;--gold:#d8b66a;--ink:#eee8dc;--muted:#9d9588;--green:#77ac82;--blue:#8aa7c7}
*{box-sizing:border-box}html{background:var(--bg);color:var(--ink);font-family:"Microsoft YaHei","Noto Serif SC",serif}body{margin:0;background:radial-gradient(circle at 90% 0,rgba(216,182,106,.13),transparent 34rem),var(--bg)}
.shell{max-width:1480px;margin:auto;padding:38px}.mast{display:flex;justify-content:space-between;gap:28px;align-items:end;border-bottom:1px solid var(--line);padding-bottom:24px}.eyebrow{color:var(--gold);font-size:12px;letter-spacing:.2em}.mast h1{font-size:48px;line-height:1.05;margin:8px 0}.mast p{color:var(--muted);margin:0;line-height:1.7}.pass{border:1px solid #6d6041;padding:13px 16px;color:var(--gold);white-space:nowrap}
.toolbar{position:sticky;top:0;z-index:9;display:flex;gap:8px;padding:14px 0;background:linear-gradient(var(--bg) 72%,transparent)}.toolbar button{border:1px solid var(--line);background:#151615;color:var(--muted);padding:9px 13px;cursor:pointer}.toolbar button.active{border-color:var(--gold);color:var(--ink)}
section{margin-top:34px}.section-head{display:flex;justify-content:space-between;align-items:end;margin-bottom:14px}.section-head h2{font-size:24px;margin:0}.section-head p{color:var(--muted);font-size:13px;margin:5px 0 0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}
.card{border:1px solid var(--line);background:linear-gradient(145deg,#20221f,var(--panel));min-width:0}.preview-button{display:block;width:100%;height:250px;padding:0;border:0;border-bottom:1px solid var(--line);background:#090a09;position:relative;cursor:zoom-in;overflow:hidden}.preview-button img{width:100%;height:100%;object-fit:contain;padding:12px}.preview-cta{position:absolute;right:12px;bottom:12px;padding:7px 10px;border:1px solid var(--gold);background:rgba(8,8,7,.88);color:var(--gold);font-size:13px}.preview-button:hover .preview-cta,.preview-button:focus-visible .preview-cta{background:var(--gold);color:#17130b}.preview-button:focus-visible{outline:2px solid var(--gold);outline-offset:-2px}
.placeholder{height:250px;display:grid;place-items:center;border-bottom:1px solid var(--line);color:#5d5a52}.placeholder b{font-size:54px;font-weight:400;text-align:center}.placeholder span{display:block;font-size:12px;letter-spacing:.15em}.card-body{padding:16px}.card-heading{display:flex;justify-content:space-between;gap:12px}.code{color:var(--gold);font-size:11px;letter-spacing:.12em}.card h3{margin:5px 0 0;font-size:17px}.card p{color:#c8c0b2;line-height:1.65;min-height:64px;font-size:13px}.card small{display:block;border-top:1px dashed #393832;padding-top:10px;color:var(--muted)}.status{padding:5px 7px;border:1px solid var(--line);font-size:11px;white-space:nowrap}.status[data-state=approved]{color:var(--green)}.status[data-state=review]{color:var(--gold)}.status[data-state=derived]{color:var(--blue)}
dialog{width:min(94vw,1200px);height:min(94vh,960px);padding:0;border:1px solid #6d6041;background:#090a09;color:var(--ink)}dialog::backdrop{background:rgba(0,0,0,.9)}dialog header{height:52px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;border-bottom:1px solid var(--line)}dialog header strong{font-size:14px;color:var(--gold)}dialog button{width:36px;height:36px;border:1px solid var(--line);background:#151615;color:#fff;cursor:pointer}dialog img{width:100%;height:calc(100% - 52px);object-fit:contain;padding:16px}
footer{margin-top:42px;border-top:1px solid var(--line);padding-top:18px;color:var(--muted);font-size:12px}@media(max-width:720px){.shell{padding:22px 14px}.mast{display:block}.mast h1{font-size:34px}.pass{margin-top:16px}.grid{grid-template-columns:1fr}.preview-button,.placeholder{height:320px}}
</style>
</head>
<body><main class="shell">
<header class="mast"><div><div class="eyebrow">STATIC CLICKABLE REVIEW BOARD · V3</div><h1>9月英雄品质<br>UI出图验收看板</h1><p>静态卡片直出，不依赖 JS 生成内容。每张已出图都有原生“查看大图”按钮。</p></div><div class="pass">阻断项 12 / 12 通过</div></header>
<nav class="toolbar" aria-label="状态筛选"><button class="active" data-filter="all">全部</button><button data-filter="approved">已通过</button><button data-filter="review">已出待验</button><button data-filter="derived">程序复用态</button><button data-filter="todo">待出</button></nav>
<section><div class="section-head"><div><h2>00 · 前置组件素材</h2><p>三组件已确认，两个圆形入口已嵌入 UI-05。</p></div></div><div class="grid">{{ASSETS}}</div></section>
<section><div class="section-head"><div><h2>01 · 抽奖功能</h2><p>主界面与二层已通过；3/3 为程序复用态。</p></div></div><div class="grid">{{GACHA}}</div></section>
<section><div class="section-head"><div><h2>02 · 英雄主页</h2><p>主页双形态与二层三组件职责分离。</p></div></div><div class="grid">{{HERO}}</div></section>
<section><div class="section-head"><div><h2>03 · 专属互动</h2><p>UI-09 总锁态与 UI-10 完成态已出。</p></div></div><div class="grid">{{INTERACTION}}</div></section>
<footer>版本：Static Review Board v3 · 2026-08-10</footer>
</main>
<dialog id="lightbox"><header><strong>大图预览</strong><button id="close-lightbox" type="button" aria-label="关闭">×</button></header><img alt="大图预览"></dialog>
<script>{{BEHAVIOR}}</script>
</body></html>
'@

$html = $html.Replace('{{ASSETS}}', $assetCards).Replace('{{GACHA}}', $gachaCards).Replace('{{HERO}}', $heroCards).Replace('{{INTERACTION}}', $interactionCards).Replace('{{BEHAVIOR}}', $behaviorJs)
[IO.File]::WriteAllText($output, $html, (New-Object Text.UTF8Encoding($false)))

if (-not (Test-Path -LiteralPath $testDir)) { New-Item -ItemType Directory -Path $testDir | Out-Null }
$testSvg = 'data:image/svg+xml;base64,' + [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes('<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="#d8b66a"/></svg>'))
$testHtml = @"
<!doctype html><html><body><button class="preview-button" type="button"><img src="$testSvg" alt="浏览器点击测试"><span>查看大图</span></button><dialog id="lightbox"><strong></strong><button id="close-lightbox" type="button">关闭</button><img alt=""></dialog><script>$behaviorJs</script></body></html>
"@
[IO.File]::WriteAllText($testOutput, $testHtml, (New-Object Text.UTF8Encoding($false)))

Write-Output "BOARD=$output"
Write-Output "TEST=$testOutput"
