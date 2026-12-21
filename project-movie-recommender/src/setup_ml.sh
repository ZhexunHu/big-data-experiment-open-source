#!/bin/bash
set -e
cd /home/hadoop/rec

# 1) 下载 MovieLens 小数据集
if [ ! -f ml.zip ]; then
  curl -s -o ml.zip https://files.grouplens.org/datasets/movielens/ml-latest-small.zip
fi
rm -rf ml && mkdir -p ml && cd ml
unzip -oq ../ml.zip
cd /home/hadoop/rec

# 2) 转成统一 schema：user_id,movie_id,rating,ts
python3 - <<'PY'
import csv
rows = []
with open('/home/hadoop/rec/ml/ml-latest-small/ratings.csv') as f:
    for x in csv.DictReader(f):
        rows.append((x['userId'], x['movieId'], x['rating'], x['timestamp']))
with open('/home/hadoop/rec/ml_ratings.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['user_id', 'movie_id', 'rating', 'ts'])
    w.writerows(rows)
print('MovieLens 评分条数:', len(rows))
PY

chown -R hadoop:hadoop /home/hadoop/rec
ls -lh /home/hadoop/rec/ml_ratings.csv /home/hadoop/rec/ratings_real.csv
