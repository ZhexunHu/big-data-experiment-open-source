#!/usr/bin/env python3
#coding: UTF-8
"""性能基准：电影数对相似度计算的影响（降维）+ 单进程 vs 多进程（并行）"""
import csv
import json
import resource
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

PATH = '/home/hadoop/rec/ml_ratings.csv'
OUT = '/home/hadoop/rec/out/bench.json'

rows = []
with open(PATH) as f:
    for x in csv.DictReader(f):
        rows.append((int(x['user_id']) - 1, int(x['movie_id']) - 1, float(x['rating'])))

from collections import defaultdict
cnt = defaultdict(int)
for _, m, _ in rows:
    cnt[m] += 1
ranked = [m for m, _ in sorted(cnt.items(), key=lambda kv: -kv[1])]

users = sorted({r[0] for r in rows})
ui = {u: i for i, u in enumerate(users)}


def build(n_movies):
    keep = set(ranked[:n_movies])
    sub = [r for r in rows if r[1] in keep]
    movies = sorted({r[1] for r in sub})
    mi = {m: i for i, m in enumerate(movies)}
    R = np.full((len(users), len(movies)), np.nan)
    for u, m, s in sub:
        R[ui[u], mi[m]] = s
    return R, mi


def peak_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def run_one(n_movies, k=30):
    t0 = time.time()
    R, mi = build(n_movies)
    t_build = time.time() - t0

    rng = np.random.default_rng(42)
    train = R.copy()
    test = []
    for u in range(R.shape[0]):
        cols = np.where(np.isfinite(R[u]))[0]
        if len(cols) < 5:
            continue
        rng.shuffle(cols)
        kk = max(1, int(len(cols) * 0.2))
        for c in cols[:kk]:
            test.append((u, c, R[u, c]))
            train[u, c] = np.nan

    t0 = time.time()
    centered = train - np.nanmean(train, axis=0, keepdims=True)
    filled = np.nan_to_num(centered).astype(np.float32)
    sim = (filled.T @ filled).astype(np.float32)
    norm = np.sqrt(np.nansum(filled ** 2, axis=0))
    S = sim / (np.outer(norm, norm) + 1e-9)
    t_sim = time.time() - t0

    mu = float(np.nanmean(train))
    item_mean = np.nanmean(train, axis=0)
    t0 = time.time()
    for u, c, t in test:
        rated = np.where(np.isfinite(train[u]))[0]
        if len(rated) == 0:
            continue
        sims = S[c, rated]
        top = np.argsort(-sims)[:k]
        w = sims[top]
        vals = train[u, rated[top]]
        m = np.isfinite(vals)
        if m.sum() == 0:
            continue
        base = item_mean[c] if np.isfinite(item_mean[c]) else mu
        _ = base + float(np.sum(w[m] * (vals[m] - base)) / (np.abs(w[m]).sum() + 8.0))
    t_pred = time.time() - t0

    mem = S.nbytes / 1024.0 / 1024.0
    del S, sim, filled, centered
    return {
        'movies': n_movies,
        'build_s': round(t_build, 2),
        'sim_s': round(t_sim, 2),
        'pred_s': round(t_pred, 2),
        'sim_matrix_mb': round(mem, 1),
        'peak_rss_mb': round(peak_mb(), 0),
        'ratings': int(np.isfinite(R).sum()),
    }


g = globals()


def _pred_chunk(args):
    n_movies, idx = args
    R, mi = build(n_movies)
    rng = np.random.default_rng(42)
    train = R.copy()
    test = []
    for u in range(R.shape[0]):
        cols = np.where(np.isfinite(R[u]))[0]
        if len(cols) < 5:
            continue
        rng.shuffle(cols)
        kk = max(1, int(len(cols) * 0.2))
        for c in cols[:kk]:
            test.append((u, c, R[u, c]))
    centered = train - np.nanmean(train, axis=0, keepdims=True)
    filled = np.nan_to_num(centered).astype(np.float32)
    sim = (filled.T @ filled).astype(np.float32)
    norm = np.sqrt(np.nansum(filled ** 2, axis=0))
    S = sim / (np.outer(norm, norm) + 1e-9)
    mu = float(np.nanmean(train))
    item_mean = np.nanmean(train, axis=0)
    sub = [x for j, x in enumerate(test) if j % 2 == idx]
    t0 = time.time()
    for u, c, t in sub:
        rated = np.where(np.isfinite(train[u]))[0]
        if len(rated) == 0:
            continue
        sims = S[c, rated]
        top = np.argsort(-sims)[:30]
        w = sims[top]
        vals = train[u, rated[top]]
        m = np.isfinite(vals)
        if m.sum() == 0:
            continue
        base = item_mean[c] if np.isfinite(item_mean[c]) else mu
        _ = base + float(np.sum(w[m] * (vals[m] - base)) / (np.abs(w[m]).sum() + 8.0))
    return time.time() - t0


results = []
for n in (500, 1000, 2000, 3000):
    r = run_one(n)
    results.append(r)
    print('电影数 %5d | 建矩阵 %5.2fs | 相似度 %6.2fs | 预测 %5.2fs | 相似度矩阵 %6.1f MB | 峰值内存 %5.0f MB'
          % (n, r['build_s'], r['sim_s'], r['pred_s'], r['sim_matrix_mb'], r['peak_rss_mb']))

# 并行：只并行预测阶段（相似度部分各进程独立计算）
n = 2000
t0 = time.time()
single = _pred_chunk((n, 0))
t_single_all = single
t0 = time.time()
with ProcessPoolExecutor(max_workers=2) as ex:
    parts = list(ex.map(_pred_chunk, [(n, 0), (n, 1)]))
t_parallel = time.time() - t0

bench = {
    'scaling': results,
    'parallel': {
        'movies': n,
        'single_s': round(t_single_all, 2),
        'two_process_s': round(t_parallel, 2),
        'speedup': round(t_single_all / t_parallel, 2) if t_parallel else 0,
    },
}
print()
print('并行：单进程 %.2fs | 2 进程 %.2fs | 加速 %.2f 倍'
      % (bench['parallel']['single_s'], bench['parallel']['two_process_s'], bench['parallel']['speedup']))

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(bench, f, ensure_ascii=False, indent=1)
print('写入', OUT)
