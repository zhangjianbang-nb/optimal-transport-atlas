#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Metadata, books, simulations, cross-links, papers."""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")

def write(name, obj):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print("wrote", name)

# ---------------------------------------------------------------------------
meta = {
    "title": "最优传输地图",
    "title_en": "OPTIMAL TRANSPORT ATLAS",
    "subtitle": "从搬土问题到生成模型，从测地线到量子耦合",
    "lede": "最优传输（Optimal Transport）问一个很朴素的问题：把一堆质量从一处搬到另一处，怎样最省？蒙日 1781 年把它写成映射问题，康托洛维奇 1942 年把它松成线性规划，Brenier 1991 年发现二次成本下的最优映射是凸势的梯度。此后，它长成了概率空间的几何、扩散方程的梯度流、Schrödinger 桥、量子耦合，以及 WGAN、Sinkhorn、单细胞轨迹这些 AI 工具。本站把数学、物理和人工智能三条线放在同一张地图上：先看搬运，再看几何，最后看它如何在物理和模型里出现。",
    "author": "张建邦",
    "stats": [
        {"n": "12", "label": "分支"},
        {"n": "133", "label": "知识点"},
        {"n": "12", "label": "篇深读"},
        {"n": "7", "label": "个仿真"},
        {"n": "36", "label": "道自测"},
        {"n": "84", "label": "条术语"},
        {"n": "32", "label": "篇核心论文"},
        {"n": "14", "label": "本背景书目"},
    ],
    "tracks": [
        {"no": "I", "title": "数学主线", "en": "MATHEMATICS",
         "text": "从蒙日映射到康托洛维奇耦合，从对偶与 c-变换到 Wasserstein 几何，再到 Brenier、熵正则和计算算法。这是整张地图的语法。",
         "branches": ["b01", "b02", "b03", "b04", "b05", "b06", "b07"]},
        {"no": "II", "title": "物理主线", "en": "PHYSICS",
         "text": "Benamou–Brenier 把 OT 写成最小动能；JKO 把扩散写成能量下降；爱因斯坦方程、对撞机事件和量子耦合都能找到 OT 的影子。",
         "branches": ["b08", "b09", "b10"]},
        {"no": "III", "title": "人工智能主线", "en": "ARTIFICIAL INTELLIGENCE",
         "text": "WGAN 用对偶训练判别器，WAE 和 Sinkhorn 生成模型用 OT 做分布损失，神经 OT、域适应和单细胞轨迹把 OT 推向高维数据。",
         "branches": ["b11", "b12"]},
    ],
    "howto": [
        {"t": "先看三条主线", "d": "数学线给语法，物理线给结构，AI 线给应用。不要按顺序硬啃，先选你关心的那条。"},
        {"t": "一个节点四层", "d": "每个知识点先给直觉，再给数学表述和公式，然后说怎么用、和谁相连，最后指回本机背景书。"},
        {"t": "动手改参数", "d": "七个仿真覆盖一维搬运、二维 Sinkhorn、位移插值、重心、梯度流、切片和 Schrödinger 桥；拖动滑块看几何怎么变。"},
        {"t": "最后做自测", "d": "三十六道题按主线分组，答案折叠。错题回到对应节点，通常错在某个假设被忽略了。"},
    ],
    "routes": [
        {"name": "数学路线", "goal": "从零到能读论文", "text": "b01 → b02 → b03 → b04 → b05 → b06。先掌握映射/耦合/对偶，再进入 Wasserstein 几何、Brenier 和 Sinkhorn；最后看算法复杂度。"},
        {"name": "物理路线", "goal": "理解 OT 为什么像物理", "text": "b03 → b08 → b09 → b10。先看测地线，再看 JKO 梯度流，然后进入流体、相对论和 Schrödinger 桥/量子 OT。"},
        {"name": "AI 路线", "goal": "把 OT 用进模型", "text": "b01 → b05 → b11 → b12。先懂耦合和 Sinkhorn，再看 WGAN/WAE/神经 OT，最后进入域适应、单细胞和图匹配。"},
    ],
    "closing": [
        "最优传输的迷人之处，是它同时是一个工程问题、一个几何对象和一套物理语言。你可以把它当成搬土：有仓库、有客户、有运费；也可以把它当成概率空间的尺子：两个分布之间的距离；还可以把它当成能量下降的路径：扩散、梯度流、Schrödinger 桥。",
        "这张地图不追求把每个定理都证明一遍，而是把“假设—结论—用途”摆在一起。读到公式时，先问三个问题：成本是什么？测度是什么？约束是什么？这三个问题答清楚，OT 就不会变成一堆符号。",
        "最后提醒一句：OT 不是万能距离。它怕高维、怕大 $\\varepsilon$、怕质量不守恒，也怕把类比当成定理。站内把已证明的定理、启发式类比和开放问题分开标注；读的时候，留意每个节点末尾的“边界”。",
    ],
}
write("meta.json", meta)

