#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the single-page Optimal Transport Atlas from data/*.json."""
import json, os, html, glob, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "index.html")
V = "20261130-10"

def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)

meta = load("meta.json")
branches = []
for i in range(1, 13):
    branches.append(load("b%02d.json" % i))
books = {b["id"]: b for b in load("books.json")["books"]}
essays = {e["id"]: e for e in load("deep.json")["essays"]}
sims = {s["id"]: s for s in load("sims.json")["sims"]}
links = load("links.json")["links"]
quiz = load("quiz.json")["groups"]
glossary = load("glossary.json")["terms"]
papers = sorted(load("papers.json")["papers"], key=lambda p: (p["year"], p["id"]))
by_id = {b["id"]: b for b in branches}
track_class = {"数学": "math", "物理": "phys", "AI": "ai"}
track_cn = {"数学": "数学主线", "物理": "物理主线", "AI": "人工智能主线"}

def esc(s):
    return html.escape(str(s), quote=False)

def attr(s):
    return html.escape(str(s), quote=True)

def book_title(bid):
    return books.get(bid, {}).get("short", bid)

def tex(s):
    return esc(s)

def node_anchor(bid, idx):
    return "%s-n%02d" % (bid, idx + 1)

def node_search(b, n):
    parts = [b["title"], n.get("name", ""), n.get("alias", ""), n.get("plain", ""),
             n.get("math", ""), n.get("how", ""), n.get("formula", "")]
    for bk in n.get("books", []):
        parts.append(book_title(bk.get("id", "")))
    return attr(" ".join(parts))

# ---------- hero svg ----------
def hero_svg():
    import math
    rng = 12345
    def rnd():
        nonlocal rng
        rng = (rng * 1103515245 + 12345) & 0x7fffffff
        return rng / 0x7fffffff
    left, right = [], []
    for i in range(26):
        left.append((86 + 26 * rnd(), 96 + 196 * rnd()))
        right.append((286 + 26 * rnd(), 132 + 196 * rnd()))
    parts = ['<svg viewBox="0 0 420 470" role="img" aria-label="两个分布之间的最优耦合示意图">']
    parts.append('<rect width="420" height="470" fill="#121b1e"/>')
    for x in range(0, 421, 42):
        parts.append('<line x1="%d" y1="0" x2="%d" y2="470" stroke="#243136" stroke-width="1"/>' % (x, x))
    for y in range(0, 471, 42):
        parts.append('<line x1="0" y1="%d" x2="420" y2="%d" stroke="#243136" stroke-width="1"/>' % (y, y))
    parts.append('<text x="30" y="38" fill="#7e9192" font-family="monospace" font-size="9" letter-spacing="2">OPTIMAL COUPLING / 02</text>')
    parts.append('<text x="30" y="60" fill="#d08a5a" font-family="monospace" font-size="11">μ</text>')
    parts.append('<text x="378" y="60" fill="#63b7ab" font-family="monospace" font-size="11">ν</text>')
    # curves
    for i in range(24):
        a = left[i % len(left)]
        b = right[(i * 7 + 3) % len(right)]
        mx = 210 + (i % 5 - 2) * 16
        parts.append('<path d="M%.1f %.1f C%.1f %.1f,%.1f %.1f,%.1f %.1f" fill="none" stroke="url(#cg)" stroke-width="1" opacity="%.2f"/>' %
                     (a[0], a[1], mx, a[1] - 28 + (i % 3) * 18, mx, b[1] + 26 - (i % 4) * 14, b[0], b[1], 0.18 + 0.04 * (i % 4)))
    parts.append('<defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#d08a5a"/><stop offset="1" stop-color="#63b7ab"/></linearGradient></defs>')
    for p in left:
        parts.append('<circle cx="%.1f" cy="%.1f" r="3" fill="#d08a5a"/>' % p)
    for p in right:
        parts.append('<circle cx="%.1f" cy="%.1f" r="3" fill="#63b7ab"/>' % p)
    parts.append('<line x1="30" y1="392" x2="390" y2="392" stroke="#3b4b4e" stroke-width="1"/>')
    parts.append('<text x="30" y="416" fill="#e9dfc7" font-family="monospace" font-size="10">W₂(μ,ν) = inf ∫ |x−y|² dπ</text>')
    parts.append('<text x="30" y="438" fill="#6f8284" font-family="monospace" font-size="9">MASS · COST · COUPLING</text>')
    parts.append('<text x="390" y="438" fill="#6f8284" font-family="monospace" font-size="9" text-anchor="end">12 BRANCHES</text>')
    parts.append('</svg>')
    return "\n".join(parts)

