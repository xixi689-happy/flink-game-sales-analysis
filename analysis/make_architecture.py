# -*- coding: utf-8 -*-
"""绘制系统总体技术架构图（数据获取 -> 预处理 -> HDFS -> Flink 分析 -> 可视化）。"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import FontProperties

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
ZH = FontProperties(fname=FONT)
plt.rcParams["axes.unicode_minus"] = False

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "..", "charts", "00_architecture.png")

fig, ax = plt.subplots(figsize=(13, 5.2))
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

nodes = [
    ("数据获取", "Video Game Sales\n原始数据集\n(16,598 条记录)", "#2E5EAA"),
    ("数据预处理", "Python + pandas\n缺失值/重复值清洗\n类型转换、格式统一", "#4E8FD9"),
    ("分布式存储", "Hadoop HDFS\ncleaned_vgsales.csv\n(| 分隔符)", "#21A6A6"),
    ("Flink 分布式分析", "Flink 1.17 DataStream\n8 项统计任务\nmap/keyBy/reduce/TopN", "#F5A623"),
    ("可视化与结论", "matplotlib / wordcloud\n10 类分析图表\n市场与偏好洞察", "#7E6BC4"),
]

n = len(nodes)
box_w, box_h = 17.5, 46
gap = (100 - n * box_w) / (n + 1)
xs = [gap + i * (box_w + gap) for i in range(n)]
y = 27

for i, (title, desc, color) in enumerate(nodes):
    box = FancyBboxPatch((xs[i], y), box_w, box_h,
                         boxstyle="round,pad=0.6,rounding_size=2.5",
                         linewidth=1.2, edgecolor=color, facecolor=color,
                         alpha=0.92)
    ax.add_patch(box)
    ax.text(xs[i] + box_w / 2, y + box_h - 9, title, ha="center",
            va="center", color="white", fontsize=12.5, fontweight="bold",
            fontproperties=ZH)
    ax.text(xs[i] + box_w / 2, y + box_h / 2 - 5, desc, ha="center",
            va="center", color="white", fontsize=9.2, fontproperties=ZH,
            linespacing=1.6)
    if i < n - 1:
        arrow = FancyArrowPatch((xs[i] + box_w + 0.6, y + box_h / 2),
                                 (xs[i + 1] - 0.6, y + box_h / 2),
                                 arrowstyle="-|>", mutation_scale=18,
                                 linewidth=1.6, color="#555555")
        ax.add_patch(arrow)

ax.text(50, 90, "基于 Flink 的电子游戏数据处理与分析 —— 总体技术架构",
        ha="center", va="center", fontsize=15, fontweight="bold",
        fontproperties=ZH)
ax.text(50, 12, "全链路：数据采集  →  清洗预处理  →  HDFS 持久化  →  Flink 流式统计  →  可视化分析",
        ha="center", va="center", fontsize=10, fontproperties=ZH, color="#444444")

fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", facecolor="white", dpi=160)
print("架构图已生成：", OUT)
