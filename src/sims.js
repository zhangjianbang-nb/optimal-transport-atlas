/* Optimal Transport Atlas — seven canvas simulations. */
(function () {
  "use strict";
  var BG = "#111b1f", GRID = "rgba(220,235,232,.045)", CREAM = "#e9dfc7";
  var COPPER = "#d08a5a", TEAL = "#63b7ab", VIOLET = "#a79ad0", DIM = "#6f8284";
  var sims = {}, active = {}, draws = {};
  var dpr = Math.min(2, window.devicePixelRatio || 1);

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  function setupCanvas(cv) {
    var W = parseInt(cv.getAttribute("width"), 10) || 900;
    var H = parseInt(cv.getAttribute("height"), 10) || 380;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    cv.style.width = "100%";
    cv.style.height = "auto";
    cv.style.aspectRatio = W + " / " + H;
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, W: W, H: H };
  }

  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a += 0x6D2B79F5;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function gauss(r) {
    var u = 0, v = 0;
    while (u === 0) u = r();
    while (v === 0) v = r();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function normCdf(x) {
    var t = 1 / (1 + 0.2316419 * Math.abs(x));
    var d = 0.3989423 * Math.exp(-x * x / 2);
    var p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
    return x > 0 ? 1 - p : p;
  }

  function txt(ctx, s, x, y, color, size, align, weight) {
    ctx.save();
    ctx.fillStyle = color || CREAM;
    ctx.font = (weight || 400) + " " + (size || 11) + "px 'SFMono-Regular','JetBrains Mono',Menlo,monospace";
    ctx.textAlign = align || "left";
    ctx.textBaseline = "middle";
    ctx.fillText(s, x, y);
    ctx.restore();
  }

  function bg(ctx, W, H) {
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = BG;
    ctx.fillRect(0, 0, W, H);
    var g = ctx.createRadialGradient(W * 0.5, H * 0.35, 10, W * 0.5, H * 0.35, W * 0.7);
    g.addColorStop(0, "rgba(60,110,105,.10)");
    g.addColorStop(1, "rgba(17,27,31,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = GRID;
    ctx.lineWidth = 1;
    for (var x = 0; x <= W; x += 45) {
      ctx.beginPath(); ctx.moveTo(x + 0.5, 0); ctx.lineTo(x + 0.5, H); ctx.stroke();
    }
    for (var y = 0; y <= H; y += 45) {
      ctx.beginPath(); ctx.moveTo(0, y + 0.5); ctx.lineTo(W, y + 0.5); ctx.stroke();
    }
  }

  function line(ctx, x1, y1, x2, y2, color, w, dash) {
    ctx.save();
    ctx.strokeStyle = color; ctx.lineWidth = w || 1;
    if (dash) ctx.setLineDash(dash);
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    ctx.restore();
  }

  function dot(ctx, x, y, r, color, glow) {
    ctx.save();
    if (glow) { ctx.shadowColor = color; ctx.shadowBlur = glow; }
    ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  function arrow(ctx, x1, y1, x2, y2, color, alpha, head) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.strokeStyle = color; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    var a = Math.atan2(y2 - y1, x2 - x1);
    var h = head || 4;
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - h * Math.cos(a - 0.5), y2 - h * Math.sin(a - 0.5));
    ctx.lineTo(x2 - h * Math.cos(a + 0.5), y2 - h * Math.sin(a + 0.5));
    ctx.closePath(); ctx.fillStyle = color; ctx.fill();
    ctx.restore();
  }

  function slider(side, label, min, max, step, value, fmt, oninput) {
    var wrap = document.createElement("div");
    wrap.className = "ctrl";
    var lab = document.createElement("label");
    var span = document.createElement("span"); span.textContent = label;
    var b = document.createElement("b"); b.textContent = fmt(value);
    lab.appendChild(span); lab.appendChild(b);
    var inp = document.createElement("input");
    inp.type = "range"; inp.min = min; inp.max = max; inp.step = step; inp.value = value;
    inp.setAttribute("aria-label", label);
    inp.addEventListener("input", function () {
      var v = parseFloat(inp.value);
      b.textContent = fmt(v);
      oninput(v);
    });
    wrap.appendChild(lab); wrap.appendChild(inp);
    side.appendChild(wrap);
    return inp;
  }

  function button(side, label, onclick) {
    var b = document.createElement("button");
    b.className = "sbtn"; b.type = "button"; b.textContent = label;
    b.addEventListener("click", onclick);
    side.appendChild(b);
    return b;
  }

  function readout(id, html) {
    var el = document.getElementById("out-" + id);
    if (el) el.innerHTML = html;
  }

  function kde(samples, xmin, xmax, n, bw) {
    var out = new Array(n), N = samples.length;
    for (var i = 0; i < n; i++) {
      var x = xmin + (xmax - xmin) * (i + 0.5) / n, s = 0;
      for (var j = 0; j < N; j++) {
        var d = (x - samples[j]) / bw;
        s += Math.exp(-0.5 * d * d);
      }
      out[i] = s / (N * bw * Math.sqrt(2 * Math.PI));
    }
    return out;
  }

  function maxOf(a) { var m = 0; for (var i = 0; i < a.length; i++) if (a[i] > m) m = a[i]; return m || 1; }

  function density(ctx, samples, xmin, xmax, baseline, dir, amp, color, W, pad) {
    var n = 180;
    var dens = kde(samples, xmin, xmax, n, (xmax - xmin) / 26);
    var m = maxOf(dens);
    var g = ctx.createLinearGradient(0, baseline, 0, baseline - dir * amp);
    g.addColorStop(0, "rgba(17,27,31,.05)");
    g.addColorStop(1, color);
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(pad, baseline);
    for (var i = 0; i < n; i++) {
      var x = pad + (W - 2 * pad) * (i + 0.5) / n;
      var y = baseline - dir * (dens[i] / m) * amp;
      ctx.lineTo(x, y);
    }
    ctx.lineTo(W - pad, baseline);
    ctx.closePath();
    ctx.globalAlpha = 0.22;
    ctx.fillStyle = g; ctx.fill();
    ctx.globalAlpha = 0.95;
    ctx.strokeStyle = color; ctx.lineWidth = 1.4;
    ctx.beginPath();
    for (var k = 0; k < n; k++) {
      var xx = pad + (W - 2 * pad) * (k + 0.5) / n;
      var yy = baseline - dir * (dens[k] / m) * amp;
      if (k === 0) ctx.moveTo(xx, yy); else ctx.lineTo(xx, yy);
    }
    ctx.stroke();
    ctx.restore();
    return dens;
  }

  // ---------------- 1D quantile transport ----------------
  function initOt1d(cv, ctx, W, H, side, api) {
    var st = { m1: -1.15, m2: 1.1, s1: 0.62, s2: 0.52, w: 0.62, p: 2 };
    var N = 360, pad = 64, xmin = -4, xmax = 4;
    var sx = [], sy = [], densS = [], densT = [];

    function quantileMix(u, m, s, w) {
      var lo = -8, hi = 8;
      for (var it = 0; it < 42; it++) {
        var mid = (lo + hi) / 2;
        var F = w * normCdf((mid - (m - 0.72)) / s) + (1 - w) * normCdf((mid - (m + 0.72)) / s);
        if (F < u) lo = mid; else hi = mid;
      }
      return (lo + hi) / 2;
    }
    function build() {
      sx = []; sy = [];
      for (var i = 0; i < N; i++) {
        var u = (i + 0.5) / N;
        sx.push(quantileMix(u, st.m1, st.s1, st.w));
        sy.push(quantileMix(u, st.m2, st.s2, 0.5));
      }
      densS = kde(sx, xmin, xmax, 180, 0.24);
      densT = kde(sy, xmin, xmax, 180, 0.24);
    }
    function X(x) { return pad + (W - 2 * pad) * (x - xmin) / (xmax - xmin); }

    function draw() {
      bg(ctx, W, H);
      var baseS = 150, baseT = 288, amp = 72;
      // target mirrored (density downward)
      ctx.save();
      ctx.beginPath(); ctx.moveTo(pad, baseT);
      var mt = maxOf(densT);
      for (var i = 0; i < densT.length; i++) {
        var x = pad + (W - 2 * pad) * (i + 0.5) / densT.length;
        ctx.lineTo(x, baseT + (densT[i] / mt) * amp);
      }
      ctx.lineTo(W - pad, baseT); ctx.closePath();
      ctx.globalAlpha = .20; ctx.fillStyle = TEAL; ctx.fill();
      ctx.globalAlpha = .95; ctx.strokeStyle = TEAL; ctx.lineWidth = 1.4; ctx.stroke();
      ctx.restore();
      // source density upward
      ctx.save();
      ctx.beginPath(); ctx.moveTo(pad, baseS);
      var ms = maxOf(densS);
      for (var j = 0; j < densS.length; j++) {
        var xx = pad + (W - 2 * pad) * (j + 0.5) / densS.length;
        ctx.lineTo(xx, baseS - (densS[j] / ms) * amp);
      }
      ctx.lineTo(W - pad, baseS); ctx.closePath();
      ctx.globalAlpha = .20; ctx.fillStyle = COPPER; ctx.fill();
      ctx.globalAlpha = .95; ctx.strokeStyle = COPPER; ctx.lineWidth = 1.4; ctx.stroke();
      ctx.restore();
      // arrows
      for (var k = 0; k < N; k += 10) {
        arrow(ctx, X(sx[k]), baseS + 4, X(sy[k]), baseT - 5, CREAM, .30, 3.4);
      }
      // baselines + ticks
      line(ctx, pad, baseS, W - pad, baseS, "rgba(233,223,199,.22)", 1);
      line(ctx, pad, baseT, W - pad, baseT, "rgba(233,223,199,.22)", 1);
      for (var q = 0; q <= 8; q++) {
        var xv = xmin + (xmax - xmin) * q / 8;
        txt(ctx, xv.toFixed(0), X(xv), baseT + amp + 18, DIM, 9, "center");
      }
      txt(ctx, "源分布  μ", pad, 28, COPPER, 11, "left", 600);
      txt(ctx, "目标分布  ν", pad, H - 24, TEAL, 11, "left", 600);
      txt(ctx, "T(x) = Fν⁻¹(Fμ(x))", W - pad, 28, DIM, 10, "right");
      var cost = 0;
      for (var z = 0; z < N; z++) cost += Math.pow(Math.abs(sx[z] - sy[z]), st.p);
      cost /= N;
      var wp = Math.pow(cost, 1 / st.p);
      readout("ot1d", "W<sub>" + st.p + "</sub> ≈ <b>" + wp.toFixed(3) + "</b> · 平均位移 <b>" + (Math.abs(st.m2 - st.m1)).toFixed(2) + "</b> · 样本 <b>" + N + "</b>");
    }

    build();
    slider(side, "源均值 μ₁", -2.5, 0.4, 0.05, st.m1, function (v) { return v.toFixed(2); }, function (v) { st.m1 = v; build(); draw(); });
    slider(side, "目标均值 μ₂", -0.4, 2.5, 0.05, st.m2, function (v) { return v.toFixed(2); }, function (v) { st.m2 = v; build(); draw(); });
    slider(side, "源宽度 σ₁", 0.25, 1.1, 0.01, st.s1, function (v) { return v.toFixed(2); }, function (v) { st.s1 = v; build(); draw(); });
    slider(side, "目标宽度 σ₂", 0.25, 1.1, 0.01, st.s2, function (v) { return v.toFixed(2); }, function (v) { st.s2 = v; build(); draw(); });
    slider(side, "混合权重 w", 0.2, 0.9, 0.01, st.w, function (v) { return v.toFixed(2); }, function (v) { st.w = v; build(); draw(); });
    slider(side, "成本阶 p", 1, 3, 1, st.p, function (v) { return "p = " + v; }, function (v) { st.p = v; draw(); });
    draw();
    return draw;
  }

  // ---------------- 2D Sinkhorn ----------------
  function initSinkhorn(cv, ctx, W, H, side, api) {
    var st = { eps: 0.06, rot: 0, scale: 1 };
    var n = 38, pad = 52;
    var src = [], tgt = [], plan = [], C = [];

    function makeClouds() {
      var r = rng(7);
      src = []; tgt = [];
      for (var i = 0; i < n; i++) {
        var a = (i / n) * Math.PI * 2 + st.rot * Math.PI / 180;
        var rad = 0.155 + 0.018 * Math.sin(5 * a);
        src.push([0.27 + rad * Math.cos(a), 0.50 + rad * Math.sin(a)]);
      }
      for (var j = 0; j < n; j++) {
        var c = j % 2 === 0 ? [0.73, 0.34] : [0.73, 0.66];
        tgt.push([c[0] + 0.065 * st.scale * gauss(r), c[1] + 0.065 * st.scale * gauss(r)]);
      }
      C = [];
      for (var p = 0; p < n; p++) {
        C[p] = [];
        for (var q = 0; q < n; q++) {
          var dx = src[p][0] - tgt[q][0], dy = src[p][1] - tgt[q][1];
          C[p][q] = (dx * dx + dy * dy) * 3.2;
        }
      }
    }
    function sinkhorn() {
      var K = [], a = [], b = [];
      var e = st.eps;
      for (var i = 0; i < n; i++) {
        K[i] = []; a[i] = 1 / n; b[i] = 1 / n;
        for (var j = 0; j < n; j++) K[i][j] = Math.exp(-C[i][j] / e) + 1e-300;
      }
      for (var it = 0; it < 90; it++) {
        for (var r = 0; r < n; r++) {
          var s = 0;
          for (var c = 0; c < n; c++) s += K[r][c] * b[c];
          a[r] = (1 / n) / (s + 1e-300);
        }
        for (var c2 = 0; c2 < n; c2++) {
          var s2 = 0;
          for (var r2 = 0; r2 < n; r2++) s2 += K[r2][c2] * a[r2];
          b[c2] = (1 / n) / (s2 + 1e-300);
        }
      }
      plan = [];
      for (var ii = 0; ii < n; ii++) {
        plan[ii] = [];
        for (var jj = 0; jj < n; jj++) plan[ii][jj] = a[ii] * K[ii][jj] * b[jj];
      }
    }
    function X(x) { return pad + x * (W - 2 * pad); }
    function Y(y) { return pad + y * (H - 2 * pad); }

    function draw() {
      bg(ctx, W, H);
      // transport segments
      var segs = [];
      for (var i = 0; i < n; i++) for (var j = 0; j < n; j++) {
        if (plan[i] && plan[i][j] > 0.0012) segs.push([plan[i][j], i, j]);
      }
      segs.sort(function (a, b) { return b[0] - a[0]; });
      segs = segs.slice(0, 150);
      for (var s = 0; s < segs.length; s++) {
        var w = segs[s][0], i2 = segs[s][1], j2 = segs[s][2];
        var al = clamp(.08 + w * 22, .10, .62);
        ctx.save();
        ctx.strokeStyle = "rgba(208,138,90," + al + ")";
        ctx.lineWidth = 0.7 + Math.min(2.2, w * 26);
        ctx.beginPath();
        ctx.moveTo(X(src[i2][0]), Y(src[i2][1]));
        ctx.bezierCurveTo(X(src[i2][0]), Y(src[i2][1]) - 20, X(tgt[j2][0]), Y(tgt[j2][1]) + 20, X(tgt[j2][0]), Y(tgt[j2][1]));
        ctx.stroke();
        ctx.restore();
      }
      for (var p = 0; p < n; p++) dot(ctx, X(src[p][0]), Y(src[p][1]), 3.1, TEAL, 6);
      for (var q = 0; q < n; q++) dot(ctx, X(tgt[q][0]), Y(tgt[q][1]), 3.1, COPPER, 6);
      txt(ctx, "源点云  μ", pad, 26, TEAL, 10, "left", 600);
      txt(ctx, "目标点云  ν", W - pad, 26, COPPER, 10, "right", 600);
      txt(ctx, "ε = " + st.eps.toFixed(3), W - pad, H - 18, DIM, 10, "right");
      var ent = 0, mx = 0;
      for (var a1 = 0; a1 < n; a1++) for (var b1 = 0; b1 < n; b1++) {
        var v = plan[a1][b1];
        if (v > 0) ent -= v * Math.log(v);
        if (v > mx) mx = v;
      }
      readout("sinkhorn2d", "耦合熵 <b>" + ent.toFixed(2) + "</b> · 最大单元 <b>" + mx.toFixed(4) + "</b> · 线段 <b>" + segs.length + "</b>");
    }

    makeClouds(); sinkhorn();
    slider(side, "熵正则 ε", 0.008, 0.25, 0.002, st.eps, function (v) { return v.toFixed(3); }, function (v) { st.eps = v; sinkhorn(); draw(); });
    slider(side, "源点云旋转", 0, 360, 1, st.rot, function (v) { return v.toFixed(0) + "°"; }, function (v) { st.rot = v; makeClouds(); sinkhorn(); draw(); });
    slider(side, "目标簇尺度", 0.6, 1.6, 0.01, st.scale, function (v) { return v.toFixed(2); }, function (v) { st.scale = v; makeClouds(); sinkhorn(); draw(); });
    draw();
    return draw;
  }

  // ---------------- displacement interpolation ----------------
  function initInterp(cv, ctx, W, H, side, api) {
    var st = { t: 0.45, playing: false };
    var N = 320, pad = 50;
    var src = [], dst = [];
    var cx1 = W * 0.30, cy = H * 0.50, cx2 = W * 0.70;

    function build() {
      src = []; dst = [];
      for (var i = 0; i < N; i++) {
        var r = Math.sqrt((i + 0.5) / N) * 78;
        var a = i * 2.399963229728653;
        var x = cx1 + r * Math.cos(a), y = cy + r * Math.sin(a);
        src.push([x, y]);
        var R = 84 * (1 + 0.20 * Math.cos(2 * a) + 0.07 * Math.cos(5 * a));
        dst.push([cx2 + (r / 78) * R * Math.cos(a), cy + (r / 78) * R * Math.sin(a)]);
      }
    }
    function outline(cx, cy, fn, color) {
      ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = 1; ctx.setLineDash([4, 5]);
      ctx.beginPath();
      for (var k = 0; k <= 120; k++) {
        var a = k / 120 * Math.PI * 2;
        var p = fn(a);
        if (k === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
      }
      ctx.closePath(); ctx.stroke(); ctx.restore();
    }
    function draw() {
      bg(ctx, W, H);
      outline(cx1, cy, function (a) { return [cx1 + 80 * Math.cos(a), cy + 80 * Math.sin(a)]; }, "rgba(99,183,171,.45)");
      outline(cx2, cy, function (a) { var R = 86 * (1 + 0.20 * Math.cos(2 * a) + 0.07 * Math.cos(5 * a)); return [cx2 + R * Math.cos(a), cy + R * Math.sin(a)]; }, "rgba(208,138,90,.45)");
      for (var i = 0; i < N; i++) {
        var x = lerp(src[i][0], dst[i][0], st.t), y = lerp(src[i][1], dst[i][1], st.t);
        var c = st.t < 0.5 ? TEAL : COPPER;
        ctx.save();
        ctx.globalAlpha = 0.18;
        dot(ctx, src[i][0], src[i][1], 2, TEAL, 0);
        dot(ctx, dst[i][0], dst[i][1], 2, COPPER, 0);
        ctx.restore();
        dot(ctx, x, y, 2.6, c, 4);
      }
      // faint displacement field for a subset
      for (var j = 0; j < N; j += 16) {
        line(ctx, src[j][0], src[j][1], dst[j][0], dst[j][1], "rgba(233,223,199,.10)", 1);
      }
      txt(ctx, "t = " + st.t.toFixed(2), pad, 26, CREAM, 11, "left", 600);
      txt(ctx, "位移插值", W - pad, 26, DIM, 10, "right");
      txt(ctx, "μ", cx1 - 92, cy, TEAL, 13, "center", 600);
      txt(ctx, "ν", cx2 + 92, cy, COPPER, 13, "center", 600);
      var md = 0;
      for (var q = 0; q < N; q++) md += Math.hypot(dst[q][0] - src[q][0], dst[q][1] - src[q][1]);
      readout("interp", "时刻 <b>" + st.t.toFixed(2) + "</b> · 平均位移 <b>" + (md / N).toFixed(1) + " px</b> · 路径 <b>" + N + "</b>");
    }

    build();
    var inp = slider(side, "插值时刻 t", 0, 1, 0.01, st.t, function (v) { return v.toFixed(2); }, function (v) { st.t = v; draw(); });
    var playBtn = button(side, "播放", function () { st.playing = !st.playing; playBtn.textContent = st.playing ? "暂停" : "播放"; playBtn.classList.toggle("on", st.playing); });
    button(side, "重置", function () { st.t = 0; st.playing = false; playBtn.textContent = "播放"; playBtn.classList.remove("on"); inp.value = 0; draw(); });
    draw();
    return function (time) {
      if (!st.playing) return;
      st.t += 0.006;
      if (st.t > 1) st.t = 1, st.playing = false, playBtn.textContent = "播放", playBtn.classList.remove("on");
      inp.value = st.t;
      draw();
    };
  }

  // ---------------- Wasserstein barycenter ----------------
  function initBary(cv, ctx, W, H, side, api) {
    var st = { w1: 0.4, w2: 0.35, w3: 0.25, spread: 1 };
    var N = 520, pad = 64, xmin = -4, xmax = 4;
    var S = [], B = [];
    var baseY = [92, 146, 200], baryY = 330;

    function sampleMix(u, m, s, off, w) {
      var lo = -8, hi = 8;
      for (var it = 0; it < 40; it++) {
        var mid = (lo + hi) / 2;
        var F = w * normCdf((mid - (m - off)) / s) + (1 - w) * normCdf((mid - (m + off)) / s);
        if (F < u) lo = mid; else hi = mid;
      }
      return (lo + hi) / 2;
    }
    function build() {
      var params = [
        [-1.35, 0.55, 0.55, 0.62],
        [0.15, 0.62, 0.50, 0.52],
        [1.45, 0.48, 0.62, 0.58]
      ];
      S = [[], [], []];
      for (var k = 0; k < 3; k++) {
        for (var i = 0; i < N; i++) {
          var u = (i + 0.5) / N;
          S[k].push(sampleMix(u, params[k][0], params[k][1], st.spread * params[k][2], params[k][3]));
        }
      }
      var sum = st.w1 + st.w2 + st.w3;
      B = [];
      for (var j = 0; j < N; j++) B.push((st.w1 * S[0][j] + st.w2 * S[1][j] + st.w3 * S[2][j]) / sum);
    }
    function X(x) { return pad + (W - 2 * pad) * (x - xmin) / (xmax - xmin); }
    function draw() {
      bg(ctx, W, H);
      var cols = [COPPER, "#c9b27a", TEAL];
      var dens = [];
      for (var k = 0; k < 3; k++) {
        dens[k] = kde(S[k], xmin, xmax, 150, 0.20);
        var m = maxOf(dens[k]);
        ctx.save();
        ctx.beginPath(); ctx.moveTo(pad, baseY[k]);
        for (var i = 0; i < dens[k].length; i++) {
          var x = pad + (W - 2 * pad) * (i + 0.5) / dens[k].length;
          ctx.lineTo(x, baseY[k] - (dens[k][i] / m) * 34);
        }
        ctx.lineTo(W - pad, baseY[k]); ctx.closePath();
        ctx.globalAlpha = .13; ctx.fillStyle = cols[k]; ctx.fill();
        ctx.globalAlpha = .9; ctx.strokeStyle = cols[k]; ctx.lineWidth = 1.2; ctx.stroke();
        ctx.restore();
        txt(ctx, "μ" + (k + 1), pad - 12, baseY[k] - 18, cols[k], 10, "right", 600);
      }
      var db = kde(B, xmin, xmax, 180, 0.20), mb = maxOf(db);
      ctx.save();
      ctx.beginPath(); ctx.moveTo(pad, baryY);
      for (var j = 0; j < db.length; j++) {
        var xx = pad + (W - 2 * pad) * (j + 0.5) / db.length;
        ctx.lineTo(xx, baryY - (db[j] / mb) * 74);
      }
      ctx.lineTo(W - pad, baryY); ctx.closePath();
      ctx.globalAlpha = .18; ctx.fillStyle = VIOLET; ctx.fill();
      ctx.globalAlpha = .95; ctx.strokeStyle = VIOLET; ctx.lineWidth = 1.6; ctx.stroke();
      ctx.restore();
      txt(ctx, "Wasserstein 重心", pad, baryY + 22, VIOLET, 11, "left", 600);
      // quantile correspondence
      var qs = [0.15, 0.32, 0.5, 0.68, 0.85];
      for (var q = 0; q < qs.length; q++) {
        var idx = Math.floor(qs[q] * (N - 1));
        var xs = [X(S[0][idx]), X(S[1][idx]), X(S[2][idx]), X(B[idx])];
        ctx.save(); ctx.strokeStyle = "rgba(233,223,199,.26)"; ctx.lineWidth = 1; ctx.setLineDash([3, 4]);
        ctx.beginPath(); ctx.moveTo(xs[0], baseY[0]); ctx.lineTo(xs[1], baseY[1]); ctx.lineTo(xs[2], baseY[2]); ctx.lineTo(xs[3], baryY); ctx.stroke();
        ctx.restore();
        for (var d = 0; d < 4; d++) dot(ctx, xs[d], d < 3 ? baseY[d] : baryY, 2.8, d < 3 ? cols[d] : VIOLET, 3);
      }
      txt(ctx, "分位数对齐", W - pad, 26, DIM, 10, "right");
      var sum = st.w1 + st.w2 + st.w3;
      var mean = 0;
      for (var z = 0; z < N; z++) mean += B[z];
      mean /= N;
      var sd = 0;
      for (var z2 = 0; z2 < N; z2++) sd += (B[z2] - mean) * (B[z2] - mean);
      sd = Math.sqrt(sd / N);
      readout("bary", "权重 <b>" + (st.w1 / sum).toFixed(2) + " / " + (st.w2 / sum).toFixed(2) + " / " + (st.w3 / sum).toFixed(2) + "</b> · 重心均值 <b>" + mean.toFixed(2) + "</b> · 标准差 <b>" + sd.toFixed(2) + "</b>");
    }
    build();
    function upd() { build(); draw(); }
    slider(side, "权重 λ₁", 0, 1, 0.01, st.w1, function (v) { return v.toFixed(2); }, function (v) { st.w1 = v; upd(); });
    slider(side, "权重 λ₂", 0, 1, 0.01, st.w2, function (v) { return v.toFixed(2); }, function (v) { st.w2 = v; upd(); });
    slider(side, "权重 λ₃", 0, 1, 0.01, st.w3, function (v) { return v.toFixed(2); }, function (v) { st.w3 = v; upd(); });
    slider(side, "分布间距", 0.2, 1.3, 0.01, st.spread, function (v) { return v.toFixed(2); }, function (v) { st.spread = v; upd(); });
    draw();
    return draw;
  }

  // ---------------- JKO / Langevin in double well ----------------
  function initJko(cv, ctx, W, H, side, api) {
    var st = { T: 0.35, tau: 0.05, running: true };
    var NP = 420, pad = 46;
    var xmin = -2, xmax = 2, ymin = -1.25, ymax = 1.25;
    var px = [], py = [];
    var off = document.createElement("canvas"), offctx;
    var gw = 90, gh = 48;
    off.width = gw; off.height = gh; offctx = off.getContext("2d");
    var heat = offctx.createImageData(gw, gh);

    function V(x, y) { return (x * x - 1) * (x * x - 1) + 0.65 * y * y + 0.12 * x * y; }
    function grad(x, y) { return [4 * x * (x * x - 1) + 0.12 * y, 1.3 * y + 0.12 * x]; }
    function buildHeat() {
      var data = heat.data;
      for (var j = 0; j < gh; j++) {
        for (var i = 0; i < gw; i++) {
          var x = xmin + (xmax - xmin) * (i + .5) / gw;
          var y = ymin + (ymax - ymin) * (j + .5) / gh;
          var v = clamp(V(x, y) / 2.6, 0, 1);
          var k = (j * gw + i) * 4;
          // low potential: deep teal; high: warm charcoal
          data[k] = Math.round(18 + 34 * v);
          data[k + 1] = Math.round(48 + 18 * v);
          data[k + 2] = Math.round(46 + 6 * v);
          data[k + 3] = 255;
        }
      }
      offctx.putImageData(heat, 0, 0);
    }
    function reset() {
      var r = rng(31);
      px = []; py = [];
      for (var i = 0; i < NP; i++) { px.push(0.35 * gauss(r)); py.push(0.55 * gauss(r)); }
      draw();
    }
    function X(x) { return pad + (x - xmin) / (xmax - xmin) * (W - 2 * pad); }
    function Y(y) { return pad + (y - ymin) / (ymax - ymin) * (H - 2 * pad); }
    function draw() {
      bg(ctx, W, H);
      ctx.save();
      ctx.imageSmoothingEnabled = true;
      ctx.globalAlpha = .92;
      ctx.drawImage(off, 0, 0, W, H);
      ctx.restore();
      for (var i = 0; i < NP; i++) {
        var c = px[i] < 0 ? COPPER : TEAL;
        dot(ctx, X(px[i]), Y(py[i]), 2.1, c, 3);
      }
      txt(ctx, "V(x,y) = (x²−1)² + 0.65y² + 0.12xy", pad, 24, CREAM, 10, "left");
      txt(ctx, "双势阱", W - pad, 24, DIM, 10, "right");
      txt(ctx, "左阱", X(-1), H - 18, COPPER, 10, "center");
      txt(ctx, "右阱", X(1), H - 18, TEAL, 10, "center");
      var mx = 0, right = 0, en = 0;
      for (var j = 0; j < NP; j++) {
        mx += px[j]; if (px[j] > 0) right++;
        en += V(px[j], py[j]);
      }
      mx /= NP;
      readout("jko", "温度 <b>T=" + st.T.toFixed(2) + "</b> · 平均 x <b>" + mx.toFixed(2) + "</b> · 右阱占比 <b>" + (100 * right / NP).toFixed(0) + "%</b> · 平均能量 <b>" + (en / NP).toFixed(2) + "</b>");
    }
    function step() {
      var r = rng((Math.random() * 1e9) | 0);
      var dt = st.tau * 0.9;
      for (var i = 0; i < NP; i++) {
        var g = grad(px[i], py[i]);
        px[i] += -g[0] * dt + Math.sqrt(2 * st.T * dt) * gauss(r);
        py[i] += -g[1] * dt + Math.sqrt(2 * st.T * dt) * gauss(r);
        px[i] = clamp(px[i], xmin + .03, xmax - .03);
        py[i] = clamp(py[i], ymin + .03, ymax - .03);
      }
    }
    buildHeat(); reset();
    slider(side, "温度 T", 0.05, 1.1, 0.01, st.T, function (v) { return v.toFixed(2); }, function (v) { st.T = v; draw(); });
    slider(side, "时间步 τ", 0.01, 0.14, 0.005, st.tau, function (v) { return v.toFixed(3); }, function (v) { st.tau = v; draw(); });
    var runBtn = button(side, "暂停", function () { st.running = !st.running; runBtn.textContent = st.running ? "暂停" : "运行"; runBtn.classList.toggle("on", st.running); });
    runBtn.classList.add("on");
    button(side, "重置粒子", reset);
    return function () {
      if (!st.running) return;
      for (var k = 0; k < 2; k++) step();
      draw();
    };
  }

  // ---------------- sliced Wasserstein ----------------
  function initSliced(cv, ctx, W, H, side, api) {
    var st = { theta: 35, spread: 1 };
    var N = 190, pad = 50, mainH = H - 112;
    var S = [], T = [];
    var sw = 0;

    function make() {
      var r = rng(19);
      S = []; T = [];
      for (var i = 0; i < N; i++) {
        S.push([-0.42 + 0.20 * gauss(r), -0.06 + 0.16 * gauss(r)]);
        T.push([0.42 + 0.18 * st.spread * gauss(r), 0.07 + 0.17 * st.spread * gauss(r)]);
      }
      // sliced estimate over 36 angles
      var acc = 0;
      for (var a = 0; a < 36; a++) {
        var th = a / 36 * Math.PI;
        acc += w2proj(th);
      }
      sw = acc / 36;
    }
    function proj(th) {
      var u = [Math.cos(th), Math.sin(th)];
      var s = S.map(function (p) { return p[0] * u[0] + p[1] * u[1]; }).sort(function (a, b) { return a - b; });
      var t = T.map(function (p) { return p[0] * u[0] + p[1] * u[1]; }).sort(function (a, b) { return a - b; });
      return [s, t];
    }
    function w2proj(th) {
      var p = proj(th), s = p[0], t = p[1], acc = 0;
      for (var i = 0; i < N; i++) acc += (s[i] - t[i]) * (s[i] - t[i]);
      return Math.sqrt(acc / N);
    }
    function X(x) { return pad + (x + 1.2) / 2.4 * (W - 2 * pad); }
    function Y(y) { return 34 + (y + 0.8) / 1.6 * (mainH - 70); }
    function draw() {
      bg(ctx, W, H);
      var th = st.theta * Math.PI / 180;
      var u = [Math.cos(th), Math.sin(th)];
      var cx = W / 2, cy = 34 + (mainH - 70) / 2;
      line(ctx, cx - u[0] * 380, cy - u[1] * 260, cx + u[0] * 380, cy + u[1] * 260, "rgba(233,223,199,.28)", 1, [4, 5]);
      // projection ticks
      for (var i = 0; i < N; i += 2) {
        var s = S[i][0] * u[0] + S[i][1] * u[1];
        var t = T[i][0] * u[0] + T[i][1] * u[1];
        line(ctx, X(S[i][0]), Y(S[i][1]), cx + u[0] * s * 300, cy + u[1] * s * 200, "rgba(99,183,171,.07)", 1);
        line(ctx, X(T[i][0]), Y(T[i][1]), cx + u[0] * t * 300, cy + u[1] * t * 200, "rgba(208,138,90,.07)", 1);
      }
      for (var j = 0; j < N; j++) {
        dot(ctx, X(S[j][0]), Y(S[j][1]), 2.4, TEAL, 4);
        dot(ctx, X(T[j][0]), Y(T[j][1]), 2.4, COPPER, 4);
      }
      txt(ctx, "源  μ", pad, 20, TEAL, 10, "left", 600);
      txt(ctx, "目标  ν", W - pad, 20, COPPER, 10, "right", 600);
      // bottom projection strip
      var base = H - 46, stripTop = H - 104;
      line(ctx, pad, base, W - pad, base, "rgba(233,223,199,.20)", 1);
      var p = proj(th), s = p[0], t = p[1];
      var ds = kde(s, -1.4, 1.4, 160, 0.09), dt = kde(t, -1.4, 1.4, 160, 0.09);
      var ms = maxOf(ds), mt = maxOf(dt);
      ctx.save(); ctx.beginPath(); ctx.moveTo(pad, base);
      for (var a = 0; a < ds.length; a++) {
        var xx = pad + (W - 2 * pad) * (a + 0.5) / ds.length;
        ctx.lineTo(xx, base - (ds[a] / ms) * 40);
      }
      ctx.lineTo(W - pad, base); ctx.closePath();
      ctx.globalAlpha = .18; ctx.fillStyle = TEAL; ctx.fill();
      ctx.globalAlpha = .9; ctx.strokeStyle = TEAL; ctx.lineWidth = 1.1; ctx.stroke(); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.moveTo(pad, base);
      for (var b = 0; b < dt.length; b++) {
        var x2 = pad + (W - 2 * pad) * (b + 0.5) / dt.length;
        ctx.lineTo(x2, base + (dt[b] / mt) * 40);
      }
      ctx.lineTo(W - pad, base); ctx.closePath();
      ctx.globalAlpha = .18; ctx.fillStyle = COPPER; ctx.fill();
      ctx.globalAlpha = .9; ctx.strokeStyle = COPPER; ctx.lineWidth = 1.1; ctx.stroke(); ctx.restore();
      txt(ctx, "投影方向 θ = " + st.theta.toFixed(0) + "°", pad, stripTop - 6, DIM, 10, "left");
      txt(ctx, "一维分位数对齐", W - pad, stripTop - 6, DIM, 10, "right");
      var w2 = w2proj(th);
      readout("sliced", "投影 W₂ <b>" + w2.toFixed(3) + "</b> · 切片均值 SW₂ <b>" + sw.toFixed(3) + "</b> · 方向 <b>" + st.theta.toFixed(0) + "°</b>");
    }
    make();
    slider(side, "投影角度 θ", 0, 180, 1, st.theta, function (v) { return v.toFixed(0) + "°"; }, function (v) { st.theta = v; draw(); });
    slider(side, "目标散布", 0.5, 1.6, 0.01, st.spread, function (v) { return v.toFixed(2); }, function (v) { st.spread = v; make(); draw(); });
    draw();
    return draw;
  }

  // ---------------- Schrödinger bridge ----------------
  function initBridge(cv, ctx, W, H, side, api) {
    var st = { eps: 0.12, n: 40 };
    var pad = 54, left = 92, right = W - 92;
    var paths = [], y0 = [], y1 = [], phase = [];
    var M = 36;

    function make() {
      var r = rng(43);
      paths = []; y0 = []; y1 = [];
      for (var i = 0; i < 80; i++) {
        var a = 0.19 * gauss(r), b = 0.19 * gauss(r);
        y0.push(a); y1.push(b);
        var walk = [0], acc = 0;
        for (var k = 1; k < M; k++) { acc += gauss(r); walk.push(acc); }
        var trend = walk[M - 1];
        var bridge = [];
        var norm = Math.sqrt(M) / 2;
        for (var k2 = 0; k2 < M; k2++) bridge.push((walk[k2] - trend * k2 / (M - 1)) / norm);
        paths.push(bridge);
        phase.push(r());
      }
    }
    function Y(y) { return H * 0.5 + y * H * 0.52; }
    function draw(time) {
      bg(ctx, W, H);
      var eps = st.eps;
      var shown = Math.min(st.n, paths.length);
      var tnow = (time || 0) / 1000;
      for (var i = 0; i < shown; i++) {
        ctx.save();
        var grad = ctx.createLinearGradient(left, 0, right, 0);
        grad.addColorStop(0, "rgba(99,183,171,.55)");
        grad.addColorStop(1, "rgba(208,138,90,.55)");
        ctx.strokeStyle = grad;
        ctx.globalAlpha = 0.30;
        ctx.lineWidth = 1;
        ctx.beginPath();
        for (var k = 0; k < M; k++) {
          var t = k / (M - 1);
          var x = lerp(left, right, t);
          var y = Y(lerp(y0[i], y1[i], t) + Math.sqrt(eps) * paths[i][k] * 0.45);
          if (k === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.restore();
        // moving bead
        var ph = (tnow * 0.22 + phase[i]) % 1;
        var kk = Math.floor(ph * (M - 1));
        var tt = ph;
        var bx = lerp(left, right, tt);
        var by = Y(lerp(y0[i], y1[i], tt) + Math.sqrt(eps) * paths[i][kk] * 0.45);
        dot(ctx, bx, by, 1.8, CREAM, 2);
      }
      // endpoint clouds
      for (var j = 0; j < shown; j++) {
        dot(ctx, left + (phase[j] - .5) * 24, Y(y0[j]), 2.2, TEAL, 4);
        dot(ctx, right + (phase[j] - .5) * 24, Y(y1[j]), 2.2, COPPER, 4);
      }
      line(ctx, left, 26, left, H - 26, "rgba(99,183,171,.30)", 1, [3, 5]);
      line(ctx, right, 26, right, H - 26, "rgba(208,138,90,.30)", 1, [3, 5]);
      txt(ctx, "源  μ", left, 20, TEAL, 10, "center", 600);
      txt(ctx, "目标  ν", right, 20, COPPER, 10, "center", 600);
      txt(ctx, "t = 0", left, H - 16, DIM, 9, "center");
      txt(ctx, "t = 1", right, H - 16, DIM, 9, "center");
      txt(ctx, "ε = " + st.eps.toFixed(2), W / 2, 20, CREAM, 10, "center");
      var vals = [], mid = 0;
      for (var m = 0; m < shown; m++) { var mv = Math.sqrt(eps) * paths[m][Math.floor(M / 2)] * 0.45; vals.push(mv); mid += mv; }
      mid /= (vals.length || 1);
      var vari = 0;
      for (var v2 = 0; v2 < vals.length; v2++) vari += (vals[v2] - mid) * (vals[v2] - mid);
      vari /= (vals.length || 1);
      readout("bridge", "路径 <b>" + shown + "</b> · 中点标准差 <b>" + Math.sqrt(vari).toFixed(2) + "</b> · 端点 <b>" + shown + " 对</b>");
    }
    make();
    slider(side, "噪声 ε", 0.02, 1.2, 0.01, st.eps, function (v) { return v.toFixed(2); }, function (v) { st.eps = v; draw(); });
    slider(side, "路径条数", 15, 80, 1, st.n, function (v) { return v.toFixed(0); }, function (v) { st.n = v; draw(); });
    button(side, "重新采样", function () { make(); draw(); });
    return draw;
  }

  function register(id, init) { sims[id] = init; }

  register("ot1d", initOt1d);
  register("sinkhorn2d", initSinkhorn);
  register("interp", initInterp);
  register("bary", initBary);
  register("jko", initJko);
  register("sliced", initSliced);
  register("bridge", initBridge);

  function initOne(card) {
    if (card.getAttribute("data-ready") === "1") return;
    var id = card.getAttribute("data-sim");
    var init = sims[id];
    if (!init) return;
    var cv = card.querySelector("canvas");
    var side = card.querySelector(".sim-side");
    var ctrl = card.querySelector("#ctrl-" + id);
    var btns = card.querySelector("#btns-" + id);
    if (!cv || !side || !ctrl) return;
    card.setAttribute("data-ready", "1");
    var s = setupCanvas(cv);
    var proxy = {
      appendChild: function (el) {
        if (el.classList && el.classList.contains("sbtn")) (btns || side).appendChild(el);
        else ctrl.appendChild(el);
      }
    };
    var draw = init(cv, s.ctx, s.W, s.H, proxy, {
      active: function () { return !!active[id]; }
    });
    draws[id] = draw;
  }

  function frame(time) {
    for (var id in draws) {
      if (active[id]) {
        try { draws[id](time); } catch (e) { /* keep other sims alive */ }
      }
    }
    requestAnimationFrame(frame);
  }

  function initAll() {
    $$("[data-sim]").forEach(function (card) {
      initOne(card);
      active[card.getAttribute("data-sim")] = true;
    });
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          var id = en.target.getAttribute("data-sim");
          active[id] = en.isIntersecting;
        });
      }, { rootMargin: "120px 0px", threshold: 0 });
      $$("[data-sim]").forEach(function (card) { io.observe(card); });
    }
    requestAnimationFrame(frame);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initAll);
  else initAll();
})();
