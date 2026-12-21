#!/bin/bash
echo "==== 1. 进程 ===="
jps | grep -E 'NameNode|DataNode|SecondaryNameNode|ResourceManager|NodeManager|Master|Worker|HMaster|HRegionServer|HQuorumPeer' || echo "(只有 Jps)"
echo
echo "==== 2. 从节点 ===="
ssh -o BatchMode=yes -o StrictHostKeyChecking=no slave01 'jps' 2>/dev/null | grep -E 'DataNode|NodeManager|Worker' || echo "(slave01 未连通或未起服务)"
echo
echo "==== 3. HBase ===="
ls -d /usr/local/hbase /opt/hbase 2>/dev/null
su - hadoop -c 'which hbase; hbase version 2>/dev/null | head -2' 2>&1 | tail -4
echo
echo "==== 4. HDFS ===="
su - hadoop -c 'hdfs dfs -ls /rec 2>/dev/null | head -5; echo ---; hdfs dfs -ls /home/hadoop/chn/model3 2>/dev/null | head -3' 2>&1 | tail -12
echo
echo "==== 5. 实验二/三 产物 ===="
ls -l /home/hadoop/Experiment/Ex2_WordCount/results 2>/dev/null | head -5
ls -l /home/hadoop/chn/*.csv 2>/dev/null | head -4
echo
echo "==== 6. demo 脚本 ===="
ls -l /home/hadoop/demo
