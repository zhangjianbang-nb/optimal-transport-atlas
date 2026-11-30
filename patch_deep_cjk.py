#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Top up five deep essays so each has at least 1,000 CJK characters."""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(ROOT, "data", "deep.json")
doc = json.load(open(path, encoding="utf-8"))

add = {
    "b05": (4, "工程上还要注意工具的选择：POT 适合教学和小规模精确对照，OTT-JAX 适合 GPU 上的批量可微计算，GeomLoss 把 Sinkhorn 散度封装成损失函数，KeOps 则用符号矩阵避免显式存储。它们共享同一个数学对象，但内存布局、数值稳定策略和自动微分路径不同。把同一个 $\\varepsilon$ 搬到另一个库，结果可能差一个数量级，所以复现实验时要同时记录库名、版本和 $\\varepsilon$ 的相对尺度。"),
    "b08": (4, "JKO 的数值代价也值得说清楚：每一步都要解一个 OT 问题，外层还有时间步循环。直接用 Sinkhorn 嵌套会让误差累积，用半离散或粒子近似则要处理质量守恒。实际做法通常是把 JKO 当作理论骨架，再用粒子法、Langevin 或梯度流的小步长近似来实现。理解“每一步都在离上一步最近的地方降低能量”，比追求一个精确的隐式解更重要。"),
    "b09": (4, "因果 OT 的争议主要在“因果结构如何进入成本”。有的定义把传输限制在光锥内，有的用洛伦兹距离作为成本，还有的把因果序写成偏序约束。不同定义给出不同的测地线和曲率，也会影响与 Einstein 方程的对应。读这类文献时，先看作者用的是哪一种因果结构，再看定理的假设是否包含时间定向和全局双曲性。"),
    "b10": (4, "量子 Sinkhorn 也有了自己的算法线：把矩阵缩放换成完全正映射的迭代，用量子相对熵做正则，用保迹约束替代边缘约束。小规模数值实验能跑通，但收敛速度和 $\\varepsilon$ 依赖仍缺少统一理论。量子 OT 目前更像一个“结构丰富但公理未定”的领域，适合做研究，不适合直接当工程工具。"),
    "b11": (4, "评估时还要区分“距离值”和“感知质量”。FID 用特征分布的 Fréchet 距离，计算便宜但对特征提取器敏感；OT 距离更细，却受样本量、$\\varepsilon$ 和维度诅咒影响。一个常见的错误是拿不同 $\\varepsilon$ 的 Sinkhorn 距离直接比较模型，或者把 $W_2$ 与 $W_2^2$ 混在一起。报告生成模型指标时，最好同时给出样本数、特征器和距离的定义。"),
}

for e in doc["essays"]:
    if e["id"] in add:
        idx, para = add[e["id"]]
        e["sections"][idx]["p"].append(para)

json.dump(doc, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def cjk(s):
    return len(re.findall(r"[\u4e00-\u9fff]", s))
for e in doc["essays"]:
    body = e["lede"] + "".join(p for s in e["sections"] for p in s["p"]) + e["closing"]
    print(e["id"], cjk(body))
