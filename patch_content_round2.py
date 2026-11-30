#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round-2 content fixes from the independent math/AI review."""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))

def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)

def save(p, obj):
    with open(os.path.join(ROOT, p), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")

def patch_node(path, name, field, old, new):
    d = load(path)
    hit = False
    for n in d["nodes"]:
        if n["name"] == name:
            assert old in n[field], (path, name, field, "OLD NOT FOUND")
            n[field] = n[field].replace(old, new)
            hit = True
    assert hit, (path, name, "NODE NOT FOUND")
    save(path, d)

# D7: c=|x-y|^2/2 potentials
patch_node("data/b01.json", "成本函数与 p 次代价", "math",
    "$c=|x-y|^2/2$ 时对偶势是凸函数。",
    "$c=|x-y|^2/2$ 时，最优势可写成 $\\varphi(x)=|x|^2/2-u(x)$，其中 $u$ 凸（Brenier 势）；$\\varphi$ 本身是 $c$-凸的。")

# D2: entropic dual plan
patch_node("data/b02.json", "对偶的数值求解", "formula",
    "\\pi_{ij}^{(t)}=a_i b_j e^{(u_i+v_j-c_{ij})/\\varepsilon}",
    "\\pi_{ij}^{(t)}=e^{(u_i+v_j-c_{ij})/\\varepsilon}")

# D3: remove false coarea/slicing identity
patch_node("data/b03.json", "W_1 与有界 Lipschitz 对偶", "math",
    "在 $\\mathbb R^d$ 上还可写成 $\\int_0^\\infty W_1(\\mu_t,\\nu_t)\\,\\mathrm{d}t$ 的切片形式。",
    "对一维分布，$W_1(\\mu,\\nu)=\\int|F_\\mu-F_\\nu|\\,\\mathrm{d}x$；高维可用切片 $W_1$ 给出下界。")

# D11: Brenier hypotheses and c-convexity
patch_node("data/b03.json", "W_2 与二次成本", "math",
    "当 $\\mu$ 绝对连续时，Brenier 定理给出最优映射 $T=\\nabla u$，$u$ 凸；",
    "当 $\\mu$ 绝对连续且 $\\mu,\\nu$ 有有限二阶矩时，Brenier 定理给出最优映射 $T=\\nabla u$，其中 $u$ 凸且 $|x|^2/2-u$ 凸；")

# D4: non-quadratic c-gradient exponent
patch_node("data/b04.json", "非二次成本", "math",
    "对 $c=|x-y|^p$，$T(x)=x-|\\nabla\\varphi|^{1/(p-1)}\\nabla\\varphi$ 的形式；",
    "对 $c=|x-y|^p$，在可逆条件下 $T(x)=x-|\\nabla\\varphi|^{(2-p)/(p-1)}\\nabla\\varphi$（常数因子可吸收）；")

# D9: MTW needs xi perpendicular eta
patch_node("data/b04.json", "Ma–Trudinger–Wang 条件", "math",
    "张量 $(c_{ij,kl}-c_{ij,r}c^{rs}c_{s,kl})$ 在适当方向上非负。",
    "张量 $(c_{ij,kl}-c_{ij,r}c^{rs}c_{s,kl})$ 对所有满足 $\\xi\\perp\\eta$ 的方向非负。")
patch_node("data/b04.json", "Ma–Trudinger–Wang 条件", "formula",
    "\\bigr)\\xi^i\\xi^j\\eta^k\\eta^l\\ge0$$",
    "\\bigr)\\xi^i\\xi^j\\eta^k\\eta^l\\ge0,\\qquad \\xi\\perp\\eta$$")

# D8: Hilbert-metric contraction factor
patch_node("data/b05.json", "收敛性与 ε 依赖", "math",
    "压缩因子约为 $\\kappa(K)^{-1}$；",
    "压缩因子为 $\\lambda(K)<1$（与 $K$ 的非平衡程度有关）；")
patch_node("data/b05.json", "收敛性与 ε 依赖", "formula",
    "\\le\\kappa(K)^{-1}\\|a^{(t)}-a^\\star\\|_H",
    "\\le\\lambda(K)\\|a^{(t)}-a^\\star\\|_H")

# D5: Sinkhorn divergence positivity needs a conditionally positive kernel
patch_node("data/b05.json", "Sinkhorn 散度", "math",
    "对 $\\varepsilon>0$，$S_\\varepsilon\\ge0$，且 $S_\\varepsilon(\\mu,\\nu)=0\\iff\\mu=\\nu$；当 $\\varepsilon\\to0$ 时收敛到 OT。",
    "当 $c$ 为条件正定核（如 $|x-y|^2$）时，$S_\\varepsilon\\ge0$ 且 $S_\\varepsilon(\\mu,\\nu)=0\\iff\\mu=\\nu$；一般成本下 $S_\\varepsilon$ 不一定非负。当 $\\varepsilon\\to0$ 时收敛到 OT。")

# D1: stochastic OT gradient is a risk over empirical measures, not over the feasible set
patch_node("data/b06.json", "随机与在线 OT", "formula",
    "\\nabla_\\theta\\,\\mathbb E_{\\pi\\sim\\Pi(\\hat\\mu,\\hat\\nu)}\\left[\\int c\\,\\mathrm{d}\\pi\\right]\\approx\\frac1B\\sum_{b=1}^B\\nabla_\\theta\\,\\mathrm{OT}(\\hat\\mu_b,\\hat\\nu_b)",
    "\\nabla_\\theta\\,\\mathbb E_{(\\hat\\mu,\\hat\\nu)\\sim\\mathcal D_n}\\left[\\inf_{\\pi\\in\\Pi(\\hat\\mu,\\hat\\nu)}\\int c_\\theta\\,\\mathrm{d}\\pi\\right]\\approx\\frac1B\\sum_{b=1}^B\\nabla_\\theta\\,\\mathrm{OT}_\\theta(\\hat\\mu_b,\\hat\\nu_b)")

# D10: c-transform is idempotent after two steps; it does not "iterate to converge"
patch_node("data/b02.json", "c-变换", "how",
    "c-变换是证明对偶可达、构造最优势的核心工具；",
    "对任意 $\\varphi$，取 $\\psi=\\varphi^c$、$\\tilde\\varphi=\\psi^c$，则 $(\\tilde\\varphi,\\psi)$ 是 $c$-凸对且 $\\tilde\\varphi\\ge\\varphi$；再做一次不变（$\\varphi^{ccc}=\\varphi^c$）。两步即稳定，这是对偶可达的构造；")

# D7b: dual potential convexity wording
patch_node("data/b02.json", "对偶的凸分析解释", "how",
    "凸分析解释了对偶势为什么是凸的、为什么最优映射是梯度；",
    "凸分析解释了 Brenier 势为什么是凸的、为什么最优映射是梯度；")

# D12: unify entropy convention (Boltzmann entropy, LSV)
g = load("data/glossary.json")
for t in g["terms"]:
    if t.get("dt") == "熵（Entropy）":
        t["dd"] = "$\\int\\rho\\log\\rho$（Boltzmann 熵，LSV 约定；信息论香农熵为 $-\\int\\rho\\log\\rho$）。"
    if t.get("dt") == "$W_\\infty$":
        t["dd"] = "$W_\\infty=\\inf_{\\pi\\in\\Pi}\\mathrm{ess\\,sup}_{(x,y)\\sim\\pi}|x-y|$；紧支撑上等于 $\\lim_{p\\to\\infty}W_p$，用于形状匹配与极小极大问题。"
save("data/glossary.json", g)

# deep essays: correct the same c-transform claim
d = load("data/deep.json")
for e in d["essays"]:
    for s in e["sections"]:
        for i, p in enumerate(s["p"]):
            if "反复做 c-变换，会收敛到最优势" in p:
                s["p"][i] = p.replace(
                    "反复做 c-变换，会收敛到最优势",
                    "对任意 $\\varphi$，取 $\\psi=\\varphi^c$、$\\tilde\\varphi=\\psi^c$，则 $(\\tilde\\varphi,\\psi)$ 是 $c$-凸对；再做一次 c-变换不变（$\\varphi^{ccc}=\\varphi^c$），两步即稳定")
                s["p"][i] = s["p"][i].replace(
                    "反复做 c-变换，会收敛到最优势；这就是对偶可达的构造性证明",
                    "对任意 $\\varphi$，取 $\\psi=\\varphi^c$、$\\tilde\\varphi=\\psi^c$，则 $(\\tilde\\varphi,\\psi)$ 是 $c$-凸对且 $\\tilde\\varphi\\ge\\varphi$；再做一次 c-变换不变（$\\varphi^{ccc}=\\varphi^c$），两步即稳定。这就是对偶可达的构造性证明")
save("data/deep.json", d)

print("round-2 content patches applied")
