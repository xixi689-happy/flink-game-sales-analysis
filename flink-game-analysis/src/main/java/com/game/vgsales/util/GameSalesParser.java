package com.game.vgsales.util;

import com.game.vgsales.model.GameSales;
import org.apache.flink.api.common.functions.MapFunction;

/**
 * 将清洗后 CSV 的一行文本解析为 {@link GameSales}。
 *
 * 清洗文件以竖线 “|” 分隔（部分游戏名称中含有逗号，故未使用逗号分隔），
 * 首行为表头，解析时直接跳过。
 */
public class GameSalesParser implements MapFunction<String, GameSales> {

    @Override
    public GameSales map(String line) {
        if (line == null || line.trim().isEmpty()) {
            return null;
        }
        // 跳过表头
        if (line.startsWith("Rank") || line.startsWith("rank")) {
            return null;
        }
        String[] f = line.split("\\|", -1);
        if (f.length < 11) {
            return null;
        }
        try {
            GameSales g = new GameSales();
            g.rank = Integer.parseInt(f[0].trim());
            g.name = f[1].trim();
            g.platform = f[2].trim();
            g.year = Integer.parseInt(f[3].trim());
            g.genre = f[4].trim();
            g.publisher = f[5].trim();
            g.naSales = Double.parseDouble(f[6].trim());
            g.euSales = Double.parseDouble(f[7].trim());
            g.jpSales = Double.parseDouble(f[8].trim());
            g.otherSales = Double.parseDouble(f[9].trim());
            g.globalSales = Double.parseDouble(f[10].trim());
            return g;
        } catch (NumberFormatException e) {
            // 脏数据跳过
            return null;
        }
    }
}
