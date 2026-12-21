# 基于 Spark 和 Hadoop 的电影推荐系统

> 重庆大学《大数据架构与技术》课程项目 · 胡哲汛（20243194）、罗藩（20243936）

在 2 台华为云 ECS 上搭建 Hadoop 2.8.5 + Spark 2.4.4 完全分布式集群，完成从猫眼短评爬取、数据清洗、
评分矩阵构建、七种推荐算法的并行化实现与评估，到可筛选在线推荐界面的完整链路。

![架构](screenshots/arch.png)

## 结果速览

| 方法 | RMSE |
|---|---|
| 全局均值 | 1.0181 |
| 物品均值 | 0.9368 |
| UserCF | 0.9106 |
| ItemCF | 0.8779 |
| 偏差基线 | 0.8475 |
| Spark ALS | 0.8455 |
| **PureSVD（k=20）** | **0.8369（最优，比全局均值降 17.8%）** |

推荐侧：Precision@10 = 5.41%，覆盖率 38.2%（764/2000）。数据：610 用户 × 2000 部电影、78305 条有效评分、稀疏度 93.58%。

![RMSE对比](screenshots/rmse_compare.png)

## 项目结构

```
src/            核心算法与统计脚本（爬虫、Spark 统计、CF/SVD/ALS、基准测试）
src/demo/       演示与部署脚本
src/ui/         可筛选的在线推荐界面（单文件 HTML）
data/samples/   数据样例（完整数据见 data/数据说明.md）
docs/           课程报告 PDF、答辩讲稿、实验四 MRS 文档
screenshots/    结果图与界面截图
config/         运行配置说明与 systemd 服务
```

## 快速开始

```bash
pip install -r requirements.txt
# 数据
hdfs dfs -mkdir -p /rec && hdfs dfs -put -f data/samples/ml_ratings-sample.csv /rec/
# 统计
spark-submit --master spark://master:7077 src/spark_stats.py
# 算法（纯 numpy，几秒）
python3 src/algo_ml.py
# 分布式 ALS + Top-10（约 2 分钟）
spark-submit --master spark://master:7077 --driver-memory 850m --executor-memory 600m src/usercf_als.py
# 界面
python3 -m http.server 8000 -d src/ui
```

## 项目亮点
- **偏差项先行**：扣 μ→用户/电影偏差，RMSE 从 0.9368 降到 0.8475；
- **双路矩阵分解**：单机 PureSVD 0.8369、Spark ALS 0.8455，可横向扩展；
- **工程优化**：4 GiB 内存约束下按 n² 估算相似度矩阵，把电影数从 9724 限到 2000，矩阵 15 MB；4 进程并行 1.67×；
- **可解释的推荐界面**：2000 部电影一起筛（类型/年份/口碑/热度/片名），贝叶斯平均排序，每条给出类型口碑排名与评分人数。

![推荐界面](screenshots/rec_app_all.png)
![推荐卡片](screenshots/topn_cards.png)

## 数据
- MovieLens（GroupLens，ml-latest-small）：100836 条评分；本项目建模子集 78305 条
- 猫眼短评爬虫样例 465 条（仅验证采集链路）
- 详见 `data/数据说明.md`

## 文档
- `docs/课程报告.pdf`
- `docs/答辩讲稿-5分钟.docx`
- `docs/实验四-MRS-HBase步骤.pdf`

## License
[MIT](LICENSE)

## 致谢
课程资源包与指导教师冯永；MovieLens 数据由 GroupLens 提供。
