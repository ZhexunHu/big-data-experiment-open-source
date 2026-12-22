# 实验一：Hadoop 与 Spark 环境搭建（云服务器分布式）

> 重庆大学《大数据架构与技术》课程实验 · 胡哲汛（20243194）、罗藩（20243936）

在两台华为云 ECS（2 vCPU / 4 GiB，CentOS 7.6 64bit）上从零搭建 **Hadoop 2.8.5 + Spark 2.4.7**
双节点分布式环境：`master` 承担 NameNode / SecondaryNameNode / ResourceManager，`slave01` 承担 DataNode / NodeManager。

## 结果

- `jps`：master 上 NameNode / SecondaryNameNode / ResourceManager（4 个进程，含 Jps）；slave01 上 DataNode / NodeManager（3 个）
- `hdfs dfsadmin -report`：`Live datanodes (1)`，节点 `192.168.0.10:50010`，可用容量 39.25 GB
- Web UI（50070）：Overview 显示 `master:9000` active；Datanodes 页 1 个节点 In service
- `SparkPi`：`Pi is roughly 3.143395716978585`；`pyspark` 中 `8*2+5` → `21`

![HDFS NameNode Overview](screenshots/fig1_overview.png)
![DataNode 列表](screenshots/fig2_datanodes.png)

## 结构

```
src/运行配置说明.md         完整配置步骤（环境、5 步复现、配置逐项解释、验收标准、常见问题）
configs/hadoop/             slaves、hadoop-env.sh 片段、core-site / hdfs-site / mapred-site / yarn-site
configs/spark/spark-env.sh  SPARK_DIST_CLASSPATH
configs/hosts.example       /etc/hosts 示例（两台一致）
configs/bashrc.append       ~/.bashrc 环境变量（两台一致）
scripts/verify_cluster.sh   一键检查：jps / HDFS / 端口
docs/                       实验报告（docx + pdf）
screenshots/                Web UI 截图
```

## 快速开始

完整命令见 [`src/运行配置说明.md`](src/运行配置说明.md)，主干为：

```bash
# 1. 两台：建 hadoop 用户、sudo、本地免密、主机名 master/slave01、hosts（内网 IP）
# 2. 两台：sudo yum install -y java-1.8.0-openjdk java-1.8.0-openjdk-devel，并配 JAVA_HOME
# 3. master：下载并解压 Hadoop 2.8.5、Spark 2.4.7（spark-2.4.7-bin-without-hadoop）到 /usr/local
# 4. master：拷入 configs/ 中的配置；spark-env.sh 首行写 SPARK_DIST_CLASSPATH
# 5. master：tar 打包 hadoop+spark → scp 到 slave01 → slave01 解压并 chown → 两台配 ~/.bashrc
# 6. master：bin/hdfs namenode -format && sbin/start-all.sh
bash scripts/verify_cluster.sh
```

## 说明

- 版本：Hadoop 2.8.5、Spark 2.4.7（教程基准 2.4.4，教程注明"版本不严格要求一致，保持大版本一致即可"）、
  OpenJDK 1.8.0_412、Python 3.6.8
- `hadoop-env.sh` 必须写明 JAVA_HOME：`start-all.sh` 通过 SSH 到从节点拉起进程时属于非交互式 shell，
  不加载 `~/.bashrc`，否则从节点会没有 DataNode
- 只有 1 个 DataNode 时 `dfs.replication=3` 会持续报 under-replicated，属容量规划问题，不影响读写
- 文中公网 IP 已替换为占位符，截图已裁掉浏览器地址栏；请按自己的环境替换
- 本实验为环境搭建类实验，不涉及数据集

## License

MIT
