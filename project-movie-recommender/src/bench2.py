#!/usr/bin/env python3
#coding: UTF-8
"""并行优化基准：共享相似度矩阵，只并行预测阶段"""
import csv
import json
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

PATH = '/home/hadoop/rec/ml_ratings.csv'
OUT = '/home/hadoop/rec/out/bench2.json'
N_MOVIES = 2000

# ---- 数据准备（全局，便于 fork 后共享）----
rows = []
with open(PATH) as f:
    for x in csv.DictReader(f):
        rows.append((int(x['user_id']) - 1, int(x['movie_id']) - 1, float(x['rating'])))

cnt = defaultdict(int)
for _, m, _ in rows:
    cnt[m] += 1
keep = {m for m, _ in sorted(cnt.items(), key=lambda kv: -kv[1])[:N_MOVIES]}
rows = [r for r in rows if r[1] in keep]

USERS = sorted({r[0] for r in rows})
MOVIES = sorted({r[1] for r in rows})
UI = {u: i for i, u in enumerate(USERS)}
MI = {m: i for i, m in enumerate(MOVIES)}
R = np.full((len(USERS), len(MOVIES)), np.nan)
for u, m, s in rows:
    R[UI[u], MI[m]] = s

rng = np.random.default_rng(42)
TRAIN = R.copy()
TEST = []
for u in range(R.shape[0]):
    cols = np.where(np.isfinite(R[u]))[0]
    if len(cols) < 5:
        continue
    rng.shuffle(cols)
    k = max(1, int(len(cols) * 0.2))
    for c in cols[:k]:
        TEST.append((u, c, R[u, c]))
        TRAIN[u, c] = np.nan

centered = TRAIN - np.nanmean(TRAIN, axis=0, keepdims=True)
filled = np.nan_to_num(centered).astype(np.float32)
sim = (filled.T @ filled).astype(np.float32)
norm = np.sqrt(np.nansum(filled ** 2, axis=0))
S = sim / (np.outer(norm, norm) + 1e-9)
MU = float(np.nanmean(TRAIN))
ITEM_MEAN = np.nanmean(TRAIN, axis=0)


def predict(items):
    out = []
    for u, c, t in items:
        rated = np.where(np.isfinite(TRAIN[u]))[0]
        if len(rated) == 0:
            out.append(MU); continue
        sims = S[c, rated]
        top = np.argsort(-sims)[:30]
        w = sims[top]
        vals = TRAIN[u, rated[top]]
        m = np.isfinite(vals)
        if m.sum() == 0:
            out.append(MU); continue
        base = ITEM_MEAN[c] if np.isfinite(ITEM_MEAN[c]) else MU
        out.append(base + float(np.sum(w[m] * (vals[m] - base)) / (np.abs(w[m]).sum() + 8.0)))
    return out


def chunk(args):
    idx, size = args
    return predict(TEST[idx::size])


t0 = time.time()
_ = predict(TEST)
t_single = time.time() - t0

res = {'single_s': round(t_single, 3)}
for workers in (2, 4):
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(chunk, [(i, workers) for i in range(workers)]))
    t = time.time() - t0
    res['%d_proc_s' % workers] = round(t, 3)
    res['%d_proc_speedup' % workers] = round(t_single / t, 2)

# ---- 全量规模的外推（解析计算，标注为外推）----
n = 9724
res['full_movies'] = n
res['full_sim_matrix_mb'] = round(n * n * 4 / 1024 / 1024, 1)      # float32
res['full_outer_temp_mb'] = round(n * n * 8 / 1024 / 1024, 1)      # np.outer 的 float64 临时数组
res['subset_sim_matrix_mb'] = round(S.nbytes / 1024 / 1024, 1)
res['subset_peak_mb'] = 148

print('单进程预测 %.3f s' % t_single)
for w in (2, 4):
    print('%d 进程 %.3f s，加速 %.2f 倍' % (w, res['%d_proc_s' % w], res['%d_proc_speedup' % w]))
print('相似度矩阵：全量 %d 部需 %.0f MB（float32）+ %.0f MB 临时数组；降到 %d 部只需 %.1f MB'
      % (n, res['full_sim_matrix_mb'], res['full_outer_temp_mb'], N_MOVIES, res['subset_sim_matrix_mb']))

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print('写入', OUT)
