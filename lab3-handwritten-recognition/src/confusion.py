#!/usr/bin/env python3
#coding: UTF-8
"""用训练好的模型在测试集上预测，输出 15x15 混淆矩阵到本地 csv"""
from pyspark import SparkConf, SparkContext
from pyspark.mllib.regression import LabeledPoint
from pyspark.mllib.linalg import Vectors
from pyspark.mllib.classification import LogisticRegressionModel
import os, sys

MODELPATH = sys.argv[1] if len(sys.argv) > 1 else "/home/hadoop/chn/model"
TESTSET = sys.argv[2] if len(sys.argv) > 2 else "/chn/test.csv"
OUT = sys.argv[3] if len(sys.argv) > 3 else "/home/hadoop/chn/results/confusion.csv"

conf = SparkConf().setAppName("confusion").setMaster("spark://master:7077")
sc = SparkContext(conf=conf)
sc.setLogLevel("WARN")


def GetParts(line):
    parts = line.split(',')
    return LabeledPoint(float(parts[-1]), Vectors.dense([float(x) for x in parts[:-1]]))


rdd = sc.textFile("hdfs://master:9000" + TESTSET).map(GetParts)
model = LogisticRegressionModel.load(sc, MODELPATH)
pairs = rdd.map(lambda p: (int(p.label), int(model.predict(p.features)))).collect()

mat = [[0] * 15 for _ in range(15)]
for t, p in pairs:
    mat[t][p] += 1

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    for row in mat:
        f.write(",".join(str(v) for v in row) + "\n")
print("samples:", len(pairs))
print("confusion saved ->", OUT)
