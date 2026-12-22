# -*- coding: utf-8 -*-
"""
基于 Flink 的电子游戏数据处理与分析 —— 数据预处理脚本
=========================================================
流程：
  1. 读取原始 vgsales.csv（Kaggle / vgchartz 爬取，销量 > 10 万份的游戏列表）
  2. 探查数据规模、字段类型与缺失值
  3. 删除含空值的记录、删除重复记录
  4. 将 Year 字段由 float/object 转换为整数类型
  5. 以竖线 “|” 作为分隔符写出 cleaned_vgsales.csv
     （部分游戏名称中含有逗号，若仍用逗号分隔会导致字段错位）

运行环境：Python 3.8+，pandas
输入：../data/vgsales.csv
输出：../data/cleaned_vgsales.csv
"""

import os
import pandas as pd

# ---------- 路径 ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
RAW_PATH = os.path.join(DATA_DIR, "vgsales.csv")
CLEAN_PATH = os.path.join(DATA_DIR, "cleaned_vgsales.csv")


def main():
    # 1. 读取原始数据
    df = pd.read_csv(RAW_PATH)
    print("=" * 60)
    print("【1】原始数据规模：", df.shape)
    print("字段列表：", list(df.columns))
    print("\n原始字段类型：")
    print(df.dtypes)

    # 2. 缺失值探查
    print("\n【2】各字段缺失值数量：")
    print(df.isnull().sum())

    # 3. 删除重复记录
    dup_cnt = df.duplicated().sum()
    print("\n重复记录数量：", dup_cnt)
    df = df.drop_duplicates()

    # 4. 删除关键字段含空值的记录（Year、Publisher 等）
    before = len(df)
    df = df.dropna(subset=["Rank", "Name", "Platform", "Year",
                           "Genre", "Publisher", "NA_Sales", "EU_Sales",
                           "JP_Sales", "Other_Sales", "Global_Sales"])
    after = len(df)
    print(f"删除空值记录：{before - after} 条，剩余 {after} 条")

    # 5. Year 转为整数（原始为 float64，存在 .0 后缀）
    df["Year"] = df["Year"].astype(int)

    # 6. 数值字段保留合理精度
    for col in ["NA_Sales", "EU_Sales", "JP_Sales",
                "Other_Sales", "Global_Sales"]:
        df[col] = df[col].round(3)

    # 7. 按全球销量重新排序并刷新排名，保证 Rank 与销量顺序一致
    df = df.sort_values("Global_Sales", ascending=False).reset_index(drop=True)
    df["Rank"] = df.index + 1

    # 8. 以竖线分隔写出（避免游戏名中的逗号破坏列结构）
    df.to_csv(CLEAN_PATH, sep="|", index=False)
    print("\n【3】清洗后数据规模：", df.shape)
    print("清洗后字段类型：")
    print(df.dtypes)
    print("\n清洗后数据预览：")
    print(df.head(5).to_string())
    print("\n清洗结果已保存至：", os.path.abspath(CLEAN_PATH))
    print("=" * 60)


if __name__ == "__main__":
    main()
