# flink-game-sales-analysis
针对多平台、多地区、跨 40 年（1980–2020）的海量游戏销量数据，本项目以公开的 Video Game Sales（vgchartz） 数据集为对象，实现了一套可复现、可扩展的大数据分析流水线。系统使用 Java + Apache Flink 1.17 DataStream API 完成按平台、出版商、类型、年份、地区等维度的分布式聚合统计，由 Python (matplotlib + wordcloud) 输出十余类分析图表，直观呈现游戏市场的结构与演化规律。
