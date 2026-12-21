#!/usr/bin/env python3
# 作者：胡哲汛 20243194 ／ 罗藩 20243936   《大数据架构与技术》实验
#coding: UTF-8
"""对比实验：3 位小数特征 + 同样的 15 类 LR，输出准确率做对比"""
from pyspark import SparkConf, SparkContext
from pyspark.mllib.regression import LabeledPoint
from pyspark.mllib.linalg import Vectors
from pyspark.mllib.classification import LogisticRegressionWithLBFGS
import time, os, shutil

conf = SparkConf().setAppName("CHN_prec").setMaster("spark://master:7077")
sc = SparkContext(conf=conf)
sc.setLogLevel("WARN")

TRAINPATH = "hdfs://master:9000/chn3/train.csv"
TESTPATH = "hdfs://master:9000/chn3/test.csv"
MODELPATH = "/home/hadoop/chn/model3"


def GetParts(line):
    parts = line.split(',')
    return LabeledPoint(float(parts[-1]), Vectors.dense([float(x) for x in parts[:-1]]))


rdd_train = sc.textFile(TRAINPATH).map(GetParts).cache()
rdd_test = sc.textFile(TESTPATH).map(GetParts).cache()
n_train, n_test = rdd_train.count(), rdd_test.count()
print("train = %d, test = %d" % (n_train, n_test))

t0 = time.strftime('%Y-%m-%d %H:%M:%S')
print("train start:", t0)
model = LogisticRegressionWithLBFGS().train(rdd_train, iterations=100, numClasses=15)
print("train done :", time.strftime('%Y-%m-%d %H:%M:%S'))

model.save(sc, MODELPATH)
print("Model saved at:", MODELPATH)

res = rdd_test.map(lambda p: (model.predict(p.features), p.label))
correct = res.filter(lambda l: l[0] == l[1]).count()
print("correct = %d / %d" % (correct, n_test))
print("accuracy = %.4f" % (correct / float(n_test)))
