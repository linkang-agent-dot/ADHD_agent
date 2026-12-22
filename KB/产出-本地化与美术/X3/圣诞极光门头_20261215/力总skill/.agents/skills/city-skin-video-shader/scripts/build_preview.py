"""第 5 步：生成 WebGL 预览页（与 Unity shader 同一套算法：线性空间、预乘；两帧插值；按位置错开相位；叠到海面色上）。

用法: python build_preview.py <workdir> <变体> [<变体> ...]   →  <workdir>/preview_<变体们>.html
用 Edge 打开 file:// 本地路径即可（贴图 base64 内嵌；原视频按相对路径 video/<变体>.mp4 引用）。
图集 RGBA 在页面里拆成「加亮 RGB」「变暗 A」两张不透明 PNG：浏览器对带 alpha 的图片会预乘，A=0 处 RGB 会被清零。
整帧版（extract_full.py 的 out/<变体>_full）也收：选「整帧」档，序列帧两页 atlas_p0/p1.jpg + 轮廓 mask.png，开 mipmap，
与 _FXFULL_ON 同算法（帧号 < page_frames 读第 1 页，其余读第 2 页）。
自查 URL 参数：?v=<变体>&r=1x|2x&t=1.5&pause=1&anim=0&shot=1（shot_preview.py 用它定帧截图；shot=1 只留近景画布在左上角）。
"""
import argparse
import base64
import io
import json

import numpy as np
from PIL import Image

from _common import load_job, rpath, sea_patch


