#!/bin/bash
# 6-项目演示.sh —— 课程项目：HDFS 数据 → Spark 统计 → 算法对比（默认两条，约 60 秒）
# 用法：bash /home/hadoop/demo/6-项目演示.sh        # 默认：HDFS + Spark 统计 + 五种算法（稳）
#       bash /home/hadoop/demo/6-项目演示.sh als    # 再加 Spark ALS + Top-10（约 2 分半，占内存）
export PYSPARK_PYTHON=/usr/bin/python3
export PYSPARK_DRIVER_PYTHON=/usr/bin/python3
SPARK_SUB="spark-submit --master spark://master:7077 --driver-memory 800m --executor-memory 600m"
MODE="${1:-std}"

echo "==================== 项目：数据在 HDFS 上 ===================="
su - hadoop -c '/usr/local/hadoop/bin/hdfs dfs -ls /rec' 2>/dev/null

echo
echo "==================== ① Spark 统计规模 ===================="
su - hadoop -c "cd /home/hadoop/rec && timeout 300 $SPARK_SUB spark_stats.py" 2>&1 \
  | grep -vE 'INFO |WARN |SLF4J' | grep -E '评分|用户|电影|平均分|稀疏度' | head -8

echo
echo "==================== ② 五种算法对比 RMSE ===================="
su - hadoop -c "cd /home/hadoop/rec && timeout 300 python3 algo_ml.py" 2>&1 | tail -14

if [ "$MODE" != "als" ]; then
  echo
  echo "==================== 结束（默认模式，未跑 ALS）===================="
  echo "讲法：10 万条评分、稀疏 93.6%；先立基线 1.0181，加偏差项到 0.8475，再用 SVD 分解到 0.8369。"
  echo "      Spark 的分布式能力由①的 spark-submit 证明；ALS 结果在 out/result.json（会话里已跑过）。"
  exit 0
fi

echo
echo "==================== ③ Spark ALS + Top-10（可选） ===================="
su - hadoop -c "cd /home/hadoop/rec && timeout 600 $SPARK_SUB usercf_als.py" 2>&1 \
  | grep -vE 'INFO |WARN |SLF4J' | grep -E '矩阵|训练|测试|UserCF|ALS|Precision|用户 [0-2] 的 Top|^ +[0-9]+\.' | head -26

echo
echo "==================== 结束 ===================="
echo "说明：ALS 用随机初值迭代，每次 RMSE 在 0.840~0.846、P@10 在 4.7%~5.4% 之间浮动，属正常；"
echo "      结论不变：ALS 可分布式，但单机小数据上不如 PureSVD 的解析解。"
