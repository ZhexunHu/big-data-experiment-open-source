#!/usr/bin/env python3
#coding: UTF-8
"""补充评估指标：Precision@K、覆盖率、残差分布、预测散点"""
import csv
import json
import numpy as np
from collections import defaultdict

from pyspark import SparkContext, SparkConf
from pyspark.mllib.recommendation import ALS, Rating

PATH = '/home/hadoop/rec/ml_ratings.csv'
OUT = '/home/hadoop/rec/out/metrics2.json'
N_ITEMS = 2000

rows = []
with open(PATH) as f:
    for x in csv.DictReader(f):
        rows.append((int(x['user_id']) - 1, int(x['movie_id']) - 1, float(x['rating'])))

cnt = defaultdict(int)
for _, m, _ in rows:
    cnt[m] += 1
keep = {m for m, _ in sorted(cnt.items(), key=lambda kv: -kv[1])[:N_ITEMS]}
rows = [r for r in rows if r[1] in keep]

users = sorted({r[0] for r in rows})
movies = sorted({r[1] for r in rows})
ui = {u: i for i, u in enumerate(users)}
mi = {m: i for i, m in enumerate(movies)}
R = np.full((len(users), len(movies)), np.nan)
for u, m, s in rows:
    R[ui[u], mi[m]] = s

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

conf = SparkConf().setAppName('rec_metrics')
sc = SparkContext(conf=conf)
tr = sc.parallelize([Rating(int(u), int(c), float(v))
                     for u in range(train.shape[0])
                     for c in np.where(np.isfinite(train[u]))[0]
                     for v in [train[u, c]]])
model = ALS.train(tr, rank=20, iterations=10, lambda_=0.08)

uf = dict(model.userFeatures().collect())
pf = dict(model.productFeatures().collect())
n_items = train.shape[1]
Y = np.zeros((n_items, 20))
for c in range(n_items):
    if c in pf:
        Y[c] = pf[c]

mu = float(np.nanmean(train))
pred_actual = []
for u, c, t in test:
    p = float(np.dot(uf[u], Y[c])) if u in uf else mu
    pred_actual.append((float(np.clip(p, 0.5, 5)), float(t)))

preds = np.array([p for p, _ in pred_actual])
acts = np.array([a for _, a in pred_actual])
err = preds - acts
rmse = float(np.sqrt(np.mean(err ** 2)))
mae = float(np.mean(np.abs(err)))

hist, edges = np.histogram(err, bins=40, range=(-4, 4))
residual = [[float((edges[i] + edges[i + 1]) / 2), int(hist[i])] for i in range(len(hist))]

test_by_user = defaultdict(set)
for u, c, _ in test:
    test_by_user[u].add(c)

ks = [5, 10, 20]
hits = {k: 0.0 for k in ks}
recommended = set()
n_users = 0
for u in range(train.shape[0]):
    if u not in uf:
        continue
    scores = Y @ uf[u]
    rated = np.where(np.isfinite(train[u]))[0]
    scores[rated] = -1e9
    order = np.argsort(-scores)[:max(ks)]
    if u in test_by_user:
        n_users += 1
        for k in ks:
            hits[k] += len(set(order[:k]) & test_by_user[u])
    recommended.update(order[:10].tolist())

prec = {str(k): round(hits[k] / (k * n_users), 4) for k in ks}
coverage = round(len(recommended) / float(n_items), 4)

sc.stop()

idx = np.linspace(0, len(pred_actual) - 1, min(400, len(pred_actual))).astype(int)
sample = [[round(preds[i], 2), round(acts[i], 2)] for i in idx]

out = {
    'n_test': len(pred_actual),
    'rmse': round(rmse, 4),
    'mae': round(mae, 4),
    'precision': prec,
    'n_users_eval': n_users,
    'coverage': coverage,
    'residual': residual,
    'scatter': sample,
}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

print('测试集 %d 条 | RMSE %.4f | MAE %.4f' % (len(pred_actual), rmse, mae))
print('Precision@5/10/20 = %.4f / %.4f / %.4f' % (prec['5'], prec['10'], prec['20']))
print('覆盖率 %.2f%%（推荐 10 部时覆盖 %d / %d 部电影）' % (coverage * 100, len(recommended), n_items))
print('写入', OUT)