# ---------- top view ----------
def track_cards():
    out = []
    for t in meta["tracks"]:
        cls = track_class.get(t["title"].split("主线")[0], "math")
        if t["title"].startswith("人工智能"):
            cls = "ai"
        chips = "".join('<a href="#/branches/%s" data-branch-link="%s">%s</a>' % (bid, bid, by_id[bid]["num"]) for bid in t["branches"])
        out.append("""<article class="track track-%s">
<div class="track-no">%s · %s</div>
<h3>%s</h3>
<div class="ten">%s</div>
<p>%s</p>
<div class="track-brs">%s</div>
</article>""" % (cls, esc(t["no"]), esc(t["en"]), esc(t["title"]), esc(t["en"]), tex(t["text"]), chips))
    return "\n".join(out)

def howto_cards():
    return "\n".join("""<article class="how"><div class="hn">%02d</div><h3>%s</h3><p>%s</p></article>""" %
                     (i + 1, esc(h["t"]), tex(h["d"])) for i, h in enumerate(meta["howto"]))

def route_cards():
    return "\n".join("""<article class="route"><div class="rgoal">%s</div><h3>%s</h3><p>%s</p></article>""" %
                     (esc(r["goal"]), esc(r["name"]), tex(r["text"])) for r in meta["routes"])

def bcards():
    out = []
    for b in branches:
        cls = track_class.get(b["track"], "math")
        out.append("""<a class="bcard" href="#/branches/%s" data-branch-link="%s">
<div class="bnum">%s</div>
<div><h3>%s</h3><div class="ben">%s · %s</div><p>%s</p></div>
<div class="bmeta">%d 节点</div>
</a>""" % (b["id"], b["id"], b["num"], esc(b["title"]), esc(b["track"]), esc(b["subtitle"]), tex(b["intro"][:118] + "…"), len(b["nodes"])))
    return "\n".join(out)

def top_view():
    stats = "".join('<div class="stat"><b>%s</b><span>%s</span></div>' % (esc(s["n"]), esc(s["label"])) for s in meta["stats"])
    closing = "".join("<p>%s</p>" % tex(p) for p in meta["closing"])
    return """<section class="view on" id="view-top" aria-labelledby="top-title">
<div class="wrap">
  <div class="hero">
    <div class="hero-grid">
      <div class="hero-copy">
        <div class="kicker">AN ATLAS OF OPTIMAL TRANSPORT · 2026</div>
        <h1 id="top-title" tabindex="-1">最优传输<span>地图</span></h1>
        <p class="hero-sub">%s</p>
        <p class="lede">%s</p>
        <div class="stats">%s</div>
        <p class="note"><b>读法：</b>先选一条主线，再沿节点读“直觉 → 数学 → 用途 → 边界”；公式不是装饰，每个符号都对应一个假设。</p>
      </div>
      <div class="hero-plate">%s<div class="plate-cap"><span>FIG. 01 — TWO MARGINALS, ONE PLAN</span><b>W₂</b></div></div>
    </div>
  </div>
  <div class="sec-label"><b>01</b> 三条主线 / THREE TRACKS</div>
  <div class="tracks">%s</div>
  <div class="sec-label"><b>02</b> 怎么读 / HOW TO READ</div>
  <div class="howto">%s</div>
  <div class="sec-label"><b>03</b> 三条路线 / THREE ROUTES</div>
  <div class="routes">%s</div>
  <div class="sec-label"><b>04</b> 地图总览 / TWELVE BRANCHES</div>
  <div class="bcards">%s</div>
  <div class="closing">%s</div>
</div>
</section>""" % (tex(meta["subtitle"]), tex(meta["lede"]), stats, hero_svg(), track_cards(), howto_cards(), route_cards(), bcards(), closing)