# ---------------------------------------------------------------------------
books = {
    "books": [
        {"id": "halmos", "short": "Halmos, Measure Theory", "author": "Paul R. Halmos", "pages": 316, "tags": ["数学基础"], "note": "GTM 18；测度、积分与概率的基础。"},
        {"id": "real", "short": "Princeton Real Analysis", "author": "—", "pages": 423, "tags": ["数学基础"], "note": "Measure Theory, Integration, and Hilbert Spaces；实分析与测度论。"},
        {"id": "conway", "short": "Conway, A Course in Functional Analysis", "author": "John B. Conway", "pages": 414, "tags": ["数学基础"], "note": "GTM 96；泛函分析、弱拓扑与凸性。"},
        {"id": "evans", "short": "Evans, Partial Differential Equations", "author": "Lawrence C. Evans", "pages": 775, "tags": ["PDE"], "note": "PDE 标准教材；Monge–Ampère、守恒律与变分法。"},
        {"id": "taylor", "short": "Taylor, Partial Differential Equations I", "author": "Michael E. Taylor", "pages": 678, "tags": ["PDE"], "note": "PDE 三卷本第一卷；线性与非线性方程。"},
        {"id": "arnold", "short": "Arnold, Mathematical Methods of Classical Mechanics", "author": "V. I. Arnold", "pages": 537, "tags": ["物理"], "note": "GTM 60；经典力学、变分原理与流体几何。"},
        {"id": "teschl", "short": "Teschl, Mathematical Methods in Quantum Mechanics", "author": "Gerald Teschl", "pages": 370, "tags": ["物理"], "note": "量子力学数学方法；Schrödinger 算子与谱理论。"},
        {"id": "petersen", "short": "Petersen, Riemannian Geometry", "author": "Peter Petersen", "pages": 413, "tags": ["几何"], "note": "GTM 171；Ricci 曲率、测地线与比较定理。"},
        {"id": "boyd", "short": "Boyd & Vandenberghe, Convex Optimization", "author": "Stephen Boyd, Lieven Vandenberghe", "pages": 714, "tags": ["优化"], "note": "凸优化、对偶与线性规划的标准参考。"},
        {"id": "kress", "short": "Kress, Numerical Analysis", "author": "Rainer Kress", "pages": 342, "tags": ["数值"], "note": "GTM 181；数值线性代数、迭代法与误差分析。"},
        {"id": "var", "short": "An Introduction to the Calculus of Variations", "author": "—", "pages": 370, "tags": ["数学基础"], "note": "变分法入门；Euler–Lagrange 与最优控制。"},
        {"id": "prob", "short": "Probability Theory", "author": "—", "pages": 633, "tags": ["概率"], "note": "概率论教材；分布、收敛与随机过程。"},
        {"id": "nielsen", "short": "Nielsen & Chuang, Quantum Computation and Quantum Information", "author": "Michael A. Nielsen, Isaac L. Chuang", "pages": 710, "tags": ["量子"], "note": "量子信息标准教材；密度矩阵、信道与纠缠。"},
        {"id": "peskin", "short": "An Introduction to Quantum Field Theory", "author": "—", "pages": 865, "tags": ["物理"], "note": "量子场论入门；路径积分与重整化。"},
    ]
}
write("books.json", books)

