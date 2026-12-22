# 复制自 /usr/local/spark/conf/spark-env.sh.template
# 首行追加：让 Spark 读取以 without-hadoop 方式安装的 Hadoop 类路径
export SPARK_DIST_CLASSPATH=$(/usr/local/hadoop/bin/hadoop classpath)
