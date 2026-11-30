# 最优传输地图 · Optimal Transport Atlas

> 从搬土问题到生成模型，从测地线到量子耦合。

一个把**最优传输（Optimal Transport, OT）**的数学、物理与人工智能三条脉络放在同一张地图上的交互式教学站。单页静态站点，无后端、无构建依赖，`index.html` 直接打开即可阅读。

**在线访问：** https://zhangjianbang-nb.github.io/optimal-transport-atlas/

## 内容规模

| 项目 | 数量 |
| --- | --- |
| 知识分支 | 12（数学 7 / 物理 3 / AI 2） |
| 知识点 | 134 |
| 深读长文 | 12 篇（每篇 ≥ 1,000 汉字） |
| 交互仿真 | 7 个（Canvas 2D，可调参数） |
| 自测题 | 36（6 组 × 6 题） |
| 术语表 | 92 条 |
| 核心论文 | 48 篇（逐条核验 arXiv / DOI） |
| 背景书目 | 14 本 |

## 三条主线

- **数学（b01–b07）**：Monge 与 Kantorovich、对偶与 c-变换、Wasserstein 空间与测地线、Brenier 定理与 Monge–Ampère、熵正则与 Sinkhorn、计算算法（LP / 网络单纯形 / 拍卖 / 神经 OT）、位移插值 / 重心 / 形状。
- **物理（b08–b10）**：Wasserstein 梯度流与 JKO、Fokker–Planck 与统计物理、流体与相对论中的 OT、Schrödinger 桥与量子 OT。
- **人工智能（b11–b12）**：WGAN / WAE / Sinkhorn 生成模型、表示学习与域适应、单细胞轨迹（Waddington-OT / TrajectoryNet）、Gromov–Wasserstein、图与多边缘 OT 等前沿扩展。

## 交互仿真

`ot1d` 一维分位数搬运 · `sinkhorn2d` Sinkhorn 迭代与传输计划 · `interp` 位移插值 · `bary` Wasserstein 重心 · `jko` JKO 梯度流 · `sliced` 切片 OT · `bridge` Schrödinger 桥扩散。

## 目录结构

```
data/           12 个分支、深读、仿真、题库、术语、论文、书目（JSON）
src/            site.css / site.js / sims.js
assets/         本地 KaTeX 与 favicon
build_site.py   数据驱动的单页构建器
verify_all.py   静态校验（计数、引用、公式定界符、字数、DOM 结构等）
tools/          CDP 截图与 GitHub 探测脚本
index.html      构建产物（单文件站点）
OUTLINE.json    大纲索引
```

## 本地构建与校验

```bash
python3 -I build_site.py     # 重新生成 index.html 与 OUTLINE.json
python3 -I verify_all.py     # 运行静态校验
python3 -m http.server 8131  # 本地预览 http://127.0.0.1:8131
```

## 引用与勘误

论文条目附 arXiv / DOI 链接；书目给出作者、出版社与页数。若发现事实、公式或链接错误，欢迎开 Issue 指正。

## 许可

文字与图表采用 CC BY 4.0；代码采用 MIT。