# ---------------------------------------------------------------------------
sims = {
    "sims": [
        {"id": "ot1d", "title": "一维最优传输", "tag": "1D", "en": "Quantile transport",
         "desc": "拖动两个分布的均值与宽度，看最优单调映射如何把分位数对齐；切换 $p$ 观察 $W_p$ 的变化。",
         "note": "一维最优映射不会交叉：$T=F_\\nu^{-1}\\circ F_\\mu$。图中箭头是分位数对齐，阴影是搬运代价。",
         "hint": "试试把两个分布完全分开，再切换 $p=1$ 与 $p=2$，看距离和映射的差别。"},
        {"id": "sinkhorn2d", "title": "二维 Sinkhorn 耦合", "tag": "2D", "en": "Entropic coupling",
         "desc": "两个点云之间的最优计划；调节熵正则 $\\varepsilon$，看耦合矩阵从模糊变尖锐，运输线段如何重排。",
         "note": "Sinkhorn 交替缩放行和列：$a\\leftarrow\\mu/(Kb)$、$b\\leftarrow\\nu/(K^\\top a)$。$\\varepsilon$ 越小，计划越接近精确 OT。",
         "hint": "把 $\\varepsilon$ 拉到很小，观察计划变稀疏；再拉大，观察质量如何分散。"},
        {"id": "interp", "title": "位移插值", "tag": "GEODESIC", "en": "Displacement interpolation",
         "desc": "两个形状之间的测地线：拖动 $t$，看每个质量点沿最优路径移动，而不是像素淡入淡出。",
         "note": "二次成本下，中间分布是 $\\mu_t=((1-t)\\mathrm{id}+tT)_\\#\\mu$；$T$ 是最优映射。",
         "hint": "对比 $t=0.5$ 的位移插值与线性密度混合：前者保持形状，后者出现重影。"},
        {"id": "bary", "title": "Wasserstein 重心", "tag": "BARYCENTER", "en": "Wasserstein barycenter",
         "desc": "三个一维分布的加权重心；拖动权重，看分位数平均如何移动重心。",
         "note": "一维重心：$F_{\\bar\\mu}^{-1}(t)=\\sum_i\\lambda_iF_{\\mu_i}^{-1}(t)$。权重和为 1。",
         "hint": "把某个权重调到 1，重心退化为对应分布；把权重平均，观察重心的位置。"},
        {"id": "jko", "title": "JKO 梯度流", "tag": "GRADIENT FLOW", "en": "JKO scheme",
         "desc": "粒子在双势阱中扩散：调节温度与时间步，看密度如何沿 Wasserstein 梯度流演化到 Gibbs 平衡。",
         "note": "JKO：$\\rho_{k+1}=\\arg\\min_\\rho\\frac{1}{2\\tau}W_2^2(\\rho,\\rho_k)+\\mathcal F(\\rho)$。温度高时熵主导，分布更宽。",
         "hint": "把温度调低，粒子会聚集到两个势阱；调高，分布变宽。"},
        {"id": "sliced", "title": "切片 Wasserstein", "tag": "SLICED", "en": "Sliced Wasserstein",
         "desc": "把二维分布投影到不同方向，在一维上算 OT；旋转方向，看切片距离如何随角度变化。",
         "note": "切片 OT：$\\mathrm{SW}_p=\\int W_p(\\Pi_\\theta\\#\\mu,\\Pi_\\theta\\#\\nu)\\,\\mathrm{d}\\theta$。每个方向都是一维分位数问题。",
         "hint": "旋转方向，观察两个投影分布何时最接近；切片距离是这些一维距离的平均。"},
        {"id": "bridge", "title": "Schrödinger 桥", "tag": "ENTROPIC BRIDGE", "en": "Schrödinger bridge",
         "desc": "带噪声的位移插值：调节 $\\varepsilon$，看路径从确定性测地线变成随机布朗桥。",
         "note": "Schrödinger 桥最小化 $\\mathrm{KL}(P\\|R)$，端点固定；静态形式是熵正则 OT，Sinkhorn 可解。",
         "hint": "把 $\\varepsilon$ 调大，路径更随机；调小，路径更接近直线测地线。"},
    ]
}
write("sims.json", sims)

