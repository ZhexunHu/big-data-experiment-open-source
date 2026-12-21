#!/usr/bin/env python3
#coding: UTF-8
"""生成模拟的用户-电影评分数据（用于推荐算法演示）"""
import os
import csv
import numpy as np

OUT = '/home/hadoop/rec/ratings.csv'
os.makedirs(os.path.dirname(OUT), exist_ok=True)

rng = np.random.default_rng(20261130)
N_USERS, N_ITEMS = 500, 200
DENSITY = 0.06

# 让评分带一点结构：用户偏好 + 物品质量 + 噪声，便于算法有区分度
user_bias = rng.normal(0, 0.4, N_USERS)
item_quality = rng.normal(0, 0.4, N_ITEMS)
# 潜在因子（用户口味 x 电影类型），让协同过滤与 SVD 有真实的交互结构
K = 8
U = rng.normal(0, 0.5, (N_USERS, K))
V = rng.normal(0, 0.5, (N_ITEMS, K))

rows = []
for u in range(N_USERS):
    n = rng.binomial(N_ITEMS, DENSITY)
    if n == 0:
        continue
    items = rng.choice(N_ITEMS, size=n, replace=False)
    for it in items:
        score = 3.0 + user_bias[u] + item_quality[it] + 1.4 * float(U[u] @ V[it]) + rng.normal(0, 0.5)
        rating = int(np.clip(round(score), 1, 5))
        rows.append((u + 1, it + 1, rating, 1793000000 + int(rng.integers(0, 31536000))))

rng.shuffle(rows)
with open(OUT, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['user_id', 'movie_id', 'rating', 'timestamp'])
    w.writerows(rows)

n_cells = N_USERS * N_ITEMS
print('写入', OUT)
print('记录数: %d  用户数: %d  电影数: %d' % (len(rows), N_USERS, N_ITEMS))
print('矩阵密度: %.2f%%  （%d / %d）' % (100.0 * len(rows) / n_cells, len(rows), n_cells))
