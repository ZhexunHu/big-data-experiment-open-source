#!/usr/bin/env python3
#coding: UTF-8
"""猫眼电影短评爬虫：抓取 用户ID / 电影ID / 评分，用于协同过滤"""
import csv
import json
import os
import re
import ssl
import sys
import time
import urllib.request

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
OUT = "/home/hadoop/rec/ratings_real.csv"
LIST_URL = "https://m.maoyan.com/ajax/movieOnInfoList?token=&optimus_uuid=&optimus_risk_level=&optimus_code=10"
CMT_URL = "https://m.maoyan.com/mmdb/comments/movie/%d.json?offset=%d&limit=15"

PAGES = 12          # 每部电影抓多少页（每页 15 条）
DELAY = 0.5


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Referer": "https://m.maoyan.com/",
                "Accept": "application/json, text/plain, */*",
                "Accept-Language": "zh-CN,zh;q=0.9",
            })
            with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1:
                print("  跳过:", url[:60], type(e).__name__)
                return None
            time.sleep(1.5)
    return None


def movie_list():
    body = get(LIST_URL)
    if not body:
        return []
    d = json.loads(body)
    out = []
    for m in d.get("movieList", []):
        out.append((int(m["id"]), m.get("nm", "")))
    return out


rows = []
seen = set()
movies = movie_list()
print("热映电影数:", len(movies))
for mid, name in movies:
    got = 0
    for p in range(PAGES):
        body = get(CMT_URL % (mid, p * 15))
        if not body:
            break
        try:
            d = json.loads(body)
        except Exception:
            break
        cmts = d.get("cmts") or []
        if not cmts:
            break
        for c in cmts:
            uid = c.get("userId")
            score = c.get("score")
            if uid is None or score is None:
                continue
            key = (int(uid), mid)
            if key in seen:
                continue
            seen.add(key)
            rows.append((int(uid), mid, float(score), str(c.get("time", ""))))
            got += 1
        time.sleep(DELAY)
    print("  %-16s %d 条" % (name[:14], got))

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["user_id", "movie_id", "rating", "time"])
    w.writerows(rows)

users = {r[0] for r in rows}
mvs = {r[1] for r in rows}
print()
print("写入", OUT)
print("评分记录: %d 条 | 用户: %d | 电影: %d" % (len(rows), len(users), len(mvs)))
if users:
    dens = len(rows) / (len(users) * len(mvs))
    print("矩阵规模: %d x %d，密度 %.2f%%" % (len(users), len(mvs), dens * 100))
