# -*- coding: utf-8 -*-
"""
基于 Flink 的电子游戏数据处理与分析 —— 结果可视化
====================================================
读取 output/ 下的统计结果 CSV，使用 matplotlib 绘制 8 大类分析图表：
  1. 各平台市场份额（柱状图）
  2. 出版商销售额 Top50（横向柱状图）
  3. 各类型游戏数量（环形图）+ 平均销售额（柱状图）
  4. 每年游戏数量与总销售额趋势（双轴折线图）
  5. 每年主流游戏类型演化（气泡图）
  6. 全球 Top10 分地区堆叠条形图；三地区 Top10 类型分布散点图
  7. 各地区总销售额占比（饼图）
  8. 年度冠军游戏词云

输入：../output/*.csv
输出：../charts/*.png
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from wordcloud import WordCloud

# ---------- 全局样式 ----------
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
ZH = FontProperties(fname=FONT_PATH)
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.dpi"] = 150
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.color"] = "#e8e8e8"
plt.rcParams["grid.linewidth"] = 0.8

PALETTE = ["#2E5EAA", "#4E8FD9", "#21A6A6", "#F5A623", "#E8636B",
           "#7E6BC4", "#6BBF59", "#F28CBF", "#8D99AE", "#FFB703",
           "#3A86FF", "#06D6A0"]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "..", "output")
CHART_DIR = os.path.join(BASE_DIR, "..", "charts")
os.makedirs(CHART_DIR, exist_ok=True)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CHART_DIR, name), bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("已生成：", name)


def read(name):
    return pd.read_csv(os.path.join(OUT_DIR, name))


# ---------- 1. 平台市场份额 ----------
def chart_platform():
    df = read("PlatformSum.csv")
    total = df["GlobalSales"].sum()
    df["Share"] = df["GlobalSales"] / total * 100
    top = df.head(12).iloc[::-1]  # 横向条形，降序置顶

    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.barh(top["Platform"], top["Share"], color="#2E5EAA",
                   edgecolor="white")
    for b, v, c in zip(bars, top["Share"], top["GlobalSales"]):
        ax.text(b.get_width() + 0.15, b.get_y() + b.get_height() / 2,
                f"{v:.1f}%  ({c:.1f}M)", va="center", fontsize=8,
                fontproperties=ZH)
    ax.set_xlabel("全球销售额市场份额（%）", fontproperties=ZH)
    ax.set_title("图1  各游戏平台全球销售额市场份额 Top12", fontproperties=ZH,
                 fontsize=13, fontweight="bold")
    ax.grid(axis="y", visible=False)
    save(fig, "01_platform_share.png")


# ---------- 2. 出版商 Top50 ----------
def chart_publisher():
    df = read("PublisherSum.csv").head(50).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 11))
    colors = plt.cm.Blues(np.linspace(0.45, 0.9, len(df)))
    ax.barh(df["Publisher"], df["GlobalSales"], color=colors, edgecolor="white")
    ax.set_xlabel("全球销售额（百万份）", fontproperties=ZH)
    ax.set_title("图2  销售额排名前 50 的游戏出版商", fontproperties=ZH,
                 fontsize=13, fontweight="bold")
    ax.tick_params(axis="y", labelsize=7)
    ax.grid(axis="y", visible=False)
    save(fig, "02_publisher_top50.png")


# ---------- 3. 类型数量环形图 ----------
def chart_genre_donut():
    df = read("GenreAvg.csv").sort_values("GameCount", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 7))
    wedges, _ = ax.pie(df["GameCount"], colors=PALETTE, startangle=90,
                       wedgeprops=dict(width=0.42, edgecolor="white"))
    total = df["GameCount"].sum()
    legend = [f"{g}  {c} ({c / total * 100:.1f}%)"
              for g, c in zip(df["Genre"], df["GameCount"])]
    ax.legend(wedges, legend, loc="center left", bbox_to_anchor=(0.95, 0.5),
              prop=ZH, fontsize=8)
    ax.set_title("图3  各游戏类型数量占比（环形图）", fontproperties=ZH,
                 fontsize=13, fontweight="bold")
    ax.grid(False)
    save(fig, "03_genre_count_donut.png")


# ---------- 4. 类型平均销售额 ----------
def chart_genre_avg():
    df = read("GenreAvg.csv").iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.barh(df["Genre"], df["AvgSales"], color="#21A6A6",
                   edgecolor="white")
    for b, v in zip(bars, df["AvgSales"]):
        ax.text(b.get_width() + 0.01, b.get_y() + b.get_height() / 2,
                f"{v:.3f}", va="center", fontsize=8, fontproperties=ZH)
    ax.set_xlabel("平均全球销售额（百万份/款）", fontproperties=ZH)
    ax.set_title("图4  各游戏类型平均销售额对比", fontproperties=ZH,
                 fontsize=13, fontweight="bold")
    ax.grid(axis="y", visible=False)
    save(fig, "04_genre_avg_bar.png")


# ---------- 5. 年度数量与销售额趋势 ----------
def chart_year_trend():
    df = read("YearSum.csv")
    fig, ax1 = plt.subplots(figsize=(11, 6))
    ax1.plot(df["Year"], df["GameCount"], color="#2E5EAA", marker="o",
             ms=3, lw=1.8, label="游戏数量")
    ax1.set_xlabel("发行年份", fontproperties=ZH)
    ax1.set_ylabel("游戏数量（款）", color="#2E5EAA", fontproperties=ZH)
    ax1.tick_params(axis="y", labelcolor="#2E5EAA")

    ax2 = ax1.twinx()
    ax2.plot(df["Year"], df["GlobalSales"], color="#F5A623", marker="s",
             ms=3, lw=1.8, label="总销售额")
    ax2.set_ylabel("总销售额（百万份）", color="#F5A623", fontproperties=ZH)
    ax2.tick_params(axis="y", labelcolor="#F5A623")
    ax2.grid(False)

    lines = ax1.get_lines() + ax2.get_lines()
    ax1.legend(lines, [l.get_label() for l in lines], prop=ZH, loc="upper left")
    ax1.set_title("图5  1980—2020 年游戏数量与总销售额发展趋势",
                  fontproperties=ZH, fontsize=13, fontweight="bold")
    save(fig, "05_year_trend_line.png")


# ---------- 6. 年度主流类型气泡图 ----------
def chart_genre_bubble():
    df = read("yearlyGameGenre.csv")
    genres = sorted(df["Genre"].unique())
    cmap = dict(zip(genres, PALETTE[:len(genres)]))
    fig, ax = plt.subplots(figsize=(11, 6.5))
    for g in genres:
        sub = df[df["Genre"] == g]
        ax.scatter(sub["Year"], sub["Genre"], s=sub["Count"] * 6,
                   color=cmap[g], alpha=0.75, edgecolor="white", label=g)
    ax.set_xlabel("年份", fontproperties=ZH)
    ax.set_ylabel("主流游戏类型", fontproperties=ZH)
    ax.set_title("图6  各年度数量最多的游戏类型演化（气泡大小=游戏数量）",
                 fontproperties=ZH, fontsize=13, fontweight="bold")
    ax.legend(prop=ZH, fontsize=7, ncol=2, loc="upper right")
    ax.grid(axis="x")
    save(fig, "06_yearly_genre_bubble.png")


# ---------- 7. 全球 Top10 堆叠条形图 ----------
def chart_global_stack():
    df = read("TopGlobal.csv")
    labels = [f"{n}\n({g})" for n, g in zip(df["Name"], df["Genre"])]
    na = df["NA_Sales"].values
    eu = df["EU_Sales"].values
    jp = df["JP_Sales"].values
    ot = df["Other_Sales"].values

    fig, ax = plt.subplots(figsize=(11, 6.5))
    y = np.arange(len(df))
    ax.barh(y, na, color="#2E5EAA", label="北美 NA", edgecolor="white")
    ax.barh(y, eu, left=na, color="#4E8FD9", label="欧洲 EU", edgecolor="white")
    ax.barh(y, jp, left=na + eu, color="#F5A623", label="日本 JP",
            edgecolor="white")
    ax.barh(y, ot, left=na + eu + jp, color="#8D99AE", label="其他 Other",
            edgecolor="white")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8, fontproperties=ZH)
    ax.invert_yaxis()
    ax.set_xlabel("销售额（百万份）", fontproperties=ZH)
    ax.set_title("图7  全球销量 Top10 游戏分地区销售额堆叠对比",
                 fontproperties=ZH, fontsize=13, fontweight="bold")
    ax.legend(prop=ZH, ncol=4, loc="lower right")
    ax.grid(axis="y", visible=False)
    save(fig, "07_global_top10_stack.png")


# ---------- 8. 三地区 Top10 类型分布散点图 ----------
def chart_region_scatter():
    na = read("TopNA.csv").assign(Region="北美")
    eu = read("TopEU.csv").assign(Region="欧洲")
    jp = read("TopJP.csv").assign(Region="日本")
    df = pd.concat([na, eu, jp], ignore_index=True)

    genres = sorted(df["Genre"].unique())
    gx = {g: i for i, g in enumerate(genres)}
    df["gx"] = df["Genre"].map(gx)
    rmap = {"北美": "#2E5EAA", "欧洲": "#21A6A6", "日本": "#E8636B"}

    fig, ax = plt.subplots(figsize=(11, 6.5))
    rng = np.random.default_rng(42)
    for region, sub in df.groupby("Region"):
        jitter = rng.uniform(-0.12, 0.12, len(sub))
        ax.scatter(sub["gx"] + jitter, sub["Sales"], s=90,
                   color=rmap[region], alpha=0.8, edgecolor="white",
                   label=region)
    ax.set_xticks(list(gx.values()))
    ax.set_xticklabels(genres, rotation=30, ha="right", fontproperties=ZH)
    ax.set_ylabel("该地区销售额（百万份）", fontproperties=ZH)
    ax.set_title("图8  北美 / 欧洲 / 日本 Top10 游戏的类型分布与销售额",
                 fontproperties=ZH, fontsize=13, fontweight="bold")
    ax.legend(prop=ZH)
    save(fig, "08_region_top10_scatter.png")


# ---------- 9. 地区总销量饼图 ----------
def chart_region_pie():
    df = read("RegionSum.csv")
    fig, ax = plt.subplots(figsize=(8, 7))
    labels = ["北美 NA", "欧洲 EU", "日本 JP", "其他地区 Other"]
    wedges, texts, autotexts = ax.pie(
        df["Sales"], labels=labels, autopct="%1.1f%%",
        colors=["#2E5EAA", "#4E8FD9", "#F5A623", "#8D99AE"],
        startangle=90, textprops={"fontproperties": ZH, "fontsize": 10},
        wedgeprops=dict(edgecolor="white", linewidth=1.5))
    ax.set_title("图9  全球各地区总销售额占比", fontproperties=ZH,
                 fontsize=13, fontweight="bold")
    ax.grid(False)
    save(fig, "09_region_pie.png")


# ---------- 10. 年度冠军游戏词云 ----------
def chart_wordcloud():
    df = read("yearlyGame.csv")
    freq = {}
    for _, r in df.iterrows():
        # 名称按空格拆分，保留词汇；销量作为权重
        for word in str(r["Name"]).replace("/", " ").split():
            w = word.strip()
            if len(w) > 1:
                freq[w] = freq.get(w, 0) + float(r["Global_Sales"])
    wc = WordCloud(width=1200, height=600, background_color="white",
                   colormap="tab20", max_words=120, prefer_horizontal=0.9)
    wc.generate_from_frequencies(freq)
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    ax.set_title("图10  历年年度销量冠军游戏名称词云", fontproperties=ZH,
                 fontsize=13, fontweight="bold")
    save(fig, "10_champion_wordcloud.png")


if __name__ == "__main__":
    chart_platform()
    chart_publisher()
    chart_genre_donut()
    chart_genre_avg()
    chart_year_trend()
    chart_genre_bubble()
    chart_global_stack()
    chart_region_scatter()
    chart_region_pie()
    chart_wordcloud()
    print("\n全部图表已输出至：", os.path.abspath(CHART_DIR))
