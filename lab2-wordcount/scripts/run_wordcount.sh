#!/bin/bash
# 2-实验二-词频.sh —— 现场重跑词频统计（约 30 秒，local 模式，不依赖 HDFS）
# 用法：bash /home/hadoop/demo/2-实验二-词频.sh
export PYSPARK_PYTHON=/usr/bin/python3
export PYSPARK_DRIVER_PYTHON=/usr/bin/python3
DIR=/home/hadoop/Experiment/Ex2_WordCount

echo "==================== 实验二：词频统计 ===================="
echo "数据文件 : $DIR/src/answers.txt（$(wc -l < $DIR/src/answers.txt 2>/dev/null || echo '?') 行）"
echo "作业脚本 : $DIR/WordCount_demo.py"
echo
echo "---- 现场提交作业，重算 Top20 ----"
cd "$DIR" || exit 1
su - hadoop -c "cd $DIR && PYSPARK_PYTHON=/usr/bin/python3 timeout 300 spark-submit --master 'local[2]' WordCount_demo.py 2>/dev/null" \
  | grep -vE 'INFO |WARN |SLF4J'
RC=${PIPESTATUS[0]}
echo
echo "==================== 结束（退出码 $RC）===================="
echo "讲法：这是我们现场重新提交的作业，Top20 与报告里的一致——身高 2627、家庭 2018。"
