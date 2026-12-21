#!/usr/bin/env python3
#coding: UTF-8
"""生成实验三报告用的四张图：样本示例、HOG 可视化、混淆矩阵、每类准确率"""
import os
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


# ---------- 图1：每个类别一张样例 ----------
names = sorted(os.listdir(RAW))
by_label = {}
for n in names:
    by_label.setdefault(label_of(n), []).append(n)

fig, axes = plt.subplots(3, 5, figsize=(10, 7))
for i, ax in enumerate(axes.flat):
    if i in by_label:
        img = load(os.path.join(RAW, by_label[i][0]))
        ax.imshow(img, cmap='gray')
        ax.set_title('%s  (标签 %d)' % (CN[i], i + 1), fontsize=10)
    ax.axis('off')
plt.suptitle('中文手写数字数据集样例（15 类，每类 1000 张，64×64）', fontsize=13)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'samples.png'), dpi=140)
plt.close()

# ---------- 图2：HOG 特征可视化 ----------
img = load(os.path.join(RAW, by_label[0][0]))
feat, hog_image = hog(img, cells_per_block=(2, 2), visualize=True)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7, 3.6))
a1.imshow(img, cmap='gray'); a1.set_title('原图 64×64'); a1.axis('off')
a2.imshow(hog_image, cmap='gray'); a2.set_title('HOG 方向梯度特征'); a2.axis('off')
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'hog.png'), dpi=140)
plt.close()
print('hog feature dim =', feat.shape[0])

# ---------- 图3/图4：混淆矩阵与每类准确率 ----------
mat_path = os.path.join(OUT, 'confusion.csv')
if os.path.exists(mat_path):
    m = np.loadtxt(mat_path, delimiter=',')
    # 归一化（按真实类别）
    norm = m / m.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(norm, cmap='Blues', vmin=0, vmax=1)
    ax.set_xticks(range(15)); ax.set_yticks(range(15))
    ax.set_xticklabels([CN[i] for i in range(15)], fontsize=9)
    ax.set_yticklabels([CN[i] for i in range(15)], fontsize=9)
    ax.set_xlabel('预测类别'); ax.set_ylabel('真实类别')
    ax.set_title('15 类混淆矩阵（按真实类别归一化）', fontsize=13)
    plt.colorbar(im, ax=ax, fraction=0.046)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, 'confusion.png'), dpi=140)
    plt.close()

    acc = np.diag(m) / m.sum(axis=1)
    fig, ax = plt.subplots(figsize=(10, 4))
    bars = ax.bar([CN[i] for i in range(15)], acc * 100, color='#4C78A8')
    for b, a in zip(bars, acc * 100):
        ax.text(b.get_x() + b.get_width() / 2, a + 0.6, '%.1f' % a, ha='center', fontsize=8)
    ax.set_ylim(60, 100)
    ax.set_ylabel('准确率 (%)')
    ax.set_title('各类别识别准确率（整体 %.2f%%）' % (acc.mean() * 100), fontsize=13)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, 'perclass.png'), dpi=140)
    plt.close()
    print('figs done')
else:
    print('no confusion.csv yet')
