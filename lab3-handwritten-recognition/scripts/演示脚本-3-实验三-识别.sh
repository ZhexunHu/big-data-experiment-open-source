#!/bin/bash
# 3-实验三-识别.sh —— 现场随机抽 5 张图，用 HDFS 上的模型识别（约 20 秒）
# 用法：bash /home/hadoop/demo/3-实验三-识别.sh [随机种子]
export PYSPARK_PYTHON=/usr/bin/python3
export PYSPARK_DRIVER_PYTHON=/usr/bin/python3
SEED="$1"

echo "==================== 实验三：文字识别 ===================="
echo "---- 1. 模型在 HDFS 上 ----"
su - hadoop -c '/usr/local/hadoop/bin/hdfs dfs -ls /home/hadoop/chn' 2>/dev/null | grep -E 'model' \
  || echo "  （未列出，稍后脚本会自动加载）"
echo
echo "---- 2. 图片数据集 ----"
echo "  /home/hadoop/chn/RawDataset 共 $(ls /home/hadoop/chn/RawDataset 2>/dev/null | wc -l) 张，15 类"
echo
echo "---- 3. 随机抽 5 张，现场识别 ----"
if [ -f /home/hadoop/chn/live_predict.py ]; then
  if [ -n "$SEED" ]; then
    su - hadoop -c "cd /home/hadoop/chn && PYSPARK_PYTHON=/usr/bin/python3 timeout 300 python3 live_predict.py $SEED 2>/dev/null"
  else
    su - hadoop -c "cd /home/hadoop/chn && PYSPARK_PYTHON=/usr/bin/python3 timeout 300 python3 live_predict.py 2>/dev/null"
  fi
else
  echo "!! 缺少 live_predict.py（可先 cp /home/hadoop/demo/live_predict.py /home/hadoop/chn/）"
fi
echo
echo "==================== 结束 ===================="
echo "讲法：模型从 HDFS 读回，图片刚刚随机抽，五张里对了几张当场就能看到。"
echo "换一批：再跑一次并带种子，例如  bash /home/hadoop/demo/3-实验三-识别.sh 12345"
