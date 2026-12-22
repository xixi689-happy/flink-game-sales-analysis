package com.game.vgsales.model;

/**
 * 电子游戏销量记录 POJO。
 *
 * 对应原始数据集的 11 个字段（等价于 Flink Tuple11）：
 * Rank, Name, Platform, Year, Genre, Publisher,
 * NA_Sales, EU_Sales, JP_Sales, Other_Sales, Global_Sales
 *
 * 销量单位均为「百万份」。
 */
public class GameSales {

    /** 总销量排名 */
    public int rank;
    /** 游戏名称 */
    public String name;
    /** 发布平台（Wii / PS2 / PC ...） */
    public String platform;
    /** 发行年份 */
    public int year;
    /** 游戏类型（Action / Sports ...） */
    public String genre;
    /** 发行商 */
    public String publisher;
    /** 北美销量（百万份） */
    public double naSales;
    /** 欧洲销量（百万份） */
    public double euSales;
    /** 日本销量（百万份） */
    public double jpSales;
    /** 其他地区销量（百万份） */
    public double otherSales;
    /** 全球总销量（百万份） */
    public double globalSales;

    public GameSales() {
    }

    public GameSales(int rank, String name, String platform, int year, String genre,
                     String publisher, double naSales, double euSales, double jpSales,
                     double otherSales, double globalSales) {
        this.rank = rank;
        this.name = name;
        this.platform = platform;
        this.year = year;
        this.genre = genre;
        this.publisher = publisher;
        this.naSales = naSales;
        this.euSales = euSales;
        this.jpSales = jpSales;
        this.otherSales = otherSales;
        this.globalSales = globalSales;
    }

    @Override
    public String toString() {
        return "GameSales{" +
                "rank=" + rank +
                ", name='" + name + '\'' +
                ", platform='" + platform + '\'' +
                ", year=" + year +
                ", genre='" + genre + '\'' +
                ", publisher='" + publisher + '\'' +
                ", globalSales=" + globalSales +
                '}';
    }
}
