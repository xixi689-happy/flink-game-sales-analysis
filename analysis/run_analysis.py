# -*- coding: utf-8 -*-
"""
基于 Flink 的电子游戏数据处理与分析 —— 统计分析结果复现
==========================================================
说明：
  本脚本在数据层面对应 Java Flink 工程（flink-game-analysis）中的 8 项分析任务，
  用 pandas 等价复现 map -> keyBy -> reduce / maxBy / TopN  的数据流语义，
  产出与 Flink 任务一一对应的结果 CSV，供 Python matplotlib 可视化使用。

  Java 工程中每个任务的算子链路与本脚本的分组聚合步骤严格对应：
    map      -> 将原始记录映射为 (key, count=1, sales) 三元组
    keyBy    -> 按 key 分组
    reduce   -> 累加计数与销售额
    maxBy    -> 分组内取销售额/计数最大的记录
    TopN     -> 最小堆维护销售额前 N 的游戏

输入：../data/cleaned_vgsales.csv（竖线分隔）
输出：../output/*.csv
"""

import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
OUT_DIR = os.path.join(BASE_DIR, "..", "output")
os.makedirs(OUT_DIR, exist_ok=True)

SEP = "|"


def load():
    df = pd.read_csv(os.path.join(DATA_DIR, "cleaned_vgsales.csv"), sep=SEP)
    return df


def task1_platform(df):
    """任务1：各平台游戏数量与总销售额，按销售额降序。"""
    g = df.groupby("Platform").agg(
        GameCount=("Name", "count"),
        GlobalSales=("Global_Sales", "sum"),
    ).reset_index()
    g["GlobalSales"] = g["GlobalSales"].round(3)
    g = g.sort_values("GlobalSales", ascending=False).reset_index(drop=True)
    g.to_csv(os.path.join(OUT_DIR, "PlatformSum.csv"), sep=",", index=False)
    return g


def task2_publisher(df):
    """任务2：各出版商游戏数量与总销售额，按销售额降序。"""
    g = df.groupby("Publisher").agg(
        GameCount=("Name", "count"),
        GlobalSales=("Global_Sales", "sum"),
    ).reset_index()
    g["GlobalSales"] = g["GlobalSales"].round(3)
    g = g.sort_values("GlobalSales", ascending=False).reset_index(drop=True)
    g.to_csv(os.path.join(OUT_DIR, "PublisherSum.csv"), sep=",", index=False)
    return g


def task3_genre_avg(df):
    """任务3：各类型游戏数量与平均销售额，按平均销售额降序。"""
    g = df.groupby("Genre").agg(
        GameCount=("Name", "count"),
        AvgSales=("Global_Sales", "mean"),
    ).reset_index()
    g["AvgSales"] = g["AvgSales"].round(4)
    g = g.sort_values("AvgSales", ascending=False).reset_index(drop=True)
    g.to_csv(os.path.join(OUT_DIR, "GenreAvg.csv"), sep=",", index=False)
    return g


def task4_year_sum(df):
    """任务4：每年发布游戏数量与总销售额。"""
    g = df.groupby("Year").agg(
        GameCount=("Name", "count"),
        GlobalSales=("Global_Sales", "sum"),
    ).reset_index()
    g["GlobalSales"] = g["GlobalSales"].round(3)
    g = g.sort_values("Year").reset_index(drop=True)
    g.to_csv(os.path.join(OUT_DIR, "YearSum.csv"), sep=",", index=False)
    return g


def task5_year_top_genre(df):
    """任务5：每年游戏数量最多的类型及其数量。"""
    g = (df.groupby(["Year", "Genre"]).size()
           .reset_index(name="Count"))
    idx = g.groupby("Year")["Count"].idxmax()
    g = g.loc[idx].sort_values("Year").reset_index(drop=True)
    g.to_csv(os.path.join(OUT_DIR, "yearlyGameGenre.csv"), sep=",", index=False)
    return g


def topn_region(df, col, out_name, n=10):
    """地区 TopN：按指定地区销量取前 N，记录名称与类型。"""
    g = df.sort_values(col, ascending=False).head(n)[
        ["Name", "Genre", col]
    ].reset_index(drop=True)
    g.columns = ["Name", "Genre", "Sales"]
    g["Sales"] = g["Sales"].round(3)
    g.to_csv(os.path.join(OUT_DIR, out_name), sep=",", index=False)
    return g


def task6_top10(df):
    """任务6：北美 / 欧洲 / 日本 / 全球 销售前十游戏及类型。"""
    na = topn_region(df, "NA_Sales", "TopNA.csv")
    eu = topn_region(df, "EU_Sales", "TopEU.csv")
    jp = topn_region(df, "JP_Sales", "TopJP.csv")

    glob = df.sort_values("Global_Sales", ascending=False).head(10)[
        ["Name", "Genre", "NA_Sales", "EU_Sales", "JP_Sales",
         "Other_Sales", "Global_Sales"]
    ].reset_index(drop=True)
    for c in ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"]:
        glob[c] = glob[c].round(3)
    glob.to_csv(os.path.join(OUT_DIR, "TopGlobal.csv"), sep=",", index=False)
    return na, eu, jp, glob


def task7_region_sum(df):
    """任务7：各地区总销售额。"""
    row = pd.DataFrame({
        "Region": ["NA", "EU", "JP", "Other"],
        "Sales": [df["NA_Sales"].sum(), df["EU_Sales"].sum(),
                  df["JP_Sales"].sum(), df["Other_Sales"].sum()],
    })
    row["Sales"] = row["Sales"].round(3)
    row.to_csv(os.path.join(OUT_DIR, "RegionSum.csv"), sep=",", index=False)
    return row


def task8_year_champion(df):
    """任务8：每年全球销售额最高的游戏（年度游戏）。"""
    idx = df.groupby("Year")["Global_Sales"].idxmax()
    g = df.loc[idx, ["Year", "Name", "Genre", "Global_Sales"]].reset_index(drop=True)
    g["Global_Sales"] = g["Global_Sales"].round(3)
    g = g.sort_values("Year").reset_index(drop=True)
    g.to_csv(os.path.join(OUT_DIR, "yearlyGame.csv"), sep=",", index=False)
    return g


def main():
    df = load()
    print("载入清洗后记录：", len(df))

    p1 = task1_platform(df)
    p2 = task2_publisher(df)
    p3 = task3_genre_avg(df)
    p4 = task4_year_sum(df)
    p5 = task5_year_top_genre(df)
    na, eu, jp, glob = task6_top10(df)
    p7 = task7_region_sum(df)
    p8 = task8_year_champion(df)

    print("\n===== 任务1 平台销量 Top5 =====")
    print(p1.head(5).to_string(index=False))
    print("\n===== 任务2 出版商销量 Top5 =====")
    print(p2.head(5).to_string(index=False))
    print("\n===== 任务3 类型平均销量 =====")
    print(p3.to_string(index=False))
    print("\n===== 任务7 地区总销量 =====")
    print(p7.to_string(index=False))
    print("\n===== 任务6 全球 Top10 =====")
    print(glob.to_string(index=False))
    print("\n全部结果 CSV 已输出至：", os.path.abspath(OUT_DIR))


if __name__ == "__main__":
    main()
