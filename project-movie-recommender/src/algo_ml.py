#!/usr/bin/env python3
#coding: UTF-8
"""MovieLens 上跑五种推荐方法，输出真实 RMSE"""
import csv
import numpy as np

PATH = '/home/hadoop/rec/ml_ratings.csv'
data = []
with open(PATH) as f:
    r = csv.reader(f)
    next(r)
    for row in r:
        data.append((int(row[0]) - 1, int(row[1]) - 1, float(row[2])))

# 只保留评分最多的 2000 部电影，控制相似度矩阵内存（9724x9724 float64 会吃 720MB）
from collections import Counter
cnt = Counter(d[1] for d in data)
keep = {i for i, _ in cnt.most_common(2000)}
data = [d for d in data if d[1] in keep]
print('保留电影数: %d（按评分数取前 2000）' % len(keep))

users = sorted({d[0] for d in data})
items = sorted({d[1] for d in data})
ui = {u: i for i, u in enumerate(users)}
ii = {m: i for i, m in enumerate(items)}
R = np.full((len(users), len(items)), np.nan)
for u, m, s in data:
    R[ui[u], ii[m]] = s

n_r = int(np.isfinite(R).sum())
print('矩阵规模: %d 用户 x %d 电影 = %d 格' % (R.shape[0], R.shape[1], R.size))
print('有效评分: %d  稀疏度: %.2f%%' % (n_r, 100 * (1 - n_r / R.size)))

rng = np.random.default_rng(42)
train = R.copy()
test = []
for u in range(R.shape[0]):
    cols = np.where(np.isfinite(R[u]))[0]
    if len(cols) < 5:
        continue
    rng.shuffle(cols)
    k = max(1, int(len(cols) * 0.2))
    for c in cols[:k]:
        test.append((u, c, R[u, c]))
        train[u, c] = np.nan

print('训练评分: %d  测试评分: %d' % (int(np.isfinite(train).sum()), len(test)))

mu = np.nanmean(train)
item_mean = np.nanmean(train, axis=0)
user_mean = np.nanmean(train, axis=1)


def rmse(preds):
    return float(np.sqrt(np.mean([(p - t) ** 2 for p, t in preds])))


def global_base():
    return [(mu, t) for _, _, t in test]


def item_base():
    out = []
    for u, c, t in test:
        p = item_mean[c] if np.isfinite(item_mean[c]) else (user_mean[u] if np.isfinite(user_mean[u]) else mu)
        out.append((p, t))
    return out


def bias_baseline(iters=12, reg=8.0):
    bu = np.zeros(R.shape[0]); bi = np.zeros(R.shape[1])
    mask = np.isfinite(train)
    for _ in range(iters):
        for u in range(R.shape[0]):
            idx = np.where(mask[u])[0]
            if len(idx) == 0:
                continue
            bu[u] = np.sum(train[u, idx] - mu - bi[idx]) / (reg + len(idx))
        for it in range(R.shape[1]):
            idx = np.where(mask[:, it])[0]
            if len(idx) == 0:
                continue
            bi[it] = np.sum(train[idx, it] - mu - bu[idx]) / (reg + len(idx))
    return bu, bi


def bias_pred(bu, bi):
    return [(np.clip(mu + bu[u] + bi[c], 0.5, 5), t) for u, c, t in test]


def item_cf(k=30, shrink=8.0):
    centered = train - np.nanmean(train, axis=0, keepdims=True)
    filled = np.nan_to_num(centered)
    sim = (filled.T @ filled).astype(np.float32)
    norm = np.sqrt(np.nansum(filled ** 2, axis=0))
    S = (sim / (np.outer(norm, norm) + 1e-9)).astype(np.float32)
    out = []
    for u, c, t in test:
        rated = np.where(np.isfinite(train[u]))[0]
        if len(rated) == 0:
            out.append((mu, t)); continue
        sims = S[c, rated]
        top = np.argsort(-sims)[:k]
        w = sims[top]
        vals = train[u, rated[top]]
        m = np.isfinite(vals)
        if m.sum() == 0:
            out.append((mu, t)); continue
        w, vals = w[m], vals[m]
        base = item_mean[c] if np.isfinite(item_mean[c]) else mu
        p = base + float(np.sum(w * (vals - base)) / (np.abs(w).sum() + shrink))
        out.append((np.clip(p, 0.5, 5), t))
    return out


def pure_svd(k=20):
    bu, bi = bias_baseline()
    base = mu + bu[:, None] + bi[None, :]
    M = np.where(np.isfinite(train), train - base, 0.0)
    Uu, S, Vt = np.linalg.svd(M, full_matrices=False)
    recon = (Uu[:, :k] * S[:k]) @ Vt[:k, :]
    pred = base + recon
    return [(np.clip(pred[u, c], 0.5, 5), t) for u, c, t in test]


bu, bi = bias_baseline()
results = [
    ('全局均值基线', rmse(global_base())),
    ('物品均值基线', rmse(item_base())),
    ('偏差基线(用户+物品)', rmse(bias_pred(bu, bi))),
    ('ItemCF (k=30)', rmse(item_cf())),
    ('SVD (k=20)', rmse(pure_svd(20))),
]

print('-' * 46)
print('%-18s %10s' % ('方法', 'RMSE'))
print('-' * 46)
for name, v in results:
    print('%-18s %10.4f' % (name, v))
print('-' * 46)
best = min(results, key=lambda x: x[1])
print('最优: %s  RMSE=%.4f' % (best[0], best[1]))
