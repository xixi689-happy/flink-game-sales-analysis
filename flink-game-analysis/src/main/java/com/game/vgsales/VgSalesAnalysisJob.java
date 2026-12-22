package com.game.vgsales;

import com.game.vgsales.function.TopNProcessFunction;
import com.game.vgsales.function.TopNProcessFunction_Global;
import com.game.vgsales.model.GameSales;
import com.game.vgsales.util.GameSalesParser;
import org.apache.flink.api.common.typeinfo.Types;
import org.apache.flink.api.java.tuple.Tuple2;
import org.apache.flink.api.java.tuple.Tuple3;
import org.apache.flink.api.java.tuple.Tuple4;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;

import java.util.Objects;

/**
 * 基于 Flink 的电子游戏数据处理与分析 —— 主作业入口。
 *
 * 技术栈：Flink 1.17.0 / Hadoop 3.3.5 / JDK 1.8 / Maven 3.9.2
 *
 * 输入：上传至 HDFS 的清洗数据 cleaned_vgsales.csv（竖线分隔）
 * 输出：八类统计结果 CSV，供 Python matplotlib 可视化。
 *
 * 运行方式（On YARN / Standalone）：
 *   flink run -c com.game.vgsales.VgSalesAnalysisJob flink-game-analysis.jar \
 *           <输入数据路径> <结果输出目录>
 * 不传参数时使用默认 HDFS 路径。
 */
public class VgSalesAnalysisJob {

    /** 默认输入（HDFS） */
    private static final String DEFAULT_INPUT = "hdfs:///user/hadoop/input/cleaned_vgsales.csv";
    /** 默认输出目录 */
    private static final String DEFAULT_OUTPUT = "/user/hadoop/ResultData";

    public static void main(String[] args) throws Exception {
        String inputPath = args.length >= 1 ? args[0] : DEFAULT_INPUT;
        String outputDir = args.length >= 2 ? args[1] : DEFAULT_OUTPUT;

        StreamExecutionEnvironment env = StreamExecutionEnvironment.getExecutionEnvironment();

        // ---------- 读取并解析输入数据 ----------
        DataStream<String> lines = env.readTextFile(inputPath);
        DataStream<GameSales> games = lines
                .map(new GameSalesParser())
                .filter(Objects::nonNull);

        // 任务1：各平台游戏数量与总销售额
        platformAnalysis(games, outputDir);
        // 任务2：各出版商游戏数量与总销售额
        publisherAnalysis(games, outputDir);
        // 任务3：各类型游戏数量与平均销售额
        genreAvgAnalysis(games, outputDir);
        // 任务4：每年发布游戏数量与总销售额
        yearSumAnalysis(games, outputDir);
        // 任务5：每年游戏数量最多的类型及其数量
        yearlyGenreAnalysis(games, outputDir);
        // 任务6：北美 / 欧洲 / 日本 / 全球 销售前十
        top10Analysis(games, outputDir);
        // 任务7：各地区总销售额
        regionSumAnalysis(games, outputDir);
        // 任务8：每年全球销售额最高的游戏
        yearlyChampionAnalysis(games, outputDir);

        env.execute("Flink Video Game Sales Analysis");
    }

    /**
     * 任务1：统计每个游戏平台上的游戏数量和总销售额，并按销售额排序。
     * 算子链路：map(平台, 1, 销售额) -> keyBy(平台) -> reduce 累加计数与销售额。
     */
    private static void platformAnalysis(DataStream<GameSales> games, String out) {
        DataStream<Tuple3<String, Long, Double>> platformSum = games
                .map(g -> Tuple3.of(g.platform, 1L, g.globalSales))
                .returns(Types.TUPLE(Types.STRING, Types.LONG, Types.DOUBLE))
                .keyBy(0)
                .reduce((a, b) -> Tuple3.of(a.f0, a.f1 + b.f1, a.f2 + b.f2));

        platformSum.writeAsCsv(out + "/PlatformSum.csv");
    }

    /**
     * 任务2：统计每个出版商发布的游戏数量和总销售额，并按销售额排序。
     * 处理方式同任务1，分组字段替换为出版商。
     */
    private static void publisherAnalysis(DataStream<GameSales> games, String out) {
        DataStream<Tuple3<String, Long, Double>> publisherSum = games
                .map(g -> Tuple3.of(g.publisher, 1L, g.globalSales))
                .returns(Types.TUPLE(Types.STRING, Types.LONG, Types.DOUBLE))
                .keyBy(0)
                .reduce((a, b) -> Tuple3.of(a.f0, a.f1 + b.f1, a.f2 + b.f2));

        publisherSum.writeAsCsv(out + "/PublisherSum.csv");
    }

