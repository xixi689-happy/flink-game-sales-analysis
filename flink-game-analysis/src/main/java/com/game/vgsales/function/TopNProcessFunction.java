package com.game.vgsales.function;

import com.game.vgsales.model.GameSales;
import org.apache.flink.api.java.tuple.Tuple3;
import org.apache.flink.streaming.api.functions.ProcessFunction;
import org.apache.flink.util.Collector;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;

/**
 * 单地区销量 TopN 自定义处理函数。
 *
 * 实现思路（与题目要求一致）：
 *  - 内部维护一个容量为 N 的「小顶堆」（最小堆），堆顶为当前第 N 名（销量最小者）；
 *  - 每来一条记录，若堆未满直接入堆；若新记录销量大于堆顶，则弹出堆顶、压入新记录；
 *  - 处理完成后将堆内元素按销量降序导出，得到销量前 N 的游戏。
 *
 * 用于北美 / 欧洲 / 日本 三个地区的销售前十统计。
 */
public class TopNProcessFunction extends ProcessFunction<GameSales, Tuple3<String, String, Double>> {

    /** 取销量前 N */
    private final int topN;
    /** 选择销量字段：0=NA, 1=EU, 2=JP */
    private final int fieldIndex;

    /** 小顶堆：堆顶销量最小 */
    private transient PriorityQueue<Record> heap;

    public TopNProcessFunction(int topN, int fieldIndex) {
        this.topN = topN;
        this.fieldIndex = fieldIndex;
    }

    @Override
    public void open(org.apache.flink.configuration.Configuration parameters) {
        heap = new PriorityQueue<>(Comparator.comparingDouble(r -> r.sales));
    }

    @Override
    public void processElement(GameSales g, Context ctx,
                               Collector<Tuple3<String, String, Double>> out) {
        double sales = pickSales(g);
        Record record = new Record(g.name, g.genre, sales);

        if (heap.size() < topN) {
            heap.offer(record);
        } else if (heap.peek() != null && sales > heap.peek().sales) {
            heap.poll();
            heap.offer(record);
        }

        // 增量刷新当前 TopN（有界流处理完毕后，最后一次输出即为最终结果）
        emitDescending(out);
    }

    private double pickSales(GameSales g) {
        switch (fieldIndex) {
            case 0: return g.naSales;
            case 1: return g.euSales;
            case 2: return g.jpSales;
            default: return g.globalSales;
        }
    }

    /** 将堆内元素按销量降序输出到下游。 */
    private void emitDescending(Collector<Tuple3<String, String, Double>> out) {
        List<Record> list = new ArrayList<>(heap);
        list.sort((a, b) -> Double.compare(b.sales, a.sales));
        for (Record r : list) {
            out.collect(Tuple3.of(r.name, r.genre, round(r.sales)));
        }
    }

    private double round(double v) {
        return Math.round(v * 1000.0) / 1000.0;
    }

    /** 堆内元素：游戏名 + 类型 + 销量。 */
    static class Record {
        final String name;
        final String genre;
        final double sales;

        Record(String name, String genre, double sales) {
            this.name = name;
            this.genre = genre;
            this.sales = sales;
        }
    }
}
