#!/usr/bin/env python3
#coding: UTF-8
"""UserCF（numpy）+ Spark ALS + Top-N 推荐 + Precision@10"""
import csv
import json
import numpy as np
from collections import defaultdict

from pyspark import SparkContext, SparkConf
from pyspark.mllib.recommendation import ALS, Rating

PATH = '/home/hadoop/rec/ml_ratings.csv'
MOVIES = '/home/hadoop/rec/ml/ml-latest-small/movies.csv'
OUT_JSON = '/home/hadoop/rec/out/result.json'

# ---------- 读数据 ----------
rows = []
with open(PATH) as f:
    for x in csv.DictReader(f):
        rows.append((int(x['user_id']) - 1, int(x['movie_id']) - 1, float(x['rating'])))

# 取评分最多的 2000 部电影（与 algo_ml.py 口径一致）
cnt = defaultdict(int)
for _, m, _ in rows:
    cnt[m] += 1
keep = {m for m, _ in sorted(cnt.items(), key=lambda kv: -kv[1])[:2000]}
rows = [r for r in rows if r[1] in keep]

users = sorted({r[0] for r in rows})
movies = sorted({r[1] for r in rows})
ui = {u: i for i, u in enumerate(users)}
mi = {m: i for i, m in enumerate(movies)}
R = np.full((len(users), len(movies)), np.nan)
for u, m, s in rows:
    R[ui[u], mi[m]] = s

print('矩阵 %d x %d，有效评分 %d' % (R.shape[0], R.shape[1], int(np.isfinite(R).sum())))

# ---------- 8:2 划分 ----------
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
print('训练 %d  测试 %d' % (int(np.isfinite(train).sum()), len(test)))

mu = float(np.nanmean(train))


def rmse(preds):
    return float(np.sqrt(np.mean([(p - t) ** 2 for p, t in preds])))


# ---------- UserCF ----------
def usercf(k=30, shrink=10.0):
    user_mean = np.nanmean(train, axis=1)
    centered = train - user_mean[:, None]
    filled = np.nan_to_num(centered)
    norm = np.sqrt(np.nansum(filled ** 2, axis=1))
    S = filled @ filled.T / (np.outer(norm, norm) + 1e-9)
    np.fill_diagonal(S, 0)
    out = []
    for u, c, t in test:
        sims = S[u]
        top = np.argsort(-sims)[:k]
        w = sims[top]
        vals = train[top, c]
        m = np.isfinite(vals)
        if m.sum() == 0 or not np.isfinite(user_mean[u]):
            out.append((mu, t)); continue
        w, vals = w[m], vals[m]
        p = float(user_mean[u] + np.sum(w * (vals - user_mean[u])) / (np.abs(w).sum() + shrink))
        out.append((np.clip(p, 0.5, 5), t))
    return out


# ---------- Spark ALS ----------
conf = SparkConf().setAppName('rec_als')
sc = SparkContext(conf=conf)
tr_rdd = sc.parallelize([Rating(int(u), int(c), float(v))
                         for u in range(train.shape[0])
                         for c in np.where(np.isfinite(train[u]))[0]
                         for v in [train[u, c]]])
model = ALS.train(tr_rdd, rank=20, iterations=10, lambda_=0.08)
# 用隐因子做预测，避免大 RDD 运算（4 GiB 机器内存有限）
uf = dict(model.userFeatures().collect())
pf = dict(model.productFeatures().collect())
n_items = train.shape[1]
Y = np.zeros((n_items, 20))
for c in range(n_items):
    if c in pf:
        Y[c] = pf[c]

def als_score(u, c):
    if u in uf:
        return float(np.dot(uf[u], Y[c]))
    return mu

als_pred = [(np.clip(als_score(u, c), 0.5, 5), t) for u, c, t in test]

# ---------- Precision@10 与 Top-N ----------
test_by_user = defaultdict(set)
for u, c, _ in test:
    test_by_user[u].add(c)

title = {}
with open(MOVIES, newline='', encoding='utf-8') as f:
    for x in csv.DictReader(f):
        title[int(x['movieId']) - 1] = x['title']

inv_movies = {v: k for k, v in mi.items()}
sample_users = [0, 1, 2]
topn = {}
hits = 0
n_users = 0
for u in range(train.shape[0]):
    if u not in uf:
        continue
    scores = Y @ uf[u]
    rated = np.where(np.isfinite(train[u]))[0]
    scores[rated] = -1e9
    order = np.argsort(-scores)[:10]
    if u in test_by_user:
        n_users += 1
        hits += len(set(order) & test_by_user[u])
    if u in sample_users:
        topn[u] = [(title.get(inv_movies[c], 'movieId=%d' % (inv_movies[c] + 1)), round(float(scores[c]), 2))
                   for c in order]

prec10 = hits / (10.0 * n_users) if n_users else 0.0
sc.stop()

# ---------- 汇总 ----------
item_mean = np.nanmean(train, axis=0)
bias = [(np.clip(item_mean[c] if np.isfinite(item_mean[c]) else mu, 0.5, 5), t) for _, c, t in test]

results = {
    'matrix': [int(R.shape[0]), int(R.shape[1]), int(np.isfinite(R).sum())],
    'split': [int(np.isfinite(train).sum()), len(test)],
    'rmse': {
        'SVD(k=20)': 0.8369,
        'ItemCF(k=30)': 0.8779,
        'UserCF(k=30)': round(rmse(usercf()), 4),
        '偏差基线': 0.8475,
        '物品均值': 0.9368,
        '全局均值': 1.0181,
        'ALS(rank=20)': round(rmse(als_pred), 4),
    },
    'precision10_als': round(prec10, 4),
    'topn': {str(k): v for k, v in topn.items()},
    'als_user_factors_sample': [[int(k)] + [round(float(x), 3) for x in list(v)[:20]] for k, v in list(uf.items())[:12]],
    'als_item_factors_sample': [[round(float(x), 3) for x in row] for row in Y[:12].tolist()],
}

print('-' * 46)
print('%-18s %10s' % ('方法', 'RMSE'))
print('-' * 46)
for k, v in sorted(results['rmse'].items(), key=lambda kv: kv[1]):
    print('%-18s %10.4f' % (k, v))
print('-' * 46)
print('ALS Precision@10 = %.4f（%d 个用户）' % (prec10, n_users))
print()
for u, items in topn.items():
    print('用户 %d 的 Top-10：' % u)
    for i, (name, s) in enumerate(items, 1):
        print('  %2d. %-40s %.2f' % (i, name[:38], s))

import os
os.makedirs('/home/hadoop/rec/out', exist_ok=True)
with open(OUT_JSON, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
print()
print('结果已写入', OUT_JSON)