# ---------------------------------------------------------------------------
links = {
    "links": [
        {"id": "L01", "title": "对偶：价格、势与判别器", "en": "Duality",
         "formula": r"$$\inf_\pi\int c\,\mathrm{d}\pi=\sup_{\varphi+\psi\le c}\int\varphi\,\mathrm{d}\mu+\int\psi\,\mathrm{d}\nu$$",
         "text": "同一个对偶，在经济学里是影子价格，在物理里是势能，在 WGAN 里是判别器。它把“搬质量”的极小化变成“找函数”的极大化，是 OT 最通用的语言。",
         "branches": ["b02", "b08", "b11"]},
        {"id": "L02", "title": "熵：正则、热力学与信息", "en": "Entropy",
         "formula": r"$$\mathrm{OT}_\varepsilon=\inf_\pi\int c\,\mathrm{d}\pi+\varepsilon\,\mathrm{KL}(\pi\|\mu\otimes\nu)$$",
         "text": "熵正则让 OT 可微；自由能里的熵让扩散发生；Schrödinger 桥用相对熵选路径。熵是连接计算、物理和信息的同一把尺。",
         "branches": ["b05", "b08", "b10"]},
        {"id": "L03", "title": "几何：测地线、曲率与形状", "en": "Geometry",
         "formula": r"$$\mu_t=((1-t)\mathrm{id}+tT)_\#\mu$$",
         "text": "最优耦合给出测地线，测地线给出位移插值和重心；曲率让熵沿测地线凸。OT 的几何不是比喻，它有度量、切空间和曲率。",
         "branches": ["b03", "b07", "b09"]},
        {"id": "L04", "title": "梯度流：JKO、扩散与采样", "en": "Gradient flows",
         "formula": r"$$\partial_t\rho=\nabla\cdot\left(\rho\nabla\frac{\delta\mathcal F}{\delta\rho}\right)$$",
         "text": "Fokker–Planck、多孔介质、聚集-扩散都是 Wasserstein 梯度流。JKO 把连续时间拆成一串最优传输问题，是“能量下降”的几何版本。",
         "branches": ["b08", "b09", "b10"]},
        {"id": "L05", "title": "耦合：联合分布与量子纠缠", "en": "Couplings",
         "formula": r"$$\Pi(\mu,\nu)=\{\pi:\pi_1=\mu,\pi_2=\nu\}$$",
         "text": "经典耦合是联合分布，量子耦合是二分密度矩阵；边缘约束从求和变成偏迹。耦合是 OT 的可行集，也是量子 OT 的起点。",
         "branches": ["b01", "b10", "b12"]},
        {"id": "L06", "title": "凸性：Brenier 势与 ICNN", "en": "Convexity",
         "formula": r"$$T=\nabla u,\qquad u\text{ 凸}$$",
         "text": "Brenier 说最优映射是凸势的梯度；ICNN 把这句话变成网络结构。凸性让 OT 有唯一解、有正则性，也让神经 OT 有可解释的参数化。",
         "branches": ["b04", "b06", "b11"]},
        {"id": "L07", "title": "多尺度：粗化与层次传输", "en": "Multiscale",
         "formula": r"$$\mu^{(0)}\to\mu^{(1)}\to\cdots\to\mu^{(L)}$$",
         "text": "大规模 OT 先在粗网格上求解，再逐层细化；切片 OT 把高维投影到一维；多尺度是计算和几何的共同策略。",
         "branches": ["b06", "b07", "b12"]},
        {"id": "L08", "title": "边界：部分与非平衡", "en": "Partial and unbalanced",
         "formula": r"$$\inf_\pi\int c\,\mathrm{d}\pi+\tau_1\mathrm{KL}(\pi_1\|\mu)+\tau_2\mathrm{KL}(\pi_2\|\nu)$$",
         "text": "现实数据质量不守恒、异常点多。部分 OT 只匹配一部分，非平衡 OT 软化边缘约束；它们让 OT 从理想数学走向真实数据。",
         "branches": ["b12", "b05", "b08"]},
        {"id": "L09", "title": "结构：Gromov–Wasserstein 与图", "en": "Structure",
         "formula": r"$$\mathrm{GW}=\min_\pi\sum|d_X(i,k)-d_Y(j,l)|^2\pi_{ij}\pi_{kl}$$",
         "text": "当两个空间没有共同坐标时，GW 比较距离结构；图匹配、分子比较和跨语言对齐都用它。结构比坐标更根本。",
         "branches": ["b12", "b04", "b11"]},
        {"id": "L10", "title": "随机性：Schrödinger 桥与扩散模型", "en": "Stochasticity",
         "formula": r"$$\inf_{P:P_0=\mu,P_1=\nu}\mathrm{KL}(P\|R)$$",
         "text": "Schrödinger 桥把 OT 从确定性搬运推广到带噪声路径；扩散生成模型用 score 采样，桥用两端约束。随机性是 OT 与生成模型的接口。",
         "branches": ["b10", "b11", "b08"]},
        {"id": "L11", "title": "量子：非交换与通道", "en": "Quantum",
         "formula": r"$$\min_{\rho^{AB}}\operatorname{Tr}(C\rho^{AB})$$",
         "text": "量子耦合、非交换 Wasserstein、量子通道：OT 的交换代数假设被拿掉后，边缘、对偶和梯度流都要重新定义。这是最前沿的分支之一。",
         "branches": ["b10", "b09", "b03"]},
        {"id": "L12", "title": "学习：从对偶到神经 OT", "en": "Learning",
         "formula": r"$$\min_G\max_{\|f\|_L\le1}\mathbb E_p[f]-\mathbb E_q[f]$$",
         "text": "WGAN 把对偶变成对抗训练；WAE 和 Sinkhorn 生成模型把 OT 变成损失；神经 OT 把 Brenier 势变成网络。学习让 OT 可扩展，也让理论面临新问题。",
         "branches": ["b11", "b05", "b06"]},
    ]
}
write("links.json", links)

