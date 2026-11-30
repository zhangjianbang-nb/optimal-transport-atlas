(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var boot = $("#boot"), toastEl = $("#toast"), progress = $("#progress");
  var views = ["top", "branches", "deep", "sims", "links", "quiz", "glossary", "papers", "books"];
  var current = "top";
  var query = "";
  var paperTag = "";

  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("on");
    clearTimeout(toast._t);
    toast._t = setTimeout(function () { toastEl.classList.remove("on"); }, 1800);
  }

  function viewEl(name) { return document.getElementById("view-" + name); }

  function showView(name, anchor, focus) {
    if (views.indexOf(name) < 0) name = "top";
    current = name;
    views.forEach(function (v) {
      var el = viewEl(v);
      if (el) el.classList.toggle("on", v === name);
    });
    $$(".tab").forEach(function (b) {
      var on = b.getAttribute("data-view") === name;
      b.classList.toggle("on", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
      b.tabIndex = on ? 0 : -1;
    });
    document.body.setAttribute("data-view", name);
    document.title = ({
      top: "最优传输地图", branches: "分支 · 最优传输地图", deep: "深读 · 最优传输地图",
      sims: "仿真 · 最优传输地图", links: "交汇 · 最优传输地图", quiz: "自测 · 最优传输地图",
      glossary: "术语 · 最优传输地图", papers: "论文 · 最优传输地图", books: "书目 · 最优传输地图"
    })[name] || "最优传输地图";
    applySearch();
    if (anchor) {
      requestAnimationFrame(function () {
        var target = document.getElementById(anchor);
        if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
        else window.scrollTo({ top: 0, behavior: "smooth" });
      });
    } else {
      window.scrollTo({ top: 0, behavior: "auto" });
    }
    if (focus) {
      var h = $(".view.on h1, .view.on h2");
      if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    }
  }

  function parseHash() {
    var h = location.hash.replace(/^#\/?/, "");
    var parts = h.split("/").filter(Boolean);
    var name = parts[0] || "top";
    var anchor = parts[1] || "";
    if (anchor && name === "branches" && /^b\d\d$/.test(anchor)) anchor = anchor;
    if (anchor && name === "deep" && /^b\d\d$/.test(anchor)) anchor = "e-" + anchor;
    if (anchor && name === "sims") anchor = "sim-" + anchor;
    showView(name, anchor, false);
  }

  function go(name, anchor) {
    var hash = "#/" + name + (anchor ? "/" + anchor : "");
    if (location.hash === hash) {
      showView(name, anchor, true);
    } else {
      location.hash = hash;
    }
  }

  // tabs
  $$(".tab").forEach(function (b) {
    b.addEventListener("click", function () { go(b.getAttribute("data-view")); });
    b.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      var list = $$(".tab");
      var i = list.indexOf(b);
      var n = e.key === "ArrowRight" ? (i + 1) % list.length : (i - 1 + list.length) % list.length;
      list[n].focus();
      list[n].click();
    });
  });

  window.addEventListener("hashchange", parseHash);

  // progress
  var tocPill = $("#mobileToc"), lastY = 0;
  function onScroll() {
    var h = document.documentElement;
    var y = h.scrollTop || document.body.scrollTop;
    var max = h.scrollHeight - h.clientHeight;
    var p = max > 0 ? y / max : 0;
    if (progress) progress.style.width = (p * 100).toFixed(2) + "%";
    if (tocPill) {
      if (window.innerWidth <= 720) {
        if (y > lastY + 6 && y > 240) tocPill.classList.add("toc-hide");
        else if (y < lastY - 6 || y < 120) tocPill.classList.remove("toc-hide");
      } else tocPill.classList.remove("toc-hide");
    }
    lastY = y;
    // branch jump highlight
    if (current === "branches") {
      var branches = $$(".branch");
      var best = null, bestD = 1e9;
      branches.forEach(function (br) {
        var r = br.getBoundingClientRect();
        var d = Math.abs(r.top - (parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--top")) + 58));
        if (d < bestD) { bestD = d; best = br; }
      });
      $$(".bj").forEach(function (a) { a.classList.toggle("on", best && a.getAttribute("data-branch") === best.id); });
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);

  // search
  function applySearch() {
    var q = query.trim().toLowerCase();
    var view = viewEl(current);
    var status = $("#searchStatus");
    var hits = 0, total = 0;
    if (view) {
      var els = $$("[data-search]", view);
      els.forEach(function (el) {
        total++;
        var hay = (el.getAttribute("data-search") || "") + " " + (el.textContent || "");
        var ok = !q || hay.toLowerCase().indexOf(q) >= 0;
        if (current === "papers" && paperTag) {
          var tags = (el.getAttribute("data-tags") || "").split(" ");
          if (tags.indexOf(paperTag) < 0) ok = false;
        }
        el.classList.toggle("hide", !ok);
        if (ok) hits++;
      });
    }
    if (status) {
      if (!q && !(current === "papers" && paperTag)) status.textContent = "";
      else status.textContent = "当前视图 " + hits + " / " + total + " 条命中";
    }
    var gc = $("#glossCount");
    if (gc && current === "glossary") {
      var vis = $$(".gloss").filter(function (g) { return !g.classList.contains("hide"); }).length;
      gc.textContent = vis + " / " + $$(".gloss").length + " 条";
    }
  }

  var qInput = $("#q");
  if (qInput) {
    qInput.addEventListener("input", function () { query = qInput.value; applySearch(); });
    qInput.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { qInput.value = ""; query = ""; applySearch(); qInput.blur(); }
    });
  }
  var qClear = $("#searchClear");
  if (qClear) qClear.addEventListener("click", function () {
    if (qInput) { qInput.value = ""; qInput.focus(); }
    query = ""; applySearch();
  });

  // branch filter + jump
  $$(".tf").forEach(function (b) {
    b.addEventListener("click", function () {
      var t = b.getAttribute("data-track");
      $$(".tf").forEach(function (x) { x.classList.toggle("on", x === b); });
      $$(".branch").forEach(function (br) {
        br.style.display = (!t || t === "全部" || br.getAttribute("data-track") === t) ? "" : "none";
      });
      $$(".bj").forEach(function (a) {
        var br = document.getElementById(a.getAttribute("data-branch"));
        a.style.display = br && br.style.display !== "none" ? "" : "none";
      });
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  });
  $$(".bj").forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      go("branches", a.getAttribute("data-branch"));
    });
  });

  // glossary filter
  var gInput = $("#gq");
  if (gInput) gInput.addEventListener("input", function () {
    var q = gInput.value.trim().toLowerCase();
    $$(".gloss").forEach(function (g) {
      g.classList.toggle("hide", q && (g.textContent || "").toLowerCase().indexOf(q) < 0);
    });
    var gc = $("#glossCount");
    if (gc) gc.textContent = $$(".gloss").filter(function (g) { return !g.classList.contains("hide"); }).length + " / " + $$(".gloss").length + " 条";
  });

  // paper tags
  $$(".ptag").forEach(function (b) {
    b.addEventListener("click", function () {
      var t = b.getAttribute("data-tag");
      paperTag = (paperTag === t) ? "" : t;
      $$(".ptag").forEach(function (x) { x.classList.toggle("on", x.getAttribute("data-tag") === paperTag); });
      applySearch();
    });
  });

  // quiz reveal all
  var revealAll = $("#quizRevealAll");
  if (revealAll) revealAll.addEventListener("click", function () {
    var open = revealAll.getAttribute("data-open") !== "1";
    $$(".quiz-item details").forEach(function (d) { d.open = open; });
    revealAll.setAttribute("data-open", open ? "1" : "0");
    revealAll.textContent = open ? "收起全部答案" : "显示全部答案";
  });

  // sim links from nodes
  document.addEventListener("click", function (e) {
    var t = e.target.closest("[data-sim-link]");
    if (t) { e.preventDefault(); go("sims", "sim-" + t.getAttribute("data-sim-link")); }
    var b = e.target.closest("[data-branch-link]");
    if (b) { e.preventDefault(); go("branches", b.getAttribute("data-branch-link")); }
    var d = e.target.closest("[data-deep-link]");
    if (d) { e.preventDefault(); go("deep", "e-" + d.getAttribute("data-deep-link")); }
    var bk = e.target.closest("[data-book-link]");
    if (bk) {
      e.preventDefault();
      go("books");
      var id = bk.getAttribute("data-book-link");
      setTimeout(function () {
        var el = document.getElementById("book-" + id);
        if (el) { el.scrollIntoView({ behavior: "smooth", block: "center" }); el.classList.add("flash"); setTimeout(function () { el.classList.remove("flash"); }, 1200); }
      }, 120);
    }
  });

  // mobile toc
  var tocBtn = $("#mobileToc"), drawer = $("#tocDrawer"), mask = $("#tocMask"), tocClose = $("#tocClose");
  function openToc(open) {
    if (!drawer) return;
    drawer.classList.toggle("on", open);
    if (mask) mask.classList.toggle("on", open);
    document.body.classList.toggle("toc-open", open);
    if (tocBtn) tocBtn.setAttribute("aria-expanded", open ? "true" : "false");
  }
  if (tocBtn) tocBtn.addEventListener("click", function () { openToc(true); });
  if (tocClose) tocClose.addEventListener("click", function () { openToc(false); });
  if (mask) mask.addEventListener("click", function () { openToc(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") openToc(false); });
  $$(".toc-body a").forEach(function (a) { a.addEventListener("click", function () { openToc(false); }); });

  // KaTeX
  function renderMath() {
    if (typeof renderMathInElement !== "function") return;
    try {
      renderMathInElement(document.body, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "\\[", right: "\\]", display: true },
          { left: "$", right: "$", display: false },
          { left: "\\(", right: "\\)", display: false }
        ],
        throwOnError: false,
        strict: false,
        ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code"]
      });
    } catch (err) { /* keep raw TeX visible */ }
  }

  function ready() {
    parseHash();
    renderMath();
    onScroll();
    setTimeout(function () { if (boot) boot.classList.add("gone"); }, 260);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();

  window.__ot = { go: go, showView: showView, toast: toast };
})();