# ---------- branches ----------
def node_card(b, n, idx):
    cls = track_class.get(b["track"], "math")
    bid = b["id"]
    books_html = ""
    if n.get("books"):
        items = []
        for bk in n["books"]:
            bid2 = bk.get("id", "")
            items.append('<span class="book"><span class="bt">%s</span> <span class="bp">%s</span> <button class="bid" type="button" data-book-link="%s" aria-label="查看书目 %s">%s</button></span>' %
                         (esc(book_title(bid2)), esc(bk.get("p", "")), attr(bid2), attr(book_title(bid2)), esc(bid2)))
        books_html = '<div class="books"><span class="blabel">背景书</span>%s</div>' % "".join(items)
    sim_html = ""
    if n.get("sim") and n["sim"] in sims:
        sim_html = '<button class="simtag" type="button" data-sim-link="%s" aria-label="打开仿真 %s">↗ 仿真</button>' % (attr(n["sim"]), attr(sims[n["sim"]]["title"]))
    return """<article class="node %s" id="%s" data-search="%s">
<div class="node-top"><div><h3>%s</h3><div class="alias">%s</div></div>%s</div>
<p class="plain">%s</p>
<div class="mathbox">
  <div class="lab">数学表述</div>
  <p class="math">%s</p>
  <div class="formula">%s</div>
</div>
<div class="usebox"><span class="lab inline">怎么用</span><p>%s</p></div>
%s
</article>""" % (cls, node_anchor(bid, idx), node_search(b, n), esc(n.get("name", "")), tex(n.get("alias", "")), sim_html,
                 tex(n.get("plain", "")), tex(n.get("math", "")), tex(n.get("formula", "")), tex(n.get("how", "")), books_html)

def branch_article(b):
    cls = track_class.get(b["track"], "math")
    nodes = "\n".join(node_card(b, n, i) for i, n in enumerate(b["nodes"]))
    return """<article class="branch %s" id="%s" data-track="%s" aria-labelledby="%s-title">
<header class="br-head">
  <div class="br-num">%s</div>
  <div class="br-title"><div class="br-track">%s</div><h2 id="%s-title" tabindex="-1">%s</h2><div class="sub">%s</div></div>
  <div class="br-count">%d 个知识点</div>
</header>
<p class="intro">%s</p>
<div class="nodes">%s</div>
</article>""" % (cls, b["id"], attr(b["track"]), b["id"], b["num"], esc(track_cn.get(b["track"], b["track"])),
                 b["id"], esc(b["title"]), esc(b["subtitle"]), len(b["nodes"]), tex(b["intro"]), nodes)

def branches_view():
    filters = '<button class="tf on" type="button" data-track="全部">全部</button>'
    for t in ["数学", "物理", "AI"]:
        filters += '<button class="tf" type="button" data-track="%s">%s</button>' % (attr(t), esc(track_cn.get(t, t)))
    jumps = "".join('<a class="bj" href="#/branches/%s" data-branch="%s"><b>%s</b>%s</a>' % (b["id"], b["id"], b["num"], esc(b["title"])) for b in branches)
    body = "\n".join(branch_article(b) for b in branches)
    return """<section class="view" id="view-branches" aria-labelledby="branches-title">
<div class="wrap">
  <div class="hero" style="padding-bottom:8px">
    <div class="kicker">THE MAP · 12 BRANCHES · 134 NODES</div>
    <h1 id="branches-title" tabindex="-1" style="font-size:clamp(34px,4.4vw,52px)">十二个分支，一条搬运线</h1>
    <p class="lede">数学给出语法：映射、耦合、对偶、几何、Brenier、熵正则、算法与重心。物理把 OT 写成最小动能、能量下降和因果结构。人工智能用它训练生成模型、对齐表征、追踪细胞命运。每个节点都按“直觉—数学—用途—边界”展开。</p>
  </div>
</div>
<div class="branchbar">
  <div class="branchbar-in">
    <div class="track-filter" role="group" aria-label="按主线筛选">%s</div>
    <div class="branch-jump" aria-label="跳转分支">%s</div>
  </div>
</div>
<div class="wrap">%s</div>
</section>""" % (filters, jumps, body)

