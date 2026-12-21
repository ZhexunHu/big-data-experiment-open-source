#!/usr/bin/env python3
#coding: UTF-8
"""生成两张图：TSNE 降维对比（原始像素 vs HOG）、模型应用界面示意"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams
from skimage.feature import hog

rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'Noto Sans CJK SC']
rcParams['axes.unicode_minus'] = False

BASE = '/home/hadoop/chn'
RAW = os.path.join(BASE, 'RawDataset')
OUT = os.path.join(BASE, 'results')
os.makedirs(OUT, exist_ok=True)
CN = ['零', '一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '百', '千', '万', '亿']


def label_of(name):
    s = name.strip('Locate{}.jpg')
    return int(s[-s[::-1].index(','):]) - 1


def load(path):
    img = plt.imread(path)
    if img.ndim == 3:
        img = img[:, :, 0]
    return img


def sample_images(n_per_class=130, seed=42):
    rng = np.random.RandomState(seed)
    names = sorted(os.listdir(RAW))
    by = {}
    for n in names:
        by.setdefault(label_of(n), []).append(n)
    picked = []
    for k, lst in by.items():
        idx = rng.choice(len(lst), min(n_per_class, len(lst)), replace=False)
        for i in idx:
            picked.append((lst[i], k))
    return picked


print("采样 ...")
picked = sample_images()
print("样本数:", len(picked))

X_raw, X_hog, Y = [], [], []
for name, lab in picked:
    img = load(os.path.join(RAW, name))
    X_raw.append(img.reshape(-1))
    X_hog.append(hog(img, cells_per_block=(2, 2)))
    Y.append(lab)
X_raw = np.array(X_raw, dtype=np.float32)
X_hog = np.array(X_hog, dtype=np.float32)
Y = np.array(Y)
print("raw", X_raw.shape, "hog", X_hog.shape)

from sklearn.manifold import TSNE

print("TSNE on raw ...")
t1 = TSNE(n_components=2, perplexity=30, init='pca', 
          random_state=42, n_iter=800).fit_transform(X_raw)
print("TSNE on hog ...")
t2 = TSNE(n_components=2, perplexity=30, init='pca', 
          random_state=42, n_iter=800).fit_transform(X_hog)

cmap = plt.cm.get_cmap('tab20', 15)
fig, axes = plt.subplots(1, 2, figsize=(14, 6.4))
for ax, Z, title in ((axes[0], t1, '原始像素（4096 维）'), (axes[1], t2, 'HOG 特征（1764 维）')):
    for k in range(15):
        m = (Y == k)
        ax.scatter(Z[m, 0], Z[m, 1], s=7, color=cmap(k), label=CN[k], alpha=0.85, linewidths=0)
    ax.set_title('TSNE 降维：' + title, fontsize=13)
    ax.set_xticks([]); ax.set_yticks([])
axes[1].legend(markerscale=2.2, fontsize=8, ncol=2, loc='best', frameon=True)
plt.suptitle('同一批 %d 张样本：原始像素几乎混在一起，HOG 特征后同类明显聚拢' % len(Y), fontsize=13)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'tsne_compare.png'), dpi=140)
print('saved tsne_compare.png')

# ---------- 模型应用界面示意 ----------
from pyspark import SparkConf, SparkContext
from pyspark.mllib.linalg import Vectors
from pyspark.mllib.classification import LogisticRegressionModel

conf = SparkConf().setAppName("app_demo").setMaster("spark://master:7077")
sc = SparkContext(conf=conf)
sc.setLogLevel("WARN")
model = LogisticRegressionModel.load(sc, '/home/hadoop/chn/model3')

names = sorted(os.listdir(RAW))
picks = []
for k in (0, 1, 11, 13, 14):      # 零 一 百 万 亿
    for n in names:
        if label_of(n) == k:
            picks.append((n, k))
            break

fig = plt.figure(figsize=(11, 5.6), facecolor='#0f1419')
gs = fig.add_gridspec(2, 5, height_ratios=[1.35, 1], hspace=0.32, wspace=0.18,
                      left=0.04, right=0.96, top=0.86, bottom=0.08)
fig.text(0.04, 0.93, '中文手写数字识别  ·  模型应用演示', fontsize=17, color='white', weight='bold')
fig.text(0.04, 0.885, 'HDFS 加载 LogisticRegression 模型 → 单张图片 HOG 特征 → 实时预测', fontsize=10, color='#8b9bb4')

ok = 0
for i, (name, lab) in enumerate(picks):
    img = load(os.path.join(RAW, name))
    f = hog(img, cells_per_block=(2, 2))
    pred = int(model.predict(Vectors.dense([float('%.3f' % v) for v in f])))
    good = (pred == lab)
    ok += good
    ax = fig.add_subplot(gs[0, i])
    ax.imshow(img, cmap='gray')
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color('#2ecc71' if good else '#e74c3c'); sp.set_linewidth(2.2)
    ax.set_title('输入', fontsize=9, color='#8b9bb4')

for i, (name, lab) in enumerate(picks):
    ax = fig.add_subplot(gs[1, i])
    ax.axis('off')
    pred = None
    img = load(os.path.join(RAW, name))
    f = hog(img, cells_per_block=(2, 2))
    pred = int(model.predict(Vectors.dense([float('%.3f' % v) for v in f])))
    ax.text(0.5, 0.66, '识别结果', ha='center', fontsize=9, color='#8b9bb4', transform=ax.transAxes)
    ax.text(0.5, 0.30, CN[pred], ha='center', fontsize=26, color='#2ecc71', weight='bold', transform=ax.transAxes)
    ax.text(0.5, 0.02, '真实：' + CN[lab], ha='center', fontsize=9, color='#6b7c93', transform=ax.transAxes)

fig.text(0.04, 0.015, '本次演示 %d 张，正确 %d 张；测试集整体准确率 83.63%%' % (len(picks), ok),
         fontsize=10, color='#8b9bb4')
plt.savefig(os.path.join(OUT, 'app_demo.png'), dpi=140, facecolor='#0f1419')
print('saved app_demo.png, correct', ok, '/', len(picks))