# ---------------------------------------------------------------------------
papers = {
    "papers": [
        {"id": "p01", "title": "Mémoire sur la théorie des déblais et des remblais", "authors": "Gaspard Monge", "year": 1781, "venue": "Histoire de l'Académie Royale des Sciences de Paris", "link": "", "why": "最优传输的起点：把搬土写成映射优化。", "tags": ["历史"]},
        {"id": "p02", "title": "On the Translocation of Masses", "authors": "Leonid V. Kantorovich", "year": 1942, "venue": "Doklady Akademii Nauk SSSR 37；英译 Management Science 5(1), 1958", "link": "https://doi.org/10.1287/mnsc.5.1.1", "why": "用耦合与线性规划松弛蒙日问题，奠定 Kantorovich 理论。", "tags": ["历史"]},
        {"id": "p03", "title": "Polar factorization and monotone rearrangement of vector-valued functions", "authors": "Yann Brenier", "year": 1991, "venue": "Communications on Pure and Applied Mathematics 44(4), 375–417", "link": "https://doi.org/10.1002/cpa.3160440402", "why": "二次成本下最优映射是凸势梯度；极分解。", "tags": ["数学"]},
        {"id": "p04", "title": "Existence and uniqueness of monotone measure-preserving maps", "authors": "Robert J. McCann", "year": 1995, "venue": "Duke Mathematical Journal 80(2), 309–323", "link": "https://doi.org/10.1215/S0012-7094-95-08013-2", "why": "单调映射的存在唯一性与位移凸性。", "tags": ["数学"]},
        {"id": "p05", "title": "A computational fluid mechanics solution to the Monge-Kantorovich mass transfer problem", "authors": "Jean-David Benamou, Yann Brenier", "year": 2000, "venue": "Numerische Mathematik 84(3), 375–393", "link": "https://doi.org/10.1007/s002110050002", "why": "把 W2 写成最小动能流体问题（BB 公式）。", "tags": ["数学", "物理"]},
        {"id": "p06", "title": "The geometry of dissipative evolution equations: the porous medium equation", "authors": "Felix Otto", "year": 2001, "venue": "Communications in Partial Differential Equations 26(1–2), 101–174", "link": "https://doi.org/10.1081/PDE-100002243", "why": "Otto 微积分：Wasserstein 梯度流与多孔介质。", "tags": ["数学", "物理"]},
        {"id": "p07", "title": "The Variational Formulation of the Fokker–Planck Equation", "authors": "Richard Jordan, David Kinderlehrer, Felix Otto", "year": 1998, "venue": "SIAM Journal on Mathematical Analysis 29(1), 1–17", "link": "https://doi.org/10.1137/S0036141096303359", "why": "JKO 格式：扩散方程作为 Wasserstein 梯度流。", "tags": ["数学", "物理"]},
        {"id": "p08", "title": "Topics in Optimal Transportation", "authors": "Cédric Villani", "year": 2003, "venue": "AMS Graduate Studies in Mathematics 58", "link": "https://doi.org/10.1090/gsm/058", "why": "OT 的经典研究生教材；对偶、Brenier、Wasserstein 几何。", "tags": ["教材"]},
        {"id": "p09", "title": "Optimal Transport: Old and New", "authors": "Cédric Villani", "year": 2009, "venue": "Springer Grundlehren 338", "link": "https://doi.org/10.1007/978-3-540-71050-9", "why": "OT 的百科式参考；几何、曲率、应用。", "tags": ["教材"]},
        {"id": "p10", "title": "Gradient Flows in Metric Spaces and in the Space of Probability Measures", "authors": "Luigi Ambrosio, Nicola Gigli, Giuseppe Savaré", "year": 2005, "venue": "Birkhäuser", "link": "https://doi.org/10.1007/b137080", "why": "度量空间梯度流的严格理论；JKO 与 Wasserstein 分析。", "tags": ["教材"]},
        {"id": "p11", "title": "Optimal Transport for Applied Mathematicians", "authors": "Filippo Santambrogio", "year": 2015, "venue": "Birkhäuser Progress in Nonlinear Differential Equations", "link": "https://doi.org/10.1007/978-3-319-20828-2", "why": "面向应用数学的 OT；计算、PDE 与几何。", "tags": ["教材"]},
        {"id": "p12", "title": "Computational Optimal Transport", "authors": "Gabriel Peyré, Marco Cuturi", "year": 2019, "venue": "Foundations and Trends in Machine Learning 11(5–6), 355–607", "link": "https://doi.org/10.1561/2200000073", "why": "计算 OT 的标准综述；LP、Sinkhorn、多尺度、应用。", "tags": ["综述"]},
        {"id": "p13", "title": "Sinkhorn Distances: Lightspeed Computation of Optimal Transport", "authors": "Marco Cuturi", "year": 2013, "venue": "NeurIPS 26, 2292–2300", "link": "https://arxiv.org/abs/1306.0895", "why": "熵正则 + Sinkhorn，把 OT 带入大规模机器学习。", "tags": ["算法"]},
        {"id": "p14", "title": "Learning Generative Models with Sinkhorn Divergences", "authors": "Aude Genevay, Gabriel Peyré, Marco Cuturi", "year": 2018, "venue": "AISTATS 2018", "link": "https://arxiv.org/abs/1706.00292", "why": "Sinkhorn 散度作为生成模型损失。", "tags": ["AI"]},
        {"id": "p15", "title": "Interpolating between Optimal Transport and MMD using Sinkhorn Divergences", "authors": "Jean Feydy, Thibault Séjourné, François-Xavier Vialard, Shun-ichi Amari, Alain Trouvé, Gabriel Peyré", "year": 2019, "venue": "AISTATS 2019", "link": "https://arxiv.org/abs/1810.08278", "why": "Sinkhorn 散度的去偏、插值与几何性质。", "tags": ["AI", "数学"]},
        {"id": "p16", "title": "Near-linear time approximation algorithms for optimal transport via Sinkhorn iteration", "authors": "Jason Altschuler, Jonathan Weed, Philippe Rigollet", "year": 2017, "venue": "NeurIPS 30", "link": "https://arxiv.org/abs/1705.09634", "why": "Sinkhorn 的复杂度与近线性时间算法。", "tags": ["算法"]},
        {"id": "p17", "title": "Computational Optimal Transport: Complexity by Accelerated Gradient Descent Is Better Than by Sinkhorn's Algorithm", "authors": "Pavel Dvurechensky, Alexander Gasnikov, Alexey Kroshnin", "year": 2018, "venue": "ICML 2018", "link": "https://arxiv.org/abs/1802.04367", "why": "加速梯度法在复杂度上优于 Sinkhorn。", "tags": ["算法"]},
        {"id": "p18", "title": "Barycenters in the Wasserstein Space", "authors": "Martial Agueh, Guillaume Carlier", "year": 2011, "venue": "SIAM Journal on Mathematical Analysis 43(2), 904–924", "link": "https://doi.org/10.1137/100805741", "why": "Wasserstein 重心的存在唯一性与重心方程。", "tags": ["数学"]},
        {"id": "p19", "title": "Fast Computation of Wasserstein Barycenters", "authors": "Marco Cuturi, Arnaud Doucet", "year": 2014, "venue": "ICML 2014", "link": "https://arxiv.org/abs/1310.4375", "why": "固定支撑重心的快速算法。", "tags": ["算法"]},
        {"id": "p20", "title": "Gromov–Wasserstein Distances and the Metric Approach to Object Matching", "authors": "Facundo Mémoli", "year": 2011, "venue": "Foundations of Computational Mathematics 11(4), 417–487", "link": "https://doi.org/10.1007/s10208-011-9093-5", "why": "GW 距离：比较度量空间的结构。", "tags": ["数学", "AI"]},
        {"id": "p21", "title": "Gromov-Wasserstein Averaging of Kernel and Distance Matrices", "authors": "Gabriel Peyré, Marco Cuturi, Justin Solomon", "year": 2016, "venue": "ICML 2016", "link": "https://arxiv.org/abs/1602.04989", "why": "GW 平均与结构化数据的重心。", "tags": ["算法", "AI"]},
        {"id": "p22", "title": "Free boundaries in optimal transport and Monge-Ampère obstacle problems", "authors": "Luis Caffarelli, Robert McCann", "year": 2010, "venue": "Annals of Mathematics 171(2), 673–730", "link": "https://doi.org/10.4007/annals.2010.171.673", "why": "部分 OT 与自由边界。", "tags": ["数学"]},
        {"id": "p23", "title": "Multi-marginal optimal transport: Theory and applications", "authors": "Brendan Pass", "year": 2015, "venue": "ESAIM: Mathematical Modelling and Numerical Analysis 49(6), 1771–1790", "link": "https://doi.org/10.1051/m2an/2015020", "why": "多边际 OT 的理论与应用综述。", "tags": ["数学"]},
        {"id": "p24", "title": "Unbalanced optimal transport: Dynamic and Kantorovich formulations", "authors": "Lénaïc Chizat, Gabriel Peyré, Bernhard Schmitzer, François-Xavier Vialard", "year": 2018, "venue": "Journal of Functional Analysis 274(11), 3090–3123", "link": "https://doi.org/10.1016/j.jfa.2018.03.008", "why": "非平衡 OT 的动态与 Kantorovich 形式。", "tags": ["数学", "AI"]},
        {"id": "p25", "title": "Sliced and Radon Wasserstein Barycenters of Measures", "authors": "Nicolas Bonneel, Julien Rabin, Gabriel Peyré, Hanspeter Pfister", "year": 2015, "venue": "Journal of Mathematical Imaging and Vision 51(1), 22–45", "link": "https://doi.org/10.1007/s10851-014-0506-3", "why": "切片/Radon 重心与图像应用。", "tags": ["算法", "图形学"]},
        {"id": "p26", "title": "A survey of the Schrödinger problem and some of its connections with optimal transport", "authors": "Christian Léonard", "year": 2014, "venue": "Discrete and Continuous Dynamical Systems 34(4), 1533–1574", "link": "https://doi.org/10.3934/dcds.2014.34.1533", "why": "Schrödinger 问题与 OT 的系统综述。", "tags": ["数学", "物理"]},
        {"id": "p27", "title": "On the Relation Between Optimal Transport and Schrödinger Bridges: A Stochastic Control Viewpoint", "authors": "Yongxin Chen, Tryphon T. Georgiou, Michele Pavon", "year": 2016, "venue": "Journal of Optimization Theory and Applications 169(2), 671–691", "link": "https://doi.org/10.1007/s10957-015-0803-z", "why": "Schrödinger 桥与 OT 的随机控制视角。", "tags": ["数学", "控制"]},
        {"id": "p28", "title": "An Analog of the 2-Wasserstein Metric in Non-Commutative Probability Under Which the Fermionic Fokker–Planck Equation is Gradient Flow for the Entropy", "authors": "Eric A. Carlen, Jan Maas", "year": 2014, "venue": "Communications in Mathematical Physics 331(3), 887–926", "link": "https://doi.org/10.1007/s00220-014-2124-8", "why": "非交换 Wasserstein 与费米子 Fokker–Planck。", "tags": ["量子", "数学"]},
        {"id": "p29", "title": "The Quantum Wasserstein Distance of Order 1", "authors": "Giacomo De Palma, Milad Marvian, Dario Trevisan, Seth Lloyd", "year": 2021, "venue": "IEEE Transactions on Information Theory 67(10), 6627–6643", "link": "https://doi.org/10.1109/TIT.2021.3076442", "why": "一阶量子 Wasserstein 距离与多量子比特应用。", "tags": ["量子"]},
        {"id": "p30", "title": "Quantum Optimal Transport: Quantum Channels and Qubits", "authors": "Giacomo De Palma, Dario Trevisan", "year": 2023, "venue": "arXiv:2307.16268", "link": "https://arxiv.org/abs/2307.16268", "why": "量子通道作为传输计划的综述。", "tags": ["量子"]},
        {"id": "p31", "title": "Quantum Optimal Transport", "authors": "Sam Cole, Michał Eckstein, Shmuel Friedland, Karol Życzkowski", "year": 2021, "venue": "arXiv:2105.06922", "link": "https://arxiv.org/abs/2105.06922", "why": "量子 Monge–Kantorovich 与 SDP 形式。", "tags": ["量子"]},
        {"id": "p32", "title": "Wasserstein GAN", "authors": "Martin Arjovsky, Soumith Chintala, Léon Bottou", "year": 2017, "venue": "ICML 2017", "link": "https://arxiv.org/abs/1701.07875", "why": "用 Wasserstein 距离训练 GAN，解决梯度消失。", "tags": ["AI"]},
        {"id": "p33", "title": "Improved Training of Wasserstein GANs", "authors": "Ishaan Gulrajani, Faruk Ahmed, Martin Arjovsky, Vincent Dumoulin, Aaron Courville", "year": 2017, "venue": "NeurIPS 30", "link": "https://arxiv.org/abs/1704.00028", "why": "WGAN-GP：梯度惩罚替代权重裁剪。", "tags": ["AI"]},
        {"id": "p34", "title": "Wasserstein Auto-Encoders", "authors": "Ilya Tolstikhin, Olivier Bousquet, Sylvain Gelly, Bernhard Schölkopf", "year": 2018, "venue": "ICLR 2018", "link": "https://arxiv.org/abs/1711.01558", "why": "WAE：用 Wasserstein 距离匹配聚合后验与先验。", "tags": ["AI"]},
        {"id": "p35", "title": "Optimal Transport for Domain Adaptation", "authors": "Nicolas Courty, Rémi Flamary, Devis Tuia, Alain Rakotomamonjy", "year": 2017, "venue": "IEEE TPAMI 39(9), 1853–1865", "link": "https://doi.org/10.1109/TPAMI.2016.2615921", "why": "OT 用于无监督域适应。", "tags": ["AI"]},
        {"id": "p36", "title": "Learning with a Wasserstein Loss", "authors": "Charlie Frogner, Chiyuan Zhang, Hossein Mobahi, Mauricio Araya-Polo, Tomaso Poggio", "year": 2015, "venue": "NeurIPS 28", "link": "https://arxiv.org/abs/1506.05439", "why": "Wasserstein 损失用于多标签学习。", "tags": ["AI"]},
        {"id": "p37", "title": "Sinkhorn AutoEncoders", "authors": "Giorgio Patrini, Rianne van den Berg, Patrick Forré, Marcello Carioni, Samarth Bhargav, Max Welling", "year": 2019, "venue": "UAI 2019", "link": "https://arxiv.org/abs/1810.01118", "why": "用 Sinkhorn 散度匹配潜变量分布。", "tags": ["AI"]},
        {"id": "p38", "title": "Neural Optimal Transport", "authors": "Alexander Korotin, Daniil Selikhanovych, Evgeny Burnaev", "year": 2023, "venue": "ICLR 2023", "link": "https://arxiv.org/abs/2201.12220", "why": "ICNN 参数化 Brenier 势的神经 OT。", "tags": ["AI"]},
        {"id": "p39", "title": "TrajectoryNet: A Dynamic Optimal Transport Network for Modeling Cellular Dynamics", "authors": "Alexander Tong, Jessie Huang, Guy Wolf, David van Dijk, Smita Krishnaswamy", "year": 2020, "venue": "ICML 2020", "link": "https://arxiv.org/abs/2002.04461", "why": "连续时间网络 + OT 正则推断细胞轨迹。", "tags": ["AI", "生物"]},
        {"id": "p40", "title": "Optimal-Transport Analysis of Single-Cell Gene Expression Identifies Developmental Trajectories in Reprogramming", "authors": "Geoffrey R. Schiebinger, Jian Shu, Marcin Tabaka, Brian Cleary, Vidya Subramanian, Aryeh Solomon, et al.", "year": 2019, "venue": "Cell 176(4), 928–943.e22", "link": "https://doi.org/10.1016/j.cell.2019.01.006", "why": "Waddington-OT：单细胞重编程轨迹。", "tags": ["AI", "生物"]},
        {"id": "p41", "title": "Diffusion Schrödinger Bridge with Applications to Score-Based Generative Modeling", "authors": "Valentin De Bortoli, James Thornton, Jeremy Heng, Arnaud Doucet", "year": 2021, "venue": "NeurIPS 34", "link": "https://arxiv.org/abs/2106.01357", "why": "扩散 Schrödinger 桥与 score 生成模型。", "tags": ["AI", "物理"]},
        {"id": "p42", "title": "Deep Generative Learning via Schrödinger Bridge", "authors": "Gefei Wang, Yuling Jiao, Qian Xu, Yang Wang, Can Yang", "year": 2021, "venue": "ICML 2021", "link": "https://arxiv.org/abs/2106.10410", "why": "用 Schrödinger 桥做深度生成学习。", "tags": ["AI"]},
        {"id": "p43", "title": "An optimal transport formulation of the Einstein equations of general relativity", "authors": "Andrea Mondino, Stefan Suhr", "year": 2018, "venue": "arXiv:1810.13309", "link": "https://arxiv.org/abs/1810.13309", "why": "用熵沿 OT 曲线的凸性刻画爱因斯坦方程。", "tags": ["物理", "数学"]},
        {"id": "p44", "title": "The Metric Space of Collider Events", "authors": "Patrick T. Komiske, Eric M. Metodiev, Jesse Thaler", "year": 2019, "venue": "Physical Review Letters 123, 041801", "link": "https://arxiv.org/abs/1902.02346", "why": "Energy Mover's Distance：对撞机事件的 OT 度量。", "tags": ["物理"]},
        {"id": "p45", "title": "Linearized Optimal Transport for Collider Events", "authors": "Tianji Cai, Junyi Cheng, Katy Craig, Nathaniel Craig", "year": 2020, "venue": "Physical Review D 102, 116011", "link": "https://arxiv.org/abs/2008.08604", "why": "线性化 OT 用于喷注标记与事件嵌入。", "tags": ["物理", "AI"]},
        {"id": "p46", "title": "Sur la géométrie différentielle des groupes de Lie de dimension infinie et ses applications à l'hydrodynamique des fluides parfaits", "authors": "Vladimir Arnold", "year": 1966, "venue": "Annales de l'Institut Fourier 16(1), 319–361", "link": "https://doi.org/10.5802/aif.233", "why": "Euler 方程作为体积保持微分同胚群的测地线。", "tags": ["物理", "数学"]},
        {"id": "p47", "title": "Derivation of the Schrödinger Equation from Newtonian Mechanics", "authors": "Edward Nelson", "year": 1966, "venue": "Physical Review 150(4), 1079–1085", "link": "https://doi.org/10.1103/PhysRev.150.1079", "why": "随机力学与 Schrödinger 方程的联系。", "tags": ["物理"]},
        {"id": "p48", "title": "Über die Umkehrung der Naturgesetze", "authors": "Erwin Schrödinger", "year": 1931, "venue": "Sitzungsberichte der Preussischen Akademie der Wissenschaften, Physikalisch-mathematische Klasse, 144–153", "link": "", "why": "Schrödinger 桥问题的源头。", "tags": ["物理", "历史"]},
    ]
}
write("papers.json", papers)