# ---------- deep ----------
def essay_html(e):
    bid = e["id"]
    secs = "\n".join('<div class="esec"><h4>%s</h4>%s</div>' % (esc(s["h"]), "".join("<p>%s</p>" % tex(p) for p in s["p"])) for s in e["sections"])
    return """<article class="essay" id="e-%s" data-search="%s">
<div class="essay-head"><div class="lab">DEEP READ · %s</div><h3>%s</h3></div>
<p class="essay-lede">%s</p>
<div class="essay-body">%s</div>
<p class="essay-close">%s</p>
<div class="essay-nav"><a href="#/branches/%s" data-branch-link="%s">回到分支 %s ↗</a><a href="#/sims">打开仿真 ↗</a><a href="#/quiz">做自测 ↗</a></div>
</article>""" % (bid, attr(e["title"] + " " + e["lede"] + " " + " ".join(p for s in e["sections"] for p in s["p"])), esc(bid.upper()),
                 esc(e["title"]), tex(e["lede"]), secs, tex(e["closing"]), bid, bid, esc(by_id[bid]["title"]))

def deep_view():
    idx = "".join('<a class="eidx" href="#/deep/%s" data-deep-link="%s"><b>%s</b>%s</a>' % (e["id"], e["id"], esc(e["id"].upper()), esc(e["title"])) for e in essays.values())
    body = "\n".join(essay_html(e) for e in essays.values())
    return """<section class="view" id="view-deep" aria-labelledby="deep-title">
<div class="wrap">
  <div class="hero" style="padding-bottom:12px">
    <div class="kicker">TWELVE DEEP READS</div>
    <h1 id="deep-title" tabindex="-1" style="font-size:clamp(34px,4.4vw,52px)">把公式放回故事里</h1>
    <p class="lede">十二篇深读，每篇对应一个分支。它们不复述节点，而是把历史、动机、关键定理和边界串成一条叙事：蒙日为什么被映射卡住，康托洛维奇怎样让步，Brenier 为什么是凸的，Sinkhorn 为什么能进深度学习。</p>
  </div>
  <div class="essay-index">%s</div>
  %s
</div>
</section>""" % (idx, body)

# ---------- sims ----------
def sim_html(s, i):
    return """<article class="sim" id="sim-%s" data-sim="%s" data-search="%s">
<header class="sim-head"><span class="sim-no">%02d</span><h3>%s</h3><span class="sim-tag">%s</span><span class="sim-en">%s</span></header>
<p class="sim-desc">%s</p>
<div class="sim-body">
  <div class="cvwrap"><canvas id="cv-%s" width="900" height="380" role="img" aria-label="%s"></canvas><div class="cvhint">移动端可横向滑动查看画布</div></div>
  <aside class="sim-side"><div id="ctrl-%s"></div><div class="sim-btns" id="btns-%s"></div><div class="readout" id="out-%s" role="status" aria-live="polite"></div></aside>
</div>
<div class="sim-note">%s</div>
<div class="sim-hint">%s</div>
</article>""" % (s["id"], attr(s["id"]), attr(s["title"] + " " + s["desc"] + " " + s["note"]), i + 1, esc(s["title"]),
                 esc(s["tag"]), esc(s["en"]), tex(s["desc"]), s["id"], attr(s["title"]), s["id"], s["id"], s["id"],
                 tex(s["note"]), tex(s["hint"]))

def sims_view():
    body = "\n".join(sim_html(s, i) for i, s in enumerate(sims.values()))
    return """<section class="view" id="view-sims" aria-labelledby="sims-title">
<div class="wrap">
  <div class="hero" style="padding-bottom:12px">
    <div class="kicker">SEVEN INTERACTIVE PLATES</div>
    <h1 id="sims-title" tabindex="-1" style="font-size:clamp(34px,4.4vw,52px)">拖动参数，看几何变形</h1>
    <p class="lede">七个仿真覆盖：一维分位数搬运、二维 Sinkhorn 耦合、位移插值、Wasserstein 重心、JKO 梯度流、切片 OT、Schrödinger 桥。每个画布都可以直接用滑块改参数；读数是当前状态，不是预设动画。</p>
  </div>
  <div class="sims-grid">%s</div>
</div>
</section>""" % body