    /**
     * 任务3：计算不同游戏类型的数量及平均销售额，按平均销售额降序。
     * 先 reduce 得到数量与总销售额，再 map 计算平均销售额，以排除游戏数量的影响。
     */
    private static void genreAvgAnalysis(DataStream<GameSales> games, String out) {
        DataStream<Tuple3<String, Long, Double>> genreSum = games
                .map(g -> Tuple3.of(g.genre, 1L, g.globalSales))
                .returns(Types.TUPLE(Types.STRING, Types.LONG, Types.DOUBLE))
                .keyBy(0)
                .reduce((a, b) -> Tuple3.of(a.f0, a.f1 + b.f1, a.f2 + b.f2));

        DataStream<Tuple3<String, Long, Double>> genreAvg = genreSum
                .map(t -> Tuple3.of(t.f0, t.f1, t.f2 / t.f1))
                .returns(Types.TUPLE(Types.STRING, Types.LONG, Types.DOUBLE));

        genreAvg.writeAsCsv(out + "/GenreAvg.csv");
    }

    /**
     * 任务4：统计每年发布的游戏数量和总销售额。
     * map(年份, 1, 全球销售额) -> keyBy(年份) -> reduce 累加。
     */
    private static void yearSumAnalysis(DataStream<GameSales> games, String out) {
        DataStream<Tuple3<Integer, Long, Double>> yearSum = games
                .map(g -> Tuple3.of(g.year, 1L, g.globalSales))
                .returns(Types.TUPLE(Types.INT, Types.LONG, Types.DOUBLE))
                .keyBy(0)
                .reduce((a, b) -> Tuple3.of(a.f0, a.f1 + b.f1, a.f2 + b.f2));

        yearSum.writeAsCsv(out + "/YearSum.csv");
    }

    /**
     * 任务5：统计每年游戏数量最多的游戏类型及其数量。
     * 1) map(年份, 类型, 1) -> keyBy(年份, 类型) -> reduce 累加各类型数量；
     * 2) 再按年份分组，使用 maxBy 选取数量最大的类型。
     */
    private static void yearlyGenreAnalysis(DataStream<GameSales> games, String out) {
        DataStream<Tuple3<Integer, String, Long>> yearGenreCount = games
                .map(g -> Tuple3.of(g.year, g.genre, 1L))
                .returns(Types.TUPLE(Types.INT, Types.STRING, Types.LONG))
                .keyBy(t -> Tuple2.of(t.f0, t.f1))
                .reduce((a, b) -> Tuple3.of(a.f0, a.f1, a.f2 + b.f2));

        DataStream<Tuple3<Integer, String, Long>> yearlyTopGenre = yearGenreCount
                .keyBy(0)
                .maxBy(2);

        yearlyTopGenre.writeAsCsv(out + "/yearlyGameGenre.csv");
    }

    /**
     * 任务6：分别统计北美、欧洲、日本、全球销售前十的游戏及其类型。
     * 北美/欧洲/日本使用 {@link TopNProcessFunction}（小顶堆维护前 N）；
     * 全球使用 {@link TopNProcessFunction_Global}，额外保留分地区销量。
     */
    private static void top10Analysis(DataStream<GameSales> games, String out) {
        // 北美 Top10（字段 0 = NA_Sales）
        games.process(new TopNProcessFunction(10, 0))
                .writeAsCsv(out + "/TopNA.csv");
        // 欧洲 Top10（字段 1 = EU_Sales）
        games.process(new TopNProcessFunction(10, 1))
                .writeAsCsv(out + "/TopEU.csv");
        // 日本 Top10（字段 2 = JP_Sales）
        games.process(new TopNProcessFunction(10, 2))
                .writeAsCsv(out + "/TopJP.csv");
        // 全球 Top10（含分地区销量）
        games.process(new TopNProcessFunction_Global(10))
                .writeAsCsv(out + "/TopGlobal.csv");
    }

    /**
     * 任务7：统计不同地区的总销售额。
     * map(NA, EU, JP, Other) -> 固定键分到同一组 -> reduce 逐字段累加。
     */
    private static void regionSumAnalysis(DataStream<GameSales> games, String out) {
        DataStream<Tuple4<Double, Double, Double, Double>> regionSum = games
                .map(g -> Tuple4.of(g.naSales, g.euSales, g.jpSales, g.otherSales))
                .returns(Types.TUPLE(Types.DOUBLE, Types.DOUBLE, Types.DOUBLE, Types.DOUBLE))
                .keyBy(t -> 1) // 固定键：所有数据进入同一分组累加
                .reduce((a, b) -> Tuple4.of(
                        a.f0 + b.f0, a.f1 + b.f1, a.f2 + b.f2, a.f3 + b.f3));

        regionSum.writeAsCsv(out + "/RegionSum.csv");
    }

    /**
     * 任务8：统计每年总销售额最高的游戏（年度游戏）。
     * map(年份, 游戏名, 全球销售额) -> keyBy(年份) -> maxBy(销售额)。
     */
    private static void yearlyChampionAnalysis(DataStream<GameSales> games, String out) {
        DataStream<Tuple3<Integer, String, Double>> yearlyChampion = games
                .map(g -> Tuple3.of(g.year, g.name, g.globalSales))
                .returns(Types.TUPLE(Types.INT, Types.STRING, Types.DOUBLE))
                .keyBy(0)
                .maxBy(2);

        yearlyChampion.writeAsCsv(out + "/yearlyGame.csv");
    }
}
