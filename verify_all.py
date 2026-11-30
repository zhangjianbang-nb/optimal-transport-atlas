#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static acceptance checks for the Optimal Transport Atlas."""
import json, os, re, glob, sys, html

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
errors, warns, checks = [], [], []

def ok(cond, msg):
    checks.append(msg)
    if not cond:
        errors.append(msg)

def load(n):
    with open(os.path.join(DATA, n), encoding="utf-8") as f:
        return json.load(f)

meta = load("meta.json")
branches = [load("b%02d.json" % i) for i in range(1, 13)]
books = {b["id"]: b for b in load("books.json")["books"]}
essays = load("deep.json")["essays"]
sims = {s["id"]: s for s in load("sims.json")["sims"]}
links = load("links.json")["links"]
quiz = load("quiz.json")["groups"]
gloss = load("glossary.json")["terms"]
papers = load("papers.json")["papers"]

nodes = [n for b in branches for n in b["nodes"]]
ok(len(branches) == 12, "12 branches")
ok(len(nodes) == 134, "134 nodes")
ok(len(essays) == 12, "12 essays")
ok(len(sims) == 7, "7 simulations")
ok(len(links) == 12, "12 cross-links")
ok(sum(len(g["items"]) for g in quiz) == 36, "36 quiz questions")
ok(len(gloss) == 92, "92 glossary terms")
ok(len(papers) == 48, "48 papers")
ok(len(books) == 14, "14 books")

# stats vs actual
actual = {
    "分支": 12, "知识点": 134, "篇深读": 12, "个仿真": 7, "道自测": 36,
    "条术语": 92, "篇核心论文": 48, "本背景书目": 14,
}
for s in meta["stats"]:
    ok(int(s["n"]) == actual.get(s["label"], -1), "meta stat %s = %s" % (s["label"], s["n"]))

# references
for b in branches:
    for n in b["nodes"]:
        for bk in n.get("books", []):
            ok(bk["id"] in books, "book ref %s in %s" % (bk["id"], n["name"]))
        if n.get("sim"):
            ok(n["sim"] in sims, "sim ref %s in %s" % (n["sim"], n["name"]))
for l in links:
    for bid in l["branches"]:
        ok(bid in {b["id"] for b in branches}, "link %s branch %s" % (l["id"], bid))

# formulas balanced
def dollar_ok(s):
    t = s.replace("$$", "")
    return t.count("$") % 2 == 0

for b in branches:
    for n in b["nodes"]:
        ok(dollar_ok(n.get("math", "")), "math $ balanced: %s" % n["name"])
        ok(dollar_ok(n.get("formula", "")), "formula $ balanced: %s" % n["name"])
        ok(dollar_ok(n.get("plain", "")), "plain $ balanced: %s" % n["name"])
        ok(dollar_ok(n.get("how", "")), "how $ balanced: %s" % n["name"])
for e in essays:
    for s in e["sections"]:
        for p in s["p"]:
            ok(dollar_ok(p), "essay %s $ balanced" % e["id"])
    ok(dollar_ok(e["lede"]), "essay %s lede $ balanced" % e["id"])
for l in links:
    ok(dollar_ok(l["formula"]), "link %s formula balanced" % l["id"])
for g in quiz:
    for it in g["items"]:
        ok(dollar_ok(it["q"]), "quiz q balanced")
        ok(dollar_ok(it["a"]), "quiz a balanced")

# essay lengths
def cjk(s):
    return len(re.findall(r"[\u4e00-\u9fff]", s))
for e in essays:
    body = e["lede"] + "".join(p for s in e["sections"] for p in s["p"]) + e["closing"]
    ok(cjk(body) >= 1000, "essay %s CJK >= 1000 (%d)" % (e["id"], cjk(body)))
    ok(len(e["sections"]) >= 4, "essay %s sections >= 4" % e["id"])

# node content
for n in nodes:
    ok(len(n.get("plain", "")) >= 40, "node plain long enough: %s" % n["name"])
    ok(n.get("math") and n.get("formula") and n.get("how"), "node has math/formula/how: %s" % n["name"])

# HTML
html_path = os.path.join(ROOT, "index.html")
ok(os.path.exists(html_path), "index.html exists")
with open(html_path, encoding="utf-8") as f:
    doc = f.read()
ok(len(doc) > 300000, "index.html > 300KB (%d)" % len(doc))
for v in ["top", "branches", "deep", "sims", "links", "quiz", "glossary", "papers", "books"]:
    ok('id="view-%s"' % v in doc, "view %s present" % v)
ok(doc.count('<canvas') == 7, "7 canvases")
ok(doc.count('class="tab') >= 9, "9 tabs")
ok(doc.count('class="node ') == 134, "134 node cards")
ok(doc.count('class="essay"') == 12, "12 essay articles")
ok(doc.count('class="sim"') == 7, "7 sim articles")
ok(doc.count('class="gloss"') == 92, "92 glossary rows")
ok(doc.count('class="paper"') == 48, "48 paper rows")
ok(doc.count('class="book-card"') == 14, "14 book cards")

# duplicate ids
ids = re.findall(r'\sid="([^"]+)"', doc)
dups = sorted({i for i in ids if ids.count(i) > 1})
ok(not dups, "no duplicate ids (%s)" % ", ".join(dups[:6]))

# assets
for a in ["assets/katex/katex.min.css", "assets/katex/katex.min.js", "assets/katex/contrib/auto-render.min.js", "src/site.css", "src/site.js", "src/sims.js"]:
    ok(os.path.exists(os.path.join(ROOT, a)), "asset exists: %s" % a)

# visible CJK estimate
text = re.sub(r"<script.*?</script>", " ", doc, flags=re.S)
text = re.sub(r"<style.*?</style>", " ", text, flags=re.S)
text = re.sub(r"<[^>]+>", " ", text)
text = html.unescape(text)
c = cjk(text)
ok(c > 40000, "visible CJK > 40k (%d)" % c)

# data search attributes
ok(doc.count("data-search=") >= 134 + 12 + 7 + 92 + 48 + 14, "data-search coverage")

print("checks:", len(checks))
if warns:
    print("warnings:", len(warns))
    for w in warns[:20]: print("  -", w)
if errors:
    print("FAIL:", len(errors))
    for e in errors[:30]: print("  -", e)
    sys.exit(1)
print("ALL PASS")
print("visible CJK:", c, "chars:", len(doc))
print("essay CJK:", {e["id"]: cjk(e["lede"] + "".join(p for s in e["sections"] for p in s["p"]) + e["closing"]) for e in essays})