# ---------- links ----------
def links_view():
    body = []
    for l in links:
        brs = "".join('<a href="#/branches/%s" data-branch-link="%s">%s %s</a>' % (bid, bid, by_id[bid]["num"], esc(by_id[bid]["title"])) for bid in l["branches"])
        body.append("""<article class="link-card" data-search="%s">
<div class="link-id">%s</div><h3>%s</h3><div class="link-en">%s</div>
<div class="link-formula">%s</div><p>%s</p><div class="link-brs">%s</div>
</article>""" % (attr(l["title"] + " " + l["text"]), esc(l["id"]), esc(l["title"]), esc(l["en"]), tex(l["formula"]), tex(l["text"]), brs))
    return """<section class="view" id="view-links" aria-labelledby="links-title">
<div class="wrap">
  <div class="hero" style="padding-bottom:12px">
    <div class="kicker">TWELVE CROSSINGS</div>
    <h1 id="links-title" tabindex="-1" style="font-size:clamp(34px,4.4vw,52px)">同一结构，不同学科</h1>
    <p class="lede">对偶、熵、几何、梯度流、耦合、凸性、流体、随机性、质量、结构、高维、边界——十二个交汇点把三条主线缝在一起。每个交汇点给出一个公式、一段解释和三个相关分支。</p>
  </div>
  <div class="links-grid">%s</div>
</div>
</section>""" % "\n".join(body)

# ---------- quiz ----------
def quiz_view():
    groups = []
    for gi, g in enumerate(quiz):
        items = []
        for qi, it in enumerate(g["items"]):
            items.append("""<div class="quiz-item"><div class="quiz-q"><span class="qno">%02d</span>%s</div>
<details><summary>看答案</summary><div class="quiz-a">%s</div></details></div>""" % (qi + 1, tex(it["q"]), tex(it["a"])))
        groups.append("""<section class="quiz-group" data-search="%s"><div class="quiz-head"><h3>%s</h3><span>%d Q</span></div>%s</section>""" %
                      (attr(g["title"] + " " + " ".join(i["q"] + " " + i["a"] for i in g["items"])), esc(g["title"]), len(g["items"]), "\n".join(items)))
    return """<section class="view" id="view-quiz" aria-labelledby="quiz-title">
<div class="wrap">
  <div class="hero" style="padding-bottom:12px">
    <div class="kicker">THIRTY-SIX QUESTIONS</div>
    <h1 id="quiz-title" tabindex="-1" style="font-size:clamp(34px,4.4vw,52px)">用问题检查假设</h1>
    <p class="lede">三十六道题按主线分组。答案折叠，先自己说一遍再展开。多数错题不是算错，而是漏掉了某个假设：绝对连续、紧性、质量守恒、成本凸性、$\\varepsilon$ 的范围。</p>
  </div>
  <div class="quiz-tools"><button id="quizRevealAll" type="button" data-open="0">显示全部答案</button><span id="quizNote">答案用 $ 包裹的公式会在页面上渲染</span></div>
  <div class="quiz-grid">%s</div>
</div>
</section>""" % "\n".join(groups)

# ---------- glossary ----------
def glossary_view():
    terms = "\n".join('<div class="gloss" data-search="%s"><dt>%s</dt><dd>%s</dd></div>' % (attr(t["dt"] + " " + t["dd"]), esc(t["dt"]), tex(t["dd"])) for t in glossary)
    return """<section class="view" id="view-glossary" aria-labelledby="gloss-title">
<div class="wrap">
  <div class="hero" style="padding-bottom:12px">
    <div class="kicker">NINETY-TWO TERMS</div>
    <h1 id="gloss-title" tabindex="-1" style="font-size:clamp(34px,4.4vw,52px)">术语小抄</h1>
    <p class="lede">九十二条术语，从“推前测度”到“量子 W1”。每条一句话，不展开证明；需要上下文时回到对应分支节点。</p>
  </div>
  <div class="gloss-tools"><input id="gq" type="search" placeholder="筛选术语…" aria-label="筛选术语"><span id="glossCount">%d 条</span></div>
  <dl class="gloss-grid">%s</dl>
</div>
</section>""" % (len(glossary), terms)

