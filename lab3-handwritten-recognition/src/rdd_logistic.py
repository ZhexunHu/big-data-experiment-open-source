#!/usr/bin/env python3
#coding: UTF-8
"""
实验三（Ex3_CHN）：中文手写数字分类
rdd_logistic.py —— RDD 版本：读 HDFS 上的 csv -> LabeledPoint -> 15 类逻辑回归 -> 保存模型 -> 计算准确率
"""
from pyspark import SparkConf, SparkContext
from pyspark.sql import SparkSession
from pyspark.mllib.regression import LabeledPoint
from pyspark.mllib.linalg import Vectors
from pyspark.mllib.classification import LogisticRegressionWithLBFGS
import time
import os

conf = SparkConf().setAppName("ChineseHandwrittingNumber").setMaster("spark://master:7077")
sc = SparkContext(conf=conf)
sc.setLogLevel("WARN")
spark = SparkSession(sc)

TRAINPATH = "hdfs://master:9000/chn/train.csv"
TESTPATH = "hdfs://master:9000/chn/test.csv"
MODELPATH = "/home/hadoop/chn/model"


def GetParts(line):
    """把一行 csv 转换成 LabeledPoint：最后一列是 label，前面 1764 列是 HOG 特征"""
    parts = line.split(',')
    return LabeledPoint(float(parts[-1]), Vectors.dense([float(x) for x in parts[:-1]]))


print("load hdfs data ...")
rdd_train = sc.textFile(TRAINPATH).map(GetParts).cache()
rdd_test = sc.textFile(TESTPATH).map(GetParts).cache()
n_train = rdd_train.count()
n_test = rdd_test.count()
print("train = %d, test = %d" % (n_train, n_test))

print("model train start at:", time.strftime('%Y-%m-%d %H:%M:%S'))
model = LogisticRegressionWithLBFGS().train(rdd_train, iterations=100, numClasses=15)
print("model train successful at:", time.strftime('%Y-%m-%d %H:%M:%S'))

if os.path.isdir(MODELPATH):
    import shutil
    shutil.rmtree(MODELPATH)
model.save(sc, MODELPATH)
print("Model saved at:", MODELPATH)

scoreAndLabels = rdd_test.map(lambda point: (model.predict(point.features), point.label))
correct = scoreAndLabels.filter(lambda l: l[0] == l[1]).count()
accuracy = correct / float(n_test)
print("correct = %d / %d" % (correct, n_test))
print("accuracy = %.4f" % accuracy)

# 逐类准确率（混淆矩阵对角线）
conf_mat = {}
for pred, label in scoreAndLabels.collect():
    key = (int(label), int(pred))
    conf_mat[key] = conf_mat.get(key, 0) + 1
per_class = {}
for (label, pred), c in conf_mat.items():
    if label == pred:
        per_class[label] = per_class.get(label, 0) + c
print("per-class correct:", dict(sorted(per_class.items())))
