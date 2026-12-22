package com.game.vgsales.function;

import com.game.vgsales.model.GameSales;
import org.apache.flink.api.java.tuple.Tuple7;
import org.apache.flink.streaming.api.functions.ProcessFunction;
import org.apache.flink.util.Collector;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;

/**
 * 全球销量 TopN 自定义处理函数（{@link TopNProcessFunction} 的扩展版本）。
 *
 * 与单地区 TopN 相比，本函数在记录游戏名称、类型之外，额外保留
 * NA / EU / JP / Other 四个地区的销量以及全球销量，便于在可视化阶段
 * 绘制分地区堆叠条形图。
 *
 * 堆内元素：游戏名, 类型, NA, EU, JP, Other, Global。
 */
public class TopNProcessFunction_Global
        extends ProcessFunction<GameSales, Tuple7<String, String, Double, Double, Double, Double, Double>> {

    private final int topN;
    private transient PriorityQueue<Record> heap;

    public TopNProcessFunction_Global(int topN) {
        this.topN = topN;
    }

    @Override
    public void open(org.apache.flink.configuration.Configuration parameters) {
        heap = new PriorityQueue<>(Comparator.comparingDouble(r -> r.globalSales));
    }

    @Override
    public void processElement(GameSales g, Context ctx,
                               Collector<Tuple7<String, String, Double, Double, Double, Double, Double>> out) {
        Record record = new Record(g);
        if (heap.size() < topN) {
            heap.offer(record);
        } else if (heap.peek() != null && g.globalSales > heap.peek().globalSales) {
            heap.poll();
            heap.offer(record);
        }
        emitDescending(out);
    }

    private void emitDescending(Collector<Tuple7<String, String, Double, Double, Double, Double, Double>> out) {
        List<Record> list = new ArrayList<>(heap);
        list.sort((a, b) -> Double.compare(b.globalSales, a.globalSales));
        for (Record r : list) {
            out.collect(Tuple7.of(
                    r.name, r.genre, round(r.na), round(r.eu),
                    round(r.jp), round(r.other), round(r.globalSales)));
        }
    }

    private double round(double v) {
        return Math.round(v * 1000.0) / 1000.0;
    }

    /** 堆内完整记录。 */
    static class Record {
        final String name;
        final String genre;
        final double na;
        final double eu;
        final double jp;
        final double other;
        final double globalSales;

        Record(GameSales g) {
            this.name = g.name;
            this.genre = g.genre;
            this.na = g.naSales;
            this.eu = g.euSales;
            this.jp = g.jpSales;
            this.other = g.otherSales;
            this.globalSales = g.globalSales;
        }
    }
}
