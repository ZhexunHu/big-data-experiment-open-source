# 大数据架构与技术 · 课程实验与项目（开源）

> 重庆大学《大数据架构与技术》课程 · 第八组 · 胡哲汛（20243194）、罗藩（20243936）

本仓库包含课程五个部分的可运行源码、配置、文档与样例数据：

| 目录 | 内容 | 关键结果 |
|---|---|---|
| [`8-胡哲汛20243194-罗藩20243936-实验1开源`](8-胡哲汛20243194-罗藩20243936-实验1开源/) | Hadoop 2.8.5 + Spark 2.4.7 双节点分布式环境搭建（云服务器） | `jps` 4+3 进程、`Live datanodes (1)`、`SparkPi` 通过 |
| [`lab2-wordcount`](lab2-wordcount/) | Spark 词频统计 + 词云/饼图 | Top20：身高 2627、家庭 2018、父母 2002… |
| [`lab3-handwritten-recognition`](lab3-handwritten-recognition/) | 中文手写数字识别（HOG + Spark MLlib 逻辑回归 + Django Web） | 15 类 / 15000 张，准确率 **83.63%** |
| [`lab4-hbase-mrs`](lab4-hbase-mrs/) | 华为特色实验：MRS / HBase 电商数据库实践 | 改价后 `get VERSIONS=>2` 返回 3758 与 4488 两个版本 |
| [`project-movie-recommender`](project-movie-recommender/) | 基于 Spark + Hadoop 的电影推荐系统（课程项目） | 七种方法：PureSVD **0.8369** 最优；P@10 5.41%；覆盖率 38.2% |

每个子目录都有独立的 `README.md`（结构、运行方式、结果），并带 `LICENSE`（MIT）。

## 环境

- 华为云 ECS × 2（2 vCPU / 4 GiB，Rocky Linux 8.10）
- Hadoop 2.8.5、Spark 2.4.4、Python 3.6.8、OpenJDK 1.8.0_504
- 实验一环境搭建用的镜像为 CentOS 7.6 64bit、Spark 2.4.7、OpenJDK 1.8.0_412（详见 `8-胡哲汛20243194-罗藩20243936-实验1开源`）
- Python：numpy 1.19.5、scikit-image 0.17.2、django 3.0.8、jieba 0.42.1、wordcloud 1.8.1、matplotlib 3.3.4

## 数据

- 实验一：环境搭建类实验，不涉及数据集；
- 实验二：课程资源包 `Ex2_WordCount/src/answers.txt`（3107 行知乎回答），本仓库只放前 200 行样例；
- 实验三：课程资源包 `Ex3_CHN/RawDataset`（15000 张），本仓库只放 30 张样例；
- 实验四：无外部数据，数据即 `put` 写入的样例记录；
- 课程项目：MovieLens（GroupLens，ml-latest-small，100836 条评分），本仓库只放评分样例与电影元数据。

## 许可

[MIT](LICENSE) © 2026 胡哲汛、罗藩

## 致谢

指导教师冯永；课程资源包；MovieLens 数据由 GroupLens 提供。