# ---------- papers ----------
def papers_view():
    tags = []
    for p in papers:
        for t in p.get("tags", []):
            if t not in tags:
                tags.append(t)
    tagbtns = '<button class="ptag on" type="button" data-tag="">全部</button>' + "".join('<button class="ptag" type="button" data-tag="%s">%s</button>' % (attr(t), esc(t)) for t in tags)
    rows = []
    for p in papers:
        link = ""
        if p.get("link"):
            link = '<a class="paper-link" href="%s" target="_blank" rel="noopener noreferrer">链接 ↗</a>' % attr(p["link"])
        else:
            link = '<span class="paper-link muted">无公开链接</span>'
        ptags = "".join('<span class="paper-tag">%s</span>' % esc(t) for t in p.get("tags", []))
        rows.append("""<article class="paper" data-tags="%s" data-search="%s">
<div class="paper-year">%s</div>
<div class="paper-main"><h3>%s</h3><div class="paper-meta">%s · %s</div><p class="paper-why">%s</p><div class="paper-tags">%s</div></div>
%s
</article>""" % (attr(" ".join(p.get("tags", []))), attr(p["title"] + " " + p["authors"] + " " + p["venue"] + " " + p["why"] + " " + " ".join(p.get("tags", []))),
                 esc(p["year"]), esc(p["title"]), esc(p["authors"]), esc(p["venue"]), tex(p["why"]), ptags, link))
    return """<section class="view" id="view-papers" aria-labelledby="papers-title">
<div class="wrap">
  <div class="hero" style="padding-bottom:12px">
    <div class="kicker">FORTY-EIGHT CORE PAPERS</div>
    <h1 id="papers-title" tabindex="-1" style="font-size:clamp(34px,4.4vw,52px)">四十八篇核心文献</h1>
    <p class="lede">从 1781 年蒙日的搬土论文，到 2020 年代的神经 OT、Schrödinger 桥和量子传输。条目按年份排列，附一句“为什么值得读”；链接只放可核验的 arXiv 或 DOI，无法确认的条目标为“无公开链接”。</p>
  </div>
  <div class="paper-tools" role="group" aria-label="按主题筛选论文">%s</div>
  <div id="paperStatus" class="note" style="display:none"></div>
  <div class="paper-list">%s</div>
</div>
</section>""" % (tagbtns, "\n".join(rows))

# ---------- books ----------
def books_view():
    colors = ["#1f5f66", "#a34f2b", "#574a7d", "#8a6a2f", "#3d6b4f", "#7d5a3a"]
    cards = []
    for i, b in enumerate(books.values()):
        tags = "".join('<span class="book-tag">%s</span>' % esc(t) for t in b.get("tags", []))
        cards.append("""<article class="book-card" id="book-%s" data-search="%s">
<div class="book-spine" style="--bc:%s"></div>
<div class="book-body"><h3>%s</h3><div class="book-author">%s</div><p class="book-note">%s</p>
<div class="book-meta">%s<span class="book-pages">%s 页</span><span class="book-id">%s</span></div></div>
</article>""" % (b["id"], attr(b["short"] + " " + b["author"] + " " + b["note"] + " " + " ".join(b.get("tags", []))),
                 colors[i % len(colors)], esc(b["short"]), esc(b["author"]), tex(b["note"]), tags, esc(b.get("pages", "")), esc(b["id"])))
    return """<section class="view" id="view-books" aria-labelledby="books-title">
<div class="wrap">
  <div class="hero" style="padding-bottom:12px">
    <div class="kicker">FOURTEEN BACKGROUND BOOKS</div>
    <h1 id="books-title" tabindex="-1" style="font-size:clamp(34px,4.4vw,52px)">背景书目</h1>
    <p class="lede">这些不是 OT 专著，而是读 OT 需要的背景：测度论、实分析、泛函、PDE、流体、统计物理、优化、量子信息。每本给出主题标签和一句用法；页码是本地书目的页数，不是阅读进度。</p>
  </div>
  <div class="book-grid">%s</div>
</div>
</section>""" % "\n".join(cards)

# ---------- shell ----------
def mobile_toc():
    links = "".join('<a class="side-link" href="#/branches/%s" data-branch-link="%s"><span class="sn">%s</span><span class="st">%s</span></a>' % (b["id"], b["id"], b["num"], esc(b["title"])) for b in branches)
    return """<button id="mobileToc" type="button" aria-controls="tocDrawer" aria-expanded="false">目录</button>
<div class="toc-mask" id="tocMask"></div>
<div class="toc-drawer" id="tocDrawer" role="dialog" aria-modal="true" aria-label="分支目录">
  <div class="toc-head"><span>分支目录</span><button id="tocClose" type="button" aria-label="关闭目录">×</button></div>
  <div class="toc-body">%s</div>
</div>""" % links

