#!/bin/bash
# 5-演示前自检.sh —— 演示前一天/开场前 2 分钟跑一次（只读检查，不改动集群）
# 用法：bash /home/hadoop/demo/5-演示前自检.sh
ok() { echo "  [OK]   $1"; }
no() { echo "  [注意] $1"; }

echo "==================== 1. 内存（关键） ===================="
AVAIL=$(free -m | awk '/^Mem/{print $7}')
echo "  可用内存: ${AVAIL} MB"
if [ "$AVAIL" -ge 1100 ]; then ok "内存够（实验三与项目都要 ≥1 GB）"
else no "可用不足 1.1 GB：先跑 1-演示启动.sh 释放 HBase / YARN"; fi

echo
echo "==================== 2. 进程 ===================="
JPS=$(su - hadoop -c 'jps' 2>/dev/null)
for p in NameNode DataNode Master Worker; do
  echo "$JPS" | grep -q "$p" && ok "$p 在跑" || no "$p 没跑（跑 1-演示启动.sh）"
done
for p in HMaster HRegionServer ResourceManager; do
  if echo "$JPS" | grep -q "$p"; then no "$p 还在跑，会抢内存（跑 1-演示启动.sh 关掉）"; fi
done

echo
echo "==================== 3. HDFS 上的东西 ===================="
su - hadoop -c '/usr/local/hadoop/bin/hdfs dfs -ls /home/hadoop/chn' 2>/dev/null | grep -q model3 \
  && ok "实验三模型 /home/hadoop/chn/model3 在 HDFS" || no "HDFS 找不到 model3"
su - hadoop -c '/usr/local/hadoop/bin/hdfs dfs -ls /rec' 2>/dev/null | grep -q ml_ratings.csv \
  && ok "项目数据 /rec/ml_ratings.csv 在 HDFS" || no "HDFS 找不到 /rec/ml_ratings.csv"

echo
echo "==================== 4. 本地文件 ===================="
[ -f /home/hadoop/Experiment/Ex2_WordCount/src/answers.txt ] && ok "实验二数据 answers.txt" || no "缺 answers.txt"
[ -f /home/hadoop/chn/live_predict.py ] && ok "实验三脚本 live_predict.py" || no "缺 live_predict.py"
[ -f /home/hadoop/rec/algo_ml.py ] && ok "项目脚本 algo_ml.py" || no "缺 algo_ml.py"
[ -f /home/hadoop/rec/usercf_als.py ] && ok "项目脚本 usercf_als.py" || no "缺 usercf_als.py"
[ -f /home/hadoop/rec/ml_ratings.csv ] && ok "项目数据 ml_ratings.csv（本地副本）" || no "缺本地 ml_ratings.csv"

echo
echo "==================== 结论 ===================="
echo "  四项全 [OK] → 直接上台；有 [注意] → 按提示先跑 1-演示启动.sh，再跑一次本脚本。"
