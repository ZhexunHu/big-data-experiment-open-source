#!/usr/bin/env python3
#coding: UTF-8
"""现场演示：随机抽 5 张手写数字图，用 HDFS 上的模型当场识别"""
import os
import sys
import random
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from skimage.feature import hog
from pyspark import SparkConf, SparkContext
from pyspark.mllib.linalg import Vectors
from pyspark.mllib.classification import LogisticRegressionModel

CN = ['零', '一', '二', '三', '四', '五', '六', '七', '八', '九', '百', '千', '万', '亿', '十']
RAW = '/home/hadoop/chn/RawDataset'
MODEL = '/home/hadoop/chn/model3'   # 3 位小数的版本，对应 83.63%

seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.randint(1, 99999)
random.seed(seed)
print("本次随机种子:", seed, "（可复现）")


def label_of(name):
    s = name.strip('Locate{}.jpg')
    return int(s[-s[::-1].index(','):]) - 1


names = sorted(os.listdir(RAW))
pick = random.sample(names, 5)

conf = SparkConf().setAppName("live_predict").setMaster("spark://master:7077")
sc = SparkContext(conf=conf)
sc.setLogLevel("ERROR")
model = LogisticRegressionModel.load(sc, MODEL)
print("模型已从 HDFS 加载:", MODEL)

ok = 0
print("-" * 52)
print(f"{'图片':<22}{'模型预测':<8}{'真实':<6}{'结果'}")
print("-" * 52)
for n in pick:
    img = plt.imread(os.path.join(RAW, n))
    if img.ndim == 3:
        img = img[:, :, 0]
    f = hog(img, cells_per_block=(2, 2))
    pred = int(model.predict(Vectors.dense([float('%.3f' % v) for v in f])))
    real = label_of(n)
    ok += (pred == real)
    print(f"{n[:20]:<22}{CN[pred]:<8}{CN[real]:<6}{'√' if pred == real else '×'}")
print("-" * 52)
print(f"本次 5 张里识别正确 {ok} 张（正式测试集：3136/3750 = 83.63%）")
sc.stop()
