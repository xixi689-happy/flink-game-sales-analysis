# 基于 Flink 的电子游戏数据处理与分析

## 一、项目简介

本项目围绕经典 Video Game Sales 数据集（销量超过 10 万份的视频游戏列表），
基于 Apache Flink 完成数据获取、预处理、分布式统计分析与可视化的完整链路。

- **数据预处理**：Python（pandas）完成缺失值、重复值清洗与类型转换，结果写入 HDFS。
- **分布式分析**：Java + Flink DataStream API 完成 8 项统计任务，结果输出为 CSV。
- **可视化**：Python（matplotlib / wordcloud）读取结果 CSV，生成各类分析图表。

## 二、技术环境

| 类别 | 版本 / 说明 |
| --- | --- |
| 操作系统 | Ubuntu 16.04 / 22.04 |
| JDK | 1.8.0_371（源码 target 1.8） |
| Flink | 1.17.0 |
| Hadoop | 3.3.5（HDFS） |
| Maven | 3.9.2（本地 3.6.3+ 亦可） |
| Python | 3.8+（pandas、matplotlib、wordcloud、numpy） |
| 开发工具 | IntelliJ IDEA、PyCharm、Jupyter Notebook |

## 三、目录结构

```
flink-game-analysis/
├── pom.xml                         # Maven 依赖与打包配置
├── deploy/
│   └── upload_to_hdfs.sh           # 清洗数据上传 HDFS 脚本
└── src/main/java/com/game/vgsales/
    ├── VgSalesAnalysisJob.java     # 主作业入口（8 项分析任务）
    ├── model/
    │   └── GameSales.java           # 游戏销量记录 POJO
    ├── util/
    │   └── GameSalesParser.java    # 文本行 -> GameSales 解析器
    └── function/
        ├── TopNProcessFunction.java        # 单地区 TopN（小顶堆）
        └── TopNProcessFunction_Global.java  # 全球 TopN（含分地区销量）
```

## 四、八项分析任务

| 编号 | 分析任务 | 输出文件 | 核心算子 |
| --- | --- | --- | --- |
| 1 | 各平台游戏数量与总销售额 | PlatformSum.csv | map → keyBy(平台) → reduce |
| 2 | 各出版商游戏数量与总销售额 | PublisherSum.csv | map → keyBy(出版商) → reduce |
| 3 | 各类型游戏数量与平均销售额 | GenreAvg.csv | reduce → map(求均值) |
| 4 | 每年游戏数量与总销售额 | YearSum.csv | map → keyBy(年份) → reduce |
| 5 | 每年数量最多的类型及数量 | yearlyGameGenre.csv | keyBy(年,类型) → reduce → maxBy |
| 6 | 北美/欧洲/日本/全球 Top10 | TopNA/TopEU/TopJP/TopGlobal.csv | 小顶堆 ProcessFunction |
| 7 | 各地区总销售额 | RegionSum.csv | 固定键 keyBy → reduce 累加 |
| 8 | 每年全球销量最高的游戏 | yearlyGame.csv | keyBy(年份) → maxBy |

## 五、构建与运行

### 1. 编译打包

```bash
mvn clean package
```

产出 `target/flink-game-analysis-1.0.0.jar`。

### 2. 上传数据到 HDFS

```bash
bash deploy/upload_to_hdfs.sh
```

### 3. 提交 Flink 作业

```bash
# Standalone / YARN 通用写法
flink run -c com.game.vgsales.VgSalesAnalysisJob \
    target/flink-game-analysis-1.0.0.jar \
    hdfs:///user/hadoop/input/cleaned_vgsales.csv \
    /user/hadoop/ResultData
```

### 4. 本地调试（无 Hadoop 集群）

将输入路径替换为本地清洗文件路径，输出目录替换为本地目录即可：

```bash
flink run -c com.game.vgsales.VgSalesAnalysisJob \
    target/flink-game-analysis-1.0.0.jar \
    ../data/cleaned_vgsales.csv \
    ../output
```

## 六、字段说明

| 字段 | 含义 | 单位 |
| --- | --- | --- |
| Rank | 全球销量排名 | - |
| Name | 游戏名称 | - |
| Platform | 发布平台 | - |
| Year | 发行年份 | - |
| Genre | 游戏类型 | - |
| Publisher | 发行商 | - |
| NA_Sales | 北美销量 | 百万份 |
| EU_Sales | 欧洲销量 | 百万份 |
| JP_Sales | 日本销量 | 百万份 |
| Other_Sales | 其他地区销量 | 百万份 |
| Global_Sales | 全球总销量 | 百万份 |
