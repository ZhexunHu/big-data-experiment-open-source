#!/bin/bash
# 在 master 上执行：检查 Hadoop/Spark 集群是否正常
# 用法：bash verify_cluster.sh
set -u
HADOOP_HOME=/usr/local/hadoop
SPARK_HOME=/usr/local/spark
PATH=$HADOOP_HOME/bin:$SPARK_HOME/bin:$PATH

echo "==================== 1. 主机名 ===================="
hostname

echo "==================== 2. 本地进程 (master 期望 4 个) ===================="
jps

echo "==================== 3. 远程从节点进程 (需免密) ===================="
ssh slave01 "hostname; jps"

echo "==================== 4. HDFS 状态 ===================="
hdfs dfsadmin -report 2>/dev/null | grep -E "Live datanodes|Name: " | head -5

echo "==================== 5. HDFS 读写测试 ===================="
hdfs dfs -mkdir -p /opensource_check
hdfs dfs -ls /opensource_check
hdfs dfs -rm -r -f -skipTrash /opensource_check

echo "==================== 6. Web UI 端口（内网 IP 上监听）===================="
ss -tlnp | grep -E "50070|8088"

echo "检查完成。"
