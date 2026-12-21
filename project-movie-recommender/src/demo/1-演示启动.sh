#!/bin/bash
# 1-演示启动.sh —— 演示专用启动：只拉 HDFS + Spark，关掉 HBase / YARN 腾内存
# 用法：bash /home/hadoop/demo/1-演示启动.sh
export PATH=/usr/local/hadoop/bin:/usr/local/hadoop/sbin:/usr/local/spark/bin:/usr/local/spark/sbin:$PATH

echo "==================== 1. 关掉不用的服务（省内存） ===================="
for svc in stop-hbase.sh; do
  [ -x /usr/local/hbase/bin/$svc ] && su - hadoop -c "/usr/local/hbase/bin/$svc" >/dev/null 2>&1 && echo "  已关 HBase"
done
[ -x /usr/local/hadoop/sbin/stop-yarn.sh ] && su - hadoop -c "/usr/local/hadoop/sbin/stop-yarn.sh" >/dev/null 2>&1 && echo "  已关 YARN"
sleep 5

echo
echo "==================== 2. 启动 HDFS ===================="
if su - hadoop -c 'jps' | grep -q NameNode; then
  echo "  NameNode 已在跑，跳过"
else
  su - hadoop -c "/usr/local/hadoop/sbin/start-dfs.sh" 2>&1 | tail -3
fi

echo
echo "==================== 3. 启动 Spark（Standalone） ===================="
if su - hadoop -c 'jps' | grep -q " Master$"; then
  echo "  Spark Master 已在跑，跳过"
else
  su - hadoop -c "/usr/local/spark/sbin/start-master.sh" 2>&1 | tail -1
  sleep 3
  su - hadoop -c "/usr/local/spark/sbin/start-slaves.sh" 2>&1 | tail -2
fi

echo
echo "==================== 4. 等 10 秒核对 ===================="
sleep 10
su - hadoop -c 'jps'
echo "---- 内存 ----"
free -m | awk '/^Mem/{print "  可用: "$7" MB（实验三/项目需要 ≥1000 MB）"}'
echo "---- 端口 ----"
ss -tlnp 2>/dev/null | grep -E ':50070|:8080' | awk '{print "  "$4}'
echo
echo "就绪后依次跑："
echo "  实验二  bash /home/hadoop/demo/2-实验二-词频.sh"
echo "  实验三  bash /home/hadoop/demo/3-实验三-识别.sh"
echo "  项目    bash /home/hadoop/demo/6-项目演示.sh"
