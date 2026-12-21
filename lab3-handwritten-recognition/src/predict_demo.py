#!/usr/bin/env python3
#coding: UTF-8
"""模型应用演示：加载 HDFS 上的模型，对若干测试图预测并画图"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams
from skimage.feature import hog
from pyspark import SparkConf, SparkContext
from pyspark.mllib.linalg import Vectors
from pyspark.mllib.classification import LogisticRegressionModel

rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei']
rcParams['axes.unicode_minus'] = False

BASE = '/home/hadoop/chn'
RAW = os.path.join(BASE, 'RawDataset')
OUT = os.path.join(BASE, 'results', 'predict_demo.png')
MODEL = '/home/hadoop/chn/model3'
CN = ['零', '一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '百', '千', '万', '亿']

conf = SparkConf().setAppName("predict_demo").setMaster("spark://master:7077")
sc = SparkContext(conf=conf)
sc.setLogLevel("WARN")
model = LogisticRegressionModel.load(sc, MODEL)

names = sorted(os.listdir(RAW))
# 每类挑一张不同笔迹的图（取每类第 500 张）
picked = []
seen = {}
for n in names:
    s = n.strip('Locate{}.jpg')
    lab = int(s[-s[::-1].index(','):]) - 1
    seen[lab] = seen.get(lab, 0) + 1
    if seen[lab] == 500:
        picked.append((n, lab))
picked.sort(key=lambda x: x[1])

fig, axes = plt.subplots(3, 5, figsize=(11, 7.2))
ok = 0
for ax, (n, lab) in zip(axes.flat, picked):
    img = plt.imread(os.path.join(RAW, n))
    if img.ndim == 3:
        img = img[:, :, 0]
    f = hog(img, cells_per_block=(2, 2))
    pred = int(model.predict(Vectors.dense([float('%.3f' % v) for v in f])))
    good = (pred == lab)
    ok += good
    ax.imshow(img, cmap='gray')
    ax.set_title('预测：%s\n真实：%s' % (CN[pred], CN[lab]),
                 fontsize=10, color=('green' if good else 'red'))
    ax.axis('off')
plt.suptitle('模型应用：加载 HDFS 上的模型对测试图片预测（%d/15 正确）' % ok, fontsize=13)
plt.tight_layout()
plt.savefig(OUT, dpi=140)
print('saved', OUT, 'correct', ok, '/', len(picked))