def footer():
    return """<footer><div class="foot-in">
<span><b>最优传输地图</b> · OPTIMAL TRANSPORT ATLAS</span>
<span>12 分支 / 134 节点 / 12 深读 / 7 仿真 / 36 题 / 92 术语 / 48 论文 / 14 书目</span>
<span class="sep"></span>
<span>静态单页 · KaTeX 本地渲染 · 2026-11-30</span>
<a href="https://github.com/zhangjianbang-nb/optimal-transport-atlas" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
</div></footer>"""

def shell():
    body = "\n".join([top_view(), branches_view(), deep_view(), sims_view(), links_view(), quiz_view(), glossary_view(), papers_view(), books_view()])
    tabs = [("top", "总览"), ("branches", "分支"), ("deep", "深读"), ("sims", "仿真"), ("links", "交汇"), ("quiz", "自测"), ("glossary", "术语"), ("papers", "论文"), ("books", "书目")]
    tab_html = "".join('<button class="tab%s" type="button" role="tab" aria-selected="%s" aria-controls="view-%s" data-view="%s" tabindex="%s">%s</button>' %
                       (" on" if k == "top" else "", "true" if k == "top" else "false", k, k, "0" if k == "top" else "-1", label)
                       for k, label in tabs)
    return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>最优传输地图 · Optimal Transport Atlas</title>
<meta name="description" content="最优传输（Optimal Transport）知识地图：从蒙日搬土、康托洛维奇耦合、对偶与 Wasserstein 几何，到 Brenier、Sinkhorn、JKO 梯度流、Schrödinger 桥、WGAN 与单细胞轨迹。12 分支、134 节点、7 个交互仿真。">
<meta name="author" content="张建邦">
<meta property="og:title" content="最优传输地图 · Optimal Transport Atlas">
<meta property="og:description" content="从搬土问题到生成模型，从测地线到量子耦合：12 分支、134 节点、7 个交互仿真。">
<meta property="og:type" content="website">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/katex/katex.min.css">
<link rel="stylesheet" href="src/site.css?v=%s">
</head>
<body data-view="top">
<a class="skip" href="#view-top">跳到正文</a>
<div id="boot"><b>最优传输地图</b><span>LOADING THE ATLAS</span></div>
<div class="progress" id="progress"></div>
<header class="topbar">
  <a class="brand" href="#/top"><span class="brand-mark">OT</span> 最优传输<em>地图</em></a>
  <nav class="tabs" role="tablist" aria-label="视图切换">%s</nav>
  <div class="searchbox"><input id="q" type="search" placeholder="筛选当前视图…" aria-label="筛选当前视图"><button id="searchClear" type="button" aria-label="清除筛选">×</button></div>
</header>
<main>
<div class="wrap"><div id="searchStatus" role="status" aria-live="polite"></div></div>
%s
</main>
%s
<div id="toast" role="status" aria-live="polite"></div>
%s
<script src="assets/katex/katex.min.js"></script>
<script src="assets/katex/contrib/auto-render.min.js"></script>
<script src="src/site.js?v=%s"></script>
<script src="src/sims.js?v=%s"></script>
</body>
</html>""" % (V, tab_html, body, footer(), mobile_toc(), V, V)

html_doc = shell()
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html_doc)

outline = {
    "title": meta["title"],
    "title_en": meta["title_en"],
    "generated": "2026-11-30",
    "counts": {s["label"]: s["n"] for s in meta["stats"]},
    "branches": [{"id": b["id"], "num": b["num"], "track": b["track"], "title": b["title"], "subtitle": b["subtitle"],
                  "nodes": [n["name"] for n in b["nodes"]]} for b in branches],
    "essays": [{"id": e["id"], "title": e["title"], "sections": len(e["sections"])} for e in essays.values()],
    "sims": [{"id": s["id"], "title": s["title"]} for s in sims.values()],
    "views": ["top", "branches", "deep", "sims", "links", "quiz", "glossary", "papers", "books"],
}
with open(os.path.join(ROOT, "OUTLINE.json"), "w", encoding="utf-8") as f:
    json.dump(outline, f, ensure_ascii=False, indent=2)

print("wrote", OUT, len(html_doc), "chars")
print("branches", len(branches), "nodes", sum(len(b["nodes"]) for b in branches))
print("essays", len(essays), "sims", len(sims), "quiz", sum(len(g["items"]) for g in quiz), "gloss", len(glossary), "papers", len(papers), "books", len(books))
