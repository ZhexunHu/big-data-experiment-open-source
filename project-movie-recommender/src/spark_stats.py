#!/usr/bin/env python3
#coding: UTF-8
"""Spark 读取 HDFS 上的评分数据，统计规模与稀疏度"""
from pyspark import SparkContext, SparkConf

conf = SparkConf().setAppName("rec_stats")
sc = SparkContext(conf=conf)

lines = sc.textFile("hdfs://master:9000/rec/ml_ratings.csv")
header = lines.first()
rows = lines.filter(lambda x: x != header).map(lambda x: x.split(","))

total = rows.count()
users = rows.map(lambda r: r[0]).distinct().count()
movies = rows.map(lambda r: r[1]).distinct().count()
avg = rows.map(lambda r: float(r[2])).mean()

print("=" * 44)
print("Spark 统计（HDFS: /rec/ml_ratings.csv）")
print("评分条数 :", total)
print("用户数   :", users)
print("电影数   :", movies)
print("平均分   : %.3f" % avg)
print("稀疏度   : %.2f%%" % (100 * (1 - total / float(users * movies))))
print("=" * 44)

# Top10 高分区电影
top = (rows.map(lambda r: (r[1], float(r[2])))
       .mapValues(lambda v: (v, 1))
       .reduceByKey(lambda a, b: (a[0] + b[0], a[1] + b[1]))
       .filter(lambda kv: kv[1][1] >= 100)
       .mapValues(lambda v: v[0] / v[1])
       .takeOrdered(10, key=lambda kv: -kv[1]))
print("评分人数 >= 100 的电影中平均分最高的 10 部：")
for mid, score in top:
    print("  movieId=%-6s 平均分 %.2f" % (mid, score))
sc.stop()
