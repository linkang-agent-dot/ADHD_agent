/*
 * X3 网页版节日活动 · 宿主外壳脚本（不改 H5 成品包，注入在 activity.js 之前）
 *
 * 作用：H5 对失败应答只会 toast 一句话；需要宿主接管的情况由这里处理。
 *   - WEB_NEED_GOLD_BRICK：金砖不足 / 点金砖「+」→ 弹「去充值金砖」（对齐游戏内 UIGoldBrickShortageDialog），
 *     打开服务端给的充值中心地址（error.url），充完回到本页，H5 每 2 秒轮询 snapshot，服务端补拉到账后余额自动刷新。
 *
 * 接入方式（两种通道都覆盖）：
 *   - 本机 HTTP bridge（本地调试网关）：包一层 window.fetch，看 /rpc 的应答。
 *   - 线上原生垫片：垫片收到网关应答后、交给 window.X3Activity.receive 之前调用 window.X3WebHost.inspect(resp)。
 */
(function () {
  "use strict";

  var css =
    "#x3wh-mask{position:fixed;inset:0;z-index:2147483600;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center}" +
    "#x3wh-box{width:min(320px,86vw);background:#2b1f17;border:2px solid #c99a4b;border-radius:10px;padding:18px 16px 14px;color:#f7e7c6;" +
    "font:15px/1.5 'Microsoft YaHei',sans-serif;text-align:center;box-shadow:0 8px 28px rgba(0,0,0,.5)}" +
    "#x3wh-box h3{margin:0 0 8px;font-size:17px;color:#ffd77a}" +
    "#x3wh-box .row{display:flex;justify-content:space-between;margin:2px 18px;color:#e9d6b0}" +
    "#x3wh-box .tip{margin-top:8px;font-size:12px;color:#bfa985}" +
    "#x3wh-box .btns{display:flex;gap:10px;margin-top:14px}" +
    "#x3wh-box button{flex:1;padding:9px 0;border-radius:6px;border:0;font:600 15px 'Microsoft YaHei',sans-serif;cursor:pointer}" +
    "#x3wh-go{background:linear-gradient(#ffd96b,#e0a526);color:#3a2408}#x3wh-cancel{background:#5a4a3c;color:#f1e3c8}";

  function ensureStyle() {
    if (document.getElementById("x3wh-style")) return;
    var s = document.createElement("style");
    s.id = "x3wh-style";
    s.textContent = css;
    document.head.appendChild(s);
  }

  function fmt(n) {
    var v = Number(n);
    return isFinite(v) ? v.toLocaleString("en-US") : String(n || "0");
  }

  function showGoldBrickDialog(err) {
    if (document.getElementById("x3wh-mask")) return;
    ensureStyle();
    var cost = Number(err.cost || 0);
    var mask = document.createElement("div");
    mask.id = "x3wh-mask";
    // 非中文页面用游戏内同一弹窗（UIGoldBrickShortageDialog）的多语言文案；网页专属的说明句游戏里没有，省略
    var L = window.__X3LANG && window.__X3LANG.L;
    if (L) {
      mask.innerHTML =
        '<div id="x3wh-box"><h3>' + (L.TXT_Item_Name_1700 || "") + "</h3>" +
        '<div class="row"><span>' + String(L.Text_Gold_Brick_Notice1 || "{0}").replace("{0}", "") + "</span><b>" + fmt(err.balance) + "</b></div>" +
        (cost > 0 ? '<div class="row"><span></span><b style="color:#ff6b6b">' + fmt(err.balance) + " / " + fmt(cost) + "</b></div>" : "") +
        '<div class="btns"><button id="x3wh-cancel">' + (L.Text_Cancel || "Cancel") + '</button><button id="x3wh-go">' +
        (L.Text_Gold_Brick_Notice3 || "") + "</button></div></div>";
    } else {
      mask.innerHTML =
        '<div id="x3wh-box"><h3>' + (cost > 0 ? "金砖不足" : "充值金砖") + "</h3>" +
        '<div class="row"><span>当前金砖</span><b>' + fmt(err.balance) + "</b></div>" +
        (cost > 0 ? '<div class="row"><span>本次需要</span><b>' + fmt(cost) + "</b></div>" : "") +
        '<div class="tip">将打开金砖充值中心。充值完成后回到本页，余额会自动刷新。</div>' +
        '<div class="btns"><button id="x3wh-cancel">取消</button><button id="x3wh-go">去充值金砖</button></div></div>';
    }
    document.body.appendChild(mask);
    document.getElementById("x3wh-cancel").onclick = function () { mask.remove(); };
    document.getElementById("x3wh-go").onclick = function () {
      mask.remove();
      if (err.url) window.open(err.url, "_blank", "noopener");
    };
  }

  function inspect(resp) {
    try {
      var err = resp && resp.ok === false && resp.error;
      if (err && err.code === "WEB_NEED_GOLD_BRICK") showGoldBrickDialog(err);
    } catch (e) { /* 外壳只做增强，绝不影响 H5 本身 */ }
    return resp;
  }

  window.X3WebHost = { inspect: inspect };

  // 多语言超框：游戏里文本超框是缩字（BestFit / UIHelper.FitTextSingleLine，不折行），H5 只会折行撑出框。
  // 非中文页面定时扫一遍：单行框 → 不折行并缩字到放得下；多行框 → 缩字到高度放得下；最小缩到原字号 55%。
  // 只处理宽≥40、高≥12 的框（数量角标那类小框原样，与中文页一致）。
  function fitTexts() {
    var nodes = document.querySelectorAll(".native-text");
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      var r = el.getBoundingClientRect();
      if (r.width < 40 || r.height < 12 || !el.textContent) continue;
      var base = parseFloat(el.dataset.x3fitBase || getComputedStyle(el).fontSize);
      if (!el.dataset.x3fitBase) el.dataset.x3fitBase = String(base);
      var single = r.height < base * 1.8;
      if (single) el.style.whiteSpace = "nowrap";
      var rg = document.createRange();
      rg.selectNodeContents(el);
      var t = rg.getBoundingClientRect();
      var over = single ? t.width - r.width : t.height - r.height;
      if (over <= 2) continue;
      var size = parseFloat(getComputedStyle(el).fontSize);
      var scale = single ? r.width / t.width : Math.sqrt(r.height / t.height);
      el.style.fontSize = Math.max(base * 0.45, size * scale * 0.97) + "px";
    }
  }
  setInterval(function () {
    try { if (window.__X3LANG) fitTexts(); } catch (e) { /* 只做增强 */ }
  }, 600);

  var rawFetch = window.fetch && window.fetch.bind(window);
  if (rawFetch) {
    window.fetch = function (input, init) {
      return rawFetch(input, init).then(function (res) {
        // H5 传的是 URL 对象（new URL(bridge, location.href)），也可能是字符串或 Request
        var url = input && typeof input === "object" ? input.url || input.href || "" : String(input || "");
        if (/\/rpc(\?|$)/.test(url)) {
          res.clone().json().then(inspect, function () {});
        }
        return res;
      });
    };
  }
})();