def b64_file(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


def b64_jpg(path):
    mime = "image/png" if str(path).lower().endswith(".png") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def b64_img(im):
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


HTML = r"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>__TITLE__ · 视频转 shader 预览</title>
<style>
body{margin:0;background:#11161c;color:#d8e2ea;font:14px/1.6 "Microsoft YaHei",sans-serif}
header{padding:14px 20px;border-bottom:1px solid #263240}
h1{font-size:18px;margin:0 0 6px}
.ctl{display:flex;gap:18px;flex-wrap:wrap;align-items:center}
.ctl label{cursor:pointer}
main{display:flex;gap:28px;flex-wrap:wrap;padding:18px 20px}
section{background:#18202a;border:1px solid #263240;padding:10px 12px}
section h2{font-size:14px;margin:0 0 8px;color:#9fd3a0}
.row{display:flex;gap:6px;align-items:flex-end}
canvas,video{display:block;background:#000}
.note{color:#8a99a8;font-size:12px;max-width:900px}
table{border-collapse:collapse;font-size:12px}
td{border:1px solid #263240;padding:2px 8px}
#err{color:#ff8080;margin:4px 0;white-space:pre-wrap}
body.shot header, body.shot main>section:not(:first-child), body.shot section h2{display:none}
body.shot main{padding:0} body.shot section{padding:0;border:0;background:none}
</style></head><body>
<header>
<h1>__TITLE__ · 视频转 shader 预览（粒子全部做进视频）</h1>
<div class="ctl">
 <span>候选：<span id="varBtns"></span></span>
 <span>图集：<span id="resBtns"></span></span>
 <label><input type="checkbox" id="anim" checked> 动态（取消 = 现网静态原图，不含粒子）</label>
 <label>速度 <select id="speed"><option value="1" selected>1×</option><option value="0.5">0.5×</option><option value="0.25">0.25×</option></select></label>
 <label><input type="checkbox" id="pause"> 暂停</label>
</div>
<pre id="err"></pre>
<div class="note">画面按 1080 宽手机屏 1:1 像素显示；尺寸由大地图镜头参数静态推算（缩放档 30 / 90），以进游戏截图为准。底色取自游戏大地图海面颜色。显存按 ASTC 6×6 估算。</div>
</header>
<main>
 <section><h2>拉到最近（缩放档 30，立绘约 617px 宽）</h2><canvas id="near"></canvas></section>
 <section><h2>常用缩放（缩放档 90，约 205px 宽）· 三座城按坐标错开相位</h2>
   <div class="row"><canvas id="n0"></canvas><canvas id="n1"></canvas><canvas id="n2"></canvas></div>
   <h2 style="margin-top:14px">原视频（seadance25 生成，黑底）</h2><video id="vid" muted loop autoplay playsinline></video>
   <h2 style="margin-top:14px">本候选数据</h2><table id="info"></table>
 </section>
</main>
<script>
const DATA = __DATA__;
function showErr(m){ document.getElementById('err').textContent += m + String.fromCharCode(10); }
window.addEventListener('error', e=>showErr('JS 错误: '+e.message));
window.addEventListener('unhandledrejection', e=>showErr('Promise 错误: '+(e.reason && (e.reason.stack||e.reason))));
const VS = `#version 300 es
in vec2 aPos; uniform vec2 uCanvas; out vec2 vP;
void main(){ vP = aPos * uCanvas; gl_Position = vec4(aPos.x*2.0-1.0, 1.0-aPos.y*2.0, 0.0, 1.0); }`;
const FS = `#version 300 es
precision highp float;
in vec2 vP; out vec4 o;
uniform sampler2D uBase, uAdd, uAtt, uAdd2, uP2, uP3, uP4, uP5, uP6, uP7;
uniform float uFull, uPad, uPageFrames;
uniform vec2 uDynLum;
uniform vec2 uSrcOff, uSrcSize, uFrameSize, uAtlasSize;
uniform vec4 uCrop, uGrid;          // grid: cols, rows, cellW, cellH
uniform float uFrames, uFps, uTime, uAnim;
uniform vec3 uSea;
vec3 s2l(vec3 c){ return mix(c/12.92, pow((c+0.055)/1.055, vec3(2.4)), step(0.04045, c)); }
vec3 l2s(vec3 c){ return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4))-0.055, step(0.0031308, c)); }
vec4 delta(vec2 p, float f){
  vec2 q = (p - uCrop.xy) / (uCrop.zw - uCrop.xy);
  if (any(lessThan(q, vec2(0.0))) || any(greaterThan(q, vec2(1.0)))) return vec4(0.0);
  float pg = uFull > 0.5 ? floor((f + 0.5) / uPageFrames) : 0.0;
  float page2 = step(0.5, pg);
  f -= pg * uPageFrames;
  float col = mod(f, uGrid.x), row = floor(f / uGrid.x);
  vec2 px = vec2(col * uGrid.z, row * uGrid.w) + uPad + clamp(q * uFrameSize, vec2(0.5), uFrameSize - 0.5);
  vec2 uv = px / uAtlasSize;
  if (uFull > 0.5) {                                                 // 整帧：rgb = 完整画面，按页号取图
    vec3 c = pg < 0.5 ? texture(uAdd, uv).rgb : pg < 1.5 ? texture(uAdd2, uv).rgb : pg < 2.5 ? texture(uP2, uv).rgb
           : pg < 3.5 ? texture(uP3, uv).rgb : pg < 4.5 ? texture(uP4, uv).rgb : pg < 5.5 ? texture(uP5, uv).rgb
           : pg < 6.5 ? texture(uP6, uv).rgb : texture(uP7, uv).rgb;
    return vec4(s2l(c), 1.0);
  }
  vec3 e = texture(uAdd, uv).rgb;
  return vec4(e * e, texture(uAtt, uv).r);   // rgb: 加亮量（线性），a: 变暗比例
}
void main(){
  vec2 uv = (vP - uSrcOff) / uSrcSize;
  vec4 b = vec4(0.0);
  if (all(greaterThanEqual(uv, vec2(0.0))) && all(lessThanEqual(uv, vec2(1.0)))) { b = texture(uBase, uv); b.rgb = s2l(b.rgb); }
  vec3 prem = b.rgb * b.a;
  float t = uTime * uFps;
  float f0 = mod(floor(t), uFrames), f1 = mod(f0 + 1.0, uFrames);
  if (uFull > 0.5) {
    vec2 q = (vP - uCrop.xy) / (uCrop.zw - uCrop.xy);
    float g0 = uAnim > 0.5 ? f0 : 0.0, g1 = uAnim > 0.5 ? f1 : 0.0;
    vec3 rgb = mix(delta(vP, g0).rgb, delta(vP, g1).rgb, fract(t));
    vec2 mk = (any(lessThan(q, vec2(0.0))) || any(greaterThan(q, vec2(1.0)))) ? vec2(0.0) : texture(uAtt, q).rg;
    float dynA = clamp((dot(rgb, vec3(0.2126, 0.7152, 0.0722)) - uDynLum.x) / max(uDynLum.y - uDynLum.x, 1e-4), 0.0, 1.0);
    float a = mix(mk.r, dynA, mk.g);   // R = 原画轮廓，G = 动态区（按亮度给 alpha）
    o = vec4(l2s(rgb + s2l(uSea) * (1.0 - a)), 1.0);
    return;
  }
  vec4 d = mix(delta(vP, f0), delta(vP, f1), fract(t)) * uAnim;
  vec3 c = prem * (1.0 - d.a) + d.rgb + s2l(uSea) * (1.0 - b.a);
  o = vec4(l2s(c), 1.0);
}`;
const imgCache = {};
function loadImg(src){ return imgCache[src] ||= new Promise((r, j)=>{const i=new Image(); i.onload=()=>r(i); i.onerror=()=>j('图片加载失败'); i.src=src;}); }
function tex(gl, img, mip){
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  if (mip){ gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
  else gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  return t;
}
const views = [];
function makeView(id, scale, phase){
  const cv = document.getElementById(id), L = Object.values(DATA.bases)[0].layout, dpr = window.devicePixelRatio || 1;
  const w = Math.round(L.canvas_w * scale), h = Math.round(L.canvas_h * scale);
  cv.width = w; cv.height = h; cv.style.width = (w/dpr)+'px'; cv.style.height = (h/dpr)+'px';
  const gl = cv.getContext('webgl2', {premultipliedAlpha:false});
  if (!gl) { showErr('WebGL2 不可用'); return; }
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  const sh = (type, src)=>{ const s=gl.createShader(type); gl.shaderSource(s,src); gl.compileShader(s);
    if(!gl.getShaderParameter(s, gl.COMPILE_STATUS)) showErr('shader: '+gl.getShaderInfoLog(s)); return s; };
  const pg = gl.createProgram(); gl.attachShader(pg, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pg, sh(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(pg); if(!gl.getProgramParameter(pg, gl.LINK_STATUS)) showErr('link: '+gl.getProgramInfoLog(pg));
  gl.useProgram(pg);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0,0,1,0,0,1,1,1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(pg, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(pg, n);
  views.push({gl, U, phase, add:{}, att:{}, add2:{}, extra:{}, base:{}});
}
let cand = Object.keys(DATA.variants)[0].split('@')[0], res = '1x', cur = cand + '@1x';
async function setup(){
  const bases = {};
  for (const t in DATA.bases) bases[t] = await loadImg(DATA.bases[t].img);
  const imgs = {};
  for (const k in DATA.variants) { imgs[k] = [await loadImg(DATA.variants[k].add), await loadImg(DATA.variants[k].att),
                                            await loadImg(DATA.variants[k].add2 || DATA.variants[k].add)];
    imgs[k].extra = []; for (const src of (DATA.variants[k].pagesExtra || [])) imgs[k].extra.push(await loadImg(src)); }
  for (const v of views){
    for (const t in bases) v.base[t] = tex(v.gl, bases[t], true);
    for (const k in imgs){ const full = !!DATA.variants[k].full;
    v.add[k] = tex(v.gl, imgs[k][0], full); v.att[k] = tex(v.gl, imgs[k][1], full); v.add2[k] = tex(v.gl, imgs[k][2], full);
    v.extra[k] = imgs[k].extra.map(im => tex(v.gl, im, full)); }
  }
  pick(); requestAnimationFrame(loop);
}
function pick(){
  if (!DATA.variants[cand + '@' + res]) { const k0 = Object.keys(DATA.variants).find(k => k.startsWith(cand + '@')); res = k0 ? k0.split('@')[1] : '1x'; }
  cur = cand + '@' + res;
  document.querySelectorAll('#varBtns input').forEach(r=>r.checked = r.value===cand);
  document.querySelectorAll('input[name=res]').forEach(r=>r.checked = r.value===res);
  const V = DATA.variants[cur], vid = document.getElementById('vid');
  if (!vid.src.endsWith(V.video)) vid.src = V.video;
  vid.style.width = '360px';
  const m = V.meta, r = V.report;
  document.getElementById('info').innerHTML = [
    ['循环长度', r.loop.loop_seconds+' 秒（接缝交叉淡化 '+(r.loop.fade_frames/24).toFixed(2)+' 秒）'],
    ['序列帧', m.frames+' 帧 @ '+m.fps+' fps，相邻帧插值播放'],
    ['单帧分辨率', m.frame_w+'×'+m.frame_h+'（覆盖画布 '+(m.crop_canvas_px[2]-m.crop_canvas_px[0])+'×'+(m.crop_canvas_px[3]-m.crop_canvas_px[1])+' 像素）'],
    ['图集', V.full ? ((m.pages||1)+' 页 × '+m.atlas_w+'×'+m.atlas_h+' · 每页 '+m.cols+'×'+m.rows+' 格 · ASTC '+(m.astc||'6x6')+' 约 '+(m.astc_mb ?? m.astc6x6_mb)+' MB（含 mipmap 约 '+(m.astc_mb_with_mips ?? m.astc6x6_mb_with_mips)+' MB）')
                    : m.atlas_w+'×'+m.atlas_h+' · '+m.cols+'×'+m.rows+' 格 · ASTC 6×6 约 '+m.astc6x6_mb+' MB'],
    ...(V.full ? [['源图', '序列帧 '+(r.compress.format||'jpg').toUpperCase()+' 共 '+(r.compress.atlas_kb ?? r.compress.atlas_jpg_kb)+' KB（'+((r.compress.atlas_psnr_db ?? r.compress.atlas_jpg_psnr_db)==='lossless'?'无损':'PSNR '+(r.compress.atlas_psnr_db ?? r.compress.atlas_jpg_psnr_db)+' dB')+'）+ mask.png '+r.compress.mask_png_kb+' KB']] : []),
    ...(V.full ? [['帧率', Math.round(m.fps)+' fps'+((m.speed||1)!==1?' · '+m.speed+' 倍速，一圈 '+(m.frames/m.fps).toFixed(2)+' 秒':'')+'；单帧 '+m.frame_w+'×'+m.frame_h+(m.fill?'（填满格子）':'')]] : []),
    ['整岛漂移', (r.stab_shift_max_px ?? r.stab_shift_max_px_halfres)+' 像素（视频像素）'],
    ['视频首帧与原图差异', r.first_frame_mad+'（0~255 平均差，岛内）'],
  ].map(x=>'<tr><td>'+x[0]+'</td><td>'+x[1]+'</td></tr>').join('');
}
let simT = 0, last = performance.now();
function loop(now){
  const dt = Math.min((now - last)/1000, 0.1); last = now;
  if (!document.getElementById('pause').checked) simT += dt * parseFloat(document.getElementById('speed').value);
  const anim = document.getElementById('anim').checked ? 1 : 0;
  const V = DATA.variants[cur], m = V.meta, L = DATA.bases[V.tag].layout;
  for (const v of views){
    const {gl, U} = v; gl.viewport(0, 0, gl.canvas.width, gl.canvas.height);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, v.base[V.tag]);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, v.add[cur]);
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, v.att[cur]);
    gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, v.add2[cur]);
    gl.uniform1i(U('uBase'), 0); gl.uniform1i(U('uAdd'), 1); gl.uniform1i(U('uAtt'), 2); gl.uniform1i(U('uAdd2'), 3);
    for (let e = 0; e < 6; e++) { const tx = (v.extra[cur] || [])[e] || v.add2[cur];
      gl.activeTexture(gl.TEXTURE4 + e); gl.bindTexture(gl.TEXTURE_2D, tx); gl.uniform1i(U('uP' + (e + 2)), 4 + e); }
    gl.uniform2f(U('uCanvas'), L.canvas_w, L.canvas_h);
    gl.uniform2f(U('uSrcOff'), L.off_x, L.off_y); gl.uniform2f(U('uSrcSize'), L.src_w, L.src_h);
    gl.uniform4f(U('uCrop'), ...m.crop_canvas_px);
    gl.uniform4f(U('uGrid'), m.cols, m.rows, m.cell_w, m.cell_h);
    gl.uniform2f(U('uFrameSize'), m.frame_w, m.frame_h);
    gl.uniform2f(U('uAtlasSize'), m.atlas_w, m.atlas_h);
    gl.uniform1f(U('uFrames'), m.frames); gl.uniform1f(U('uFps'), m.fps);
    gl.uniform1f(U('uFull'), V.full ? 1 : 0); gl.uniform1f(U('uPad'), m.pad || 0);
    gl.uniform1f(U('uPageFrames'), m.page_frames || 100000);
    gl.uniform2f(U('uDynLum'), ...(m.dyn_lum || [0.012, 0.035]));
    gl.uniform1f(U('uTime'), simT + v.phase); gl.uniform1f(U('uAnim'), anim);
    gl.uniform3f(U('uSea'), ...DATA.sea);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  requestAnimationFrame(loop);
}
const vb = document.getElementById('varBtns');
for (const k of [...new Set(Object.keys(DATA.variants).map(x=>x.split('@')[0]))]){ if(!DATA.variants[k+'@1x']) continue; const l=document.createElement('label');
  l.innerHTML='<input type="radio" name="var" value="'+k+'"> '+DATA.variants[k+'@1x'].label+'　'; l.querySelector('input').onchange=()=>{cand=k; pick();}; vb.appendChild(l); }
// 档位按钮按产出目录生成：out/<变体>_full → full，out/<变体>_full12 → full12（对比实验），差分版 1x / 2x
const rb = document.getElementById('resBtns');
for (const rk of [...new Set(Object.keys(DATA.variants).map(x=>x.split('@')[1]))]){
  const V = DATA.variants[Object.keys(DATA.variants).find(x=>x.endsWith('@'+rk))], m = V.meta;
  const lab = V.full ? '整帧 '+Math.round(m.fps)+'fps'+((m.speed||1)!==1?' · '+m.speed+' 倍速':'')+'（'+(m.pages||1)+' 页 · 单帧 '+(+m.scale_vs_canvas).toFixed(2)+'）'
                     : (rk === '1x' ? '差分 2048²' : '差分 2048×4096');
  const fmt = V.full ? ' · '+((m.atlas_files||['x.jpg'])[0].split('.').pop().toUpperCase())+' ['+rk+']' : '';
  const l = document.createElement('label'); l.innerHTML = '<input type="radio" name="res" value="'+rk+'"> '+lab+fmt+'　'; rb.appendChild(l);
}
document.querySelectorAll('input[name=res]').forEach(r=>r.onchange=()=>{res=r.value; pick();});
makeView('near', 617/1024, 0); makeView('n0', 205/1024, 0); makeView('n1', 205/1024, 1.37); makeView('n2', 205/1024, 2.91);
const Q = new URLSearchParams(location.search);
if (Q.has('v')) cand = Q.get('v'); if (Q.has('r')) res = Q.get('r');
if (Q.has('t')) simT = parseFloat(Q.get('t'));
if (Q.get('pause') === '1') document.getElementById('pause').checked = true;
if (Q.get('anim') === '0') document.getElementById('anim').checked = false;
if (Q.get('shot') === '1') document.body.classList.add('shot');   // 截图模式：只留「拉到最近」画布，贴在左上角
setup().catch(e=>showErr('初始化失败: '+(e.stack||e)));
</script></body></html>"""



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("variants", nargs="+")
    a = ap.parse_args()
    wd, job = load_job(a.workdir)
    sea = np.median(np.asarray(sea_patch(), np.float32).reshape(-1, 3), axis=0) / 255.0
    data = {"sea": [round(float(v), 4) for v in sea], "bases": {}, "variants": {}}
    for k in a.variants:
        vrec = job.get("video", {}).get(k, {})
        tag = vrec.get("tag", "")
        if tag not in data["bases"]:
            layout = json.loads((wd / "input" / f"layout{tag}.json").read_text(encoding="utf-8"))
            data["bases"][tag] = {"img": b64_file(rpath(layout["src"])), "layout": layout}
        label = k + (" · 重画底座" if vrec.get("base") else " · 原画") + (" · 首尾帧" if vrec.get("mode") == "firstlast" else " · 只给首帧")
        for fd in sorted((wd / "out").glob(f"{k}_full*")):        # _full = 正式产出；_full12 等 = --out-suffix 对比实验
          rk = "full" + fd.name[len(k) + 5:]
          fm = fd / "meta.json"
          jf = json.loads(fm.read_text(encoding="utf-8")).get("atlas_files", ["atlas.jpg"]) if fm.exists() else []
          if jf and (fd / jf[0]).exists():
            data["variants"][f"{k}@{rk}"] = {
                  "label": label, "tag": tag, "full": True,
                  "add": b64_jpg(fd / jf[0]),
                  "add2": b64_jpg(fd / jf[1 if len(jf) > 1 else 0]),
                  "pagesExtra": [b64_jpg(fd / x) for x in jf[2:8]],
                  "att": b64_file(fd / "mask.png"),
                  "meta": json.loads((fd / "meta.json").read_text(encoding="utf-8")),
                  "report": json.loads((fd / "report.json").read_text(encoding="utf-8")),
                  "video": f"video/{k}.mp4"}
        for res in ("1x", "2x"):
            d = wd / "out" / f"{k}_{res}"
            if not (d / "atlas.png").exists():
                continue
            atlas = Image.open(d / "atlas.png").convert("RGBA")
            data["variants"][f"{k}@{res}"] = {
                "label": label, "tag": tag,
                "add": b64_img(atlas.convert("RGB")), "att": b64_img(atlas.getchannel("A")),
                "meta": json.loads((d / "meta.json").read_text(encoding="utf-8")),
                "report": json.loads((d / "report.json").read_text(encoding="utf-8")),
                "video": f"video/{k}.mp4"}
    if not data["variants"]:
        raise SystemExit("没有可用的 out/<变体>_full/atlas.jpg 或 out/<变体>_1x/atlas.png，先跑 extract_full.py / extract.py")
    title = job.get("skin_name") or job.get("skin_key")
    out = wd / ("preview_" + "_".join(a.variants) + ".html")
    out.write_text(HTML.replace("__TITLE__", str(title)).replace("__DATA__", json.dumps(data, ensure_ascii=False)),
                   encoding="utf-8")
    print(out, round(out.stat().st_size / 1e6, 2), "MB", list(data["variants"]))


if __name__ == "__main__":
    main()
