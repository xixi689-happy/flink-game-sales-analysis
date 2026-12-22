#!/bin/bash
# ============================================================
# 将清洗后的数据 cleaned_vgsales.csv 上传至 HDFS，供 Flink 读取
# 对应题目「数据预处理 -> 上传 HDFS -> Flink 分析」流程
# ============================================================

# Hadoop 安装目录（按实际环境修改）
HADOOP_HOME=/opt/hadoop-3.3.5
INPUT_DIR=/user/hadoop/input
LOCAL_FILE=../data/cleaned_vgsales.csv

# 1. 创建 HDFS 输入目录
$HADOOP_HOME/bin/hdfs dfs -mkdir -p $INPUT_DIR

# 2. 上传清洗后数据
$HADOOP_HOME/bin/hdfs dfs -put -f $LOCAL_FILE $INPUT_DIR/cleaned_vgsales.csv

# 3. 校验上传结果
$HADOOP_HOME/bin/hdfs dfs -ls $INPUT_DIR
